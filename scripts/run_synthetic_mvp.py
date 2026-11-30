"""Prepare, inspect or explicitly collect the separately labeled synthetic pilot.

Offline plan/report actions do not read a key. Live collection uses one fixed
local-disk ledger shared by every smoke and evaluation request. It cannot reset
the ledger, change shared account limits, retry a POST, or bypass a known live
transport blocker. The qualified-human publication gate remains separate.
"""
from __future__ import annotations
import argparse
from decimal import Decimal
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from fda_bench.mvp_runner import (CollectionLedger, OpenRouterTransport, RESOURCE_LABEL,
    build_plan, verify_plan, read_json, save_json, load_key, execute_job, reconcile_job,
    sha, digest, strict_json, score_mvp_response, cost_bound, stamp, BudgetError)
from fda_bench.live_policy import key_budget_receipt
from build_synthetic_mvp import build_payloads

PLAN = ROOT / "mvp/run-plan.json"


def verify_bundle():
    for filename, expected in build_payloads().items():
        if (ROOT / "mvp/data" / filename).read_bytes() != expected:
            raise ValueError("Candidate corpus or gold changed: " + filename)


def runtime_directory():
    base = os.environ.get("LOCALAPPDATA")
    if not base:
        raise ValueError("Set LOCALAPPDATA to a durable local, nonsynced runtime directory")
    destination = Path(base).resolve() / "TV4FDABench" / "synthetic-development-18NOV2026"
    if any(part.lower() == "onedrive" for part in destination.parts):
        raise ValueError("The SQLite collection ledger must be outside OneDrive")
    destination.mkdir(parents=True, exist_ok=True)
    if destination.resolve() != destination or destination.is_symlink():
        raise ValueError("Linked collection directories are not accepted")
    return destination


def describe(plan):
    return {key: plan[key] for key in ("run_id", "evaluation_calls", "smoke_calls", "resource_label",
        "reservation_usd", "holdback_usd", "operational_cap_usd", "within_budget",
        "live_collection_status", "live_blockers")}


def verified_saved_result(ledger, job, path):
    result = read_json(path)
    request_id = job["spec"]["request_id"]
    row = ledger.connection.execute("SELECT receipt_json FROM requests WHERE request_id=?", (request_id,)).fetchone()
    if (row is None or row[0] is None or strict_json(row[0])["result_sha256"] != digest(result) or
            result["request_id"] != request_id or result["model"] != job["spec"]["model"] or
            result["provider_tag"] != job["spec"]["provider"] or result["phase"] != job["phase"] or
            result["packet_id"] != job["packet_id"]):
        raise ValueError("Saved result differs from its durable receipt or frozen job identity")
    return result


def smoke_compatible(job, result):
    if result["finish_reason"] != "stop":
        return False
    if job["phase"] == "smoke_echo":
        try:
            value = strict_json(result["response_text"] or "null")
        except ValueError:
            return False
        return type(value) is dict and set(value) == {"ok"} and value["ok"] is True
    if job["phase"] == "smoke_schema":
        packet = next(p for p in map(strict_json, (ROOT / "mvp/data/public-packets.jsonl").read_text(encoding="utf-8").splitlines())
                      if p["packet_id"] == job["packet_id"])
        gold = next(g for g in map(strict_json, (ROOT / "mvp/data/private-gold.jsonl").read_text(encoding="utf-8").splitlines())
                    if g["packet_id"] == job["packet_id"])
        return score_mvp_response(packet, gold, result["response_text"] or "")["schema_valid"]
    raise ValueError("Unknown smoke phase")


def require_smoke(ledger, job, result):
    if not smoke_compatible(job, result):
        ledger.halt_collection("Frozen transport smoke failed; no prompt tuning or automatic retry")
        raise ValueError("Transport smoke failed; retain its cost and stop before evaluation")


def key_preflight(transport, runtime, plan, *, required_usd):
    receipt = key_budget_receipt(transport.key_metadata(), required_usd=required_usd)
    receipt["plan_sha256"] = sha(PLAN.read_bytes())
    receipt["project_operational_cap_usd"] = plan["operational_cap_usd"]
    private_path = runtime / "credential-binding.json"
    fingerprint = transport.credential_fingerprint()
    if private_path.exists():
        if read_json(private_path)["fingerprint"] != fingerprint:
            raise ValueError("Credential differs from this run's private continuity binding")
    else:
        save_json(private_path, {"fingerprint": fingerprint, "created_at": stamp()})
    save_json(runtime / "key-preflight.json", receipt)
    save_json(ROOT / "evidence/live-key-preflight.json", receipt)
    return receipt


def smoke_checkpoint(plan, ledger, runtime):
    """Rebuild comparison labels from authenticated smoke records on every resume."""
    rows = []
    for job in plan["jobs"]:
        if job["phase"] not in {"smoke_echo", "smoke_schema"}:
            continue
        request_id = job["spec"]["request_id"]
        row = ledger.connection.execute("SELECT state FROM batches WHERE batch_id=?", (request_id,)).fetchone()
        if row is None:
            continue
        if row["state"] != "settled":
            raise ValueError("A smoke has no settled, compatible result")
        result = verified_saved_result(ledger, job, runtime / "results" / (request_id + ".json"))
        require_smoke(ledger, job, result)
        rows.append({"request_id": request_id, "model": result["model"], "phase": job["phase"],
                     "resource_usage": result.get("resource_usage"), "charged_usd": result["charged_usd"],
                     "result_sha256": digest(result)})
    configs = []
    for model in plan["models"]:
        observed = [row for row in rows if row["model"] == model["id"]]
        unknown = any(type(row["resource_usage"]) is not dict or row["resource_usage"].get("accounting_status") != "known" for row in observed)
        exceeded = any(type(row["resource_usage"]) is dict and row["resource_usage"].get("tolerance_exceeded") is True for row in observed)
        status = ("separate_over_tolerance" if exceeded else "separate_unknown_accounting" if unknown else
                  "observed_within_tolerance_smokes_only" if len(observed) == 2 else "pending_smokes")
        configs.append({"model": model["id"], "smokes_observed": len(observed), "status": status})
    checkpoint = {"plan_sha256": sha(PLAN.read_bytes()), "complete": len(rows) == plan["smoke_calls"],
                  "configurations": configs, "results": rows,
                  "limits": "Smoke observations only; later breaches can separate the entire configuration"}
    save_json(ROOT / "mvp/smoke-checkpoint.json", checkpoint)
    return checkpoint


def observations(plan, ledger, runtime):
    """All planned attempts remain visible; failed outcomes never disappear."""
    packets = {p["packet_id"]: p for p in map(strict_json,
        (ROOT / "mvp/data/public-packets.jsonl").read_text(encoding="utf-8").splitlines())}
    gold = {g["packet_id"]: g for g in map(strict_json,
        (ROOT / "mvp/data/private-gold.jsonl").read_text(encoding="utf-8").splitlines())}
    models = []
    detailed = []
    smoke_results = []
    for job in plan["jobs"]:
        if job["phase"] == "evaluation":
            continue
        request_id = job["spec"]["request_id"]
        row = ledger.connection.execute("SELECT state FROM batches WHERE batch_id=?", (request_id,)).fetchone()
        if row is None or row["state"] in {"reserved", "void"}:
            continue
        path = runtime / "results" / (request_id + ".json")
        if row["state"] == "settled" and path.exists():
            smoke_results.append(verified_saved_result(ledger, job, path))
        else:
            smoke_results.append({"request_id": request_id, "model": job["spec"]["model"],
                "phase": job["phase"], "packet_id": job["packet_id"], "status": "unresolved"})
    for model in plan["models"]:
        attempts = succeeded = schema = status = witnesses = mechanical = 0
        cost = Decimal(0)
        complete_billing = True
        receipts = []
        for job in plan["jobs"]:
            if job["phase"] != "evaluation" or job["spec"]["model"] != model["id"]:
                continue
            request_id = job["spec"]["request_id"]
            row = ledger.connection.execute("SELECT state FROM batches WHERE batch_id=?", (request_id,)).fetchone()
            if row is None or row["state"] in {"reserved", "void"}:
                continue
            attempts += 1
            path = runtime / "results" / (request_id + ".json")
            if row["state"] != "settled" or not path.exists():
                complete_billing = False
                detailed.append({"request_id": request_id, "model": job["spec"]["model"], "phase": job["phase"],
                                 "packet_id": job["packet_id"], "status": "unresolved", "semantic_score": None})
                continue
            result = verified_saved_result(ledger, job, path)
            receipts.append(sha(path.read_bytes()))
            cost += Decimal(result["charged_usd"])
            score = score_mvp_response(packets[job["packet_id"]], gold[job["packet_id"]], result["response_text"] or "")
            completed = result["finish_reason"] == "stop" and bool(result["response_text"])
            # Length-truncated answers cannot quietly enter the completed-only
            # numerator, even if the visible prefix happened to be valid JSON.
            if completed:
                succeeded += 1
                schema += int(score["schema_valid"])
                status += int(score["status_agreement"])
                witnesses += int(score["complete_required_witness_set"])
                mechanical += int(score["mechanical_agreement"])
            detailed.append({"request_id": request_id, "completed": completed, "result": result, "diagnostics": score})
        if attempts:
            models.append({"model_id": model["id"], "attempts": attempts,
                "succeeded_evaluations": succeeded, "schema_valid": schema,
                "status_agreements": status, "complete_witness_sets": witnesses,
                "mechanical_agreements": mechanical, "semantic_score": None, "expert_correctness": None,
                "cost_usd": str(cost) if complete_billing else None,
                "receipt_sha256": digest(receipts),
                "notes": "Requested resource setting; see live-results.html for observed cap flags and whole-configuration eligibility. Evaluation counts retain every attempt. Answers remain agent-proposed."})
    detailed_report = {"run_id": plan["run_id"], "plan_sha256": sha(PLAN.read_bytes()),
                       "ledger": ledger.snapshot(), "results": detailed, "smoke_results": smoke_results}
    save_json(ROOT / "mvp/observations-detail.json", detailed_report)
    dto = {"schema_version": "tv4-mvp-observations-1", "run_id": plan["run_id"],
           "source_artifact_sha256": sha((ROOT / "mvp/observations-detail.json").read_bytes()),
           "resource_label": RESOURCE_LABEL, "models": models}
    save_json(ROOT / "mvp/observations.json", dto)
    return dto


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("plan", "check", "preflight", "status", "collect", "reconcile", "report"))
    parser.add_argument("--env-file", type=Path)
    parser.add_argument("--limit", type=int, default=12)
    parser.add_argument("--request-id")
    args = parser.parse_args()
    if args.action == "collect" and not 1 <= args.limit <= 192:
        raise ValueError("Collection limit must be between 1 and 192")
    verify_bundle()
    if args.action == "plan":
        plan = build_plan(ROOT)
        if PLAN.exists() and read_json(PLAN) != plan:
            raise ValueError("An existing frozen plan differs. Archive it after verifying no collection has started; do not overwrite it.")
        save_json(PLAN, plan)
        print(json.dumps(describe(plan), indent=2))
        return
    plan = read_json(PLAN)
    verify_plan(ROOT, plan, check_age=args.action == "collect")
    if args.action == "check":
        print(json.dumps({"verified": True, **describe(plan)}, indent=2))
        return
    # Missing credentials must not create an empty ledger that accidentally
    # binds a future revision before the first actual collection is possible.
    transport = None
    if args.action in {"collect", "preflight"}:
        if plan["live_blockers"]:
            raise ValueError("Live collection is pending: " + "; ".join(plan["live_blockers"]))
        transport = OpenRouterTransport(load_key(args.env_file))
    runtime = runtime_directory()
    if args.action == "preflight":
        print(json.dumps(key_preflight(transport, runtime, plan, required_usd="0"), indent=2))
        return
    ledger_path = runtime / "spending.sqlite3"
    if args.action == "collect":
        first = plan["jobs"][0]["spec"]
        required = (str(cost_bound(first["quote"], first["input_token_cap"], first["generated_token_cap"]))
                    if not ledger_path.exists() else "0")
        # An uncapped, exhausted or wrong credential must not create an empty
        # ledger that freezes an unstarted plan. Checks repeat before each POST.
        key_preflight(transport, runtime, plan, required_usd=required)
    if args.action in {"status", "report", "reconcile"} and not ledger_path.exists():
        print(json.dumps({"status": "not_started", "inference_calls": 0, "spent_usd": "0.00"}))
        return
    if args.action == "collect" and plan["live_blockers"]:
        raise ValueError("Live collection is pending: " + "; ".join(plan["live_blockers"]))
    with CollectionLedger(ledger_path, plan, cap_usd=plan["operational_cap_usd"], holdback_usd=plan["holdback_usd"]) as ledger:
        if args.action == "status":
            print(json.dumps(ledger.snapshot(), indent=2))
            return
        if args.action == "report":
            print(json.dumps(observations(plan, ledger, runtime), indent=2))
            return
        models = {m["id"]: m for m in plan["models"]}
        if args.action == "reconcile":
            jobs = [j for j in plan["jobs"] if j["spec"]["request_id"] == args.request_id]
            if len(jobs) != 1:
                raise ValueError("Supply an exact request ID from the frozen plan")
            job = jobs[0]
            response = read_json(runtime / "results" / (args.request_id + ".transport.json"))
            transport = OpenRouterTransport(load_key(args.env_file))
            bill = transport.generation(response["id"])
            save_json(runtime / "results" / (args.request_id + ".billing.json"), bill)
            try:
                reconcile_job(ledger, job, models[job["spec"]["model"]], response, bill,
                              runtime / "results" / (args.request_id + ".json"))
            except Exception:
                ledger.halt_collection("Explicit reconciliation failed; no POST retry permitted")
                raise
            print(json.dumps(ledger.snapshot(), indent=2))
            return
        snapshot = ledger.snapshot()
        if snapshot["halted"] or snapshot["unresolved_batches"]:
            raise ValueError("Prior incident or ambiguous charge requires explicit reconciliation")
        # A paid, settled smoke is not necessarily a passed smoke: the process
        # may have died between accounting and compatibility validation. Recheck
        # its authenticated saved bytes on every resume, before any next POST.
        checkpoint = smoke_checkpoint(plan, ledger, runtime)
        collecting_smoke = not checkpoint["complete"]
        count = 0
        for job in plan["jobs"]:
            request_id = job["spec"]["request_id"]
            if ledger.connection.execute("SELECT 1 FROM batches WHERE batch_id=?", (request_id,)).fetchone():
                continue
            if collecting_smoke and job["phase"] == "evaluation":
                break
            spec = job["spec"]
            key_preflight(transport, runtime, plan, required_usd=str(cost_bound(spec["quote"],
                spec["input_token_cap"], spec["generated_token_cap"])))
            try:
                result = execute_job(ledger, job, models[spec["model"]], transport,
                                     runtime / "results", data_class="synthetic")
                if job["phase"] in {"smoke_echo", "smoke_schema"}:
                    require_smoke(ledger, job, result)
            except Exception:
                observations(plan, ledger, runtime)
                raise
            print(json.dumps({"request_id": request_id, "phase": job["phase"], "model": result["model"],
                              "charged_usd": result["charged_usd"], "resource_usage": result["resource_usage"],
                              "ledger": ledger.snapshot()}), flush=True)
            count += 1
            if count >= args.limit:
                break
        observations(plan, ledger, runtime)
        if collecting_smoke:
            print(json.dumps({"smoke_checkpoint": smoke_checkpoint(plan, ledger, runtime)}, indent=2), flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        # Values from provider errors, API keys and sponsor materials never enter
        # this CLI's exception print. Detailed trusted local failures are tested.
        reason = str(error) if isinstance(error, (ValueError, BudgetError, RuntimeError)) else "A local file or transport operation failed"
        print(json.dumps({"status": "stopped", "error_type": type(error).__name__, "reason": reason}), file=sys.stderr)
        raise SystemExit(1)
