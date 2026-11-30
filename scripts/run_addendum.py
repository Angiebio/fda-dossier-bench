"""Addendum 1: Claude Opus 5.5 on the frozen thirty-packet corpus, collected exactly as run 4.

Version 1.0 · 30NOV2026 · Flame Johnson (The Real Cat Labs)

Practical: the preregistered plan (mvp/run-plan.json, run 4) is hard-wired to six models and
192 requests, and every file it binds stays untouched. This script builds a separate,
hash-bound plan for one more model and collects it with the run-4 collector's own parts:
make_body, the quote and cost bound, OpenRouterTransport (with its two-minute billing wait),
execute_job and reconcile_job (with the marked inline fallback), CollectionLedger, the smoke
compatibility check and the mechanical scorer. Same thirty packets, same system prompt and
schema, low effort, 4,096-token cap, one attempt per request, two smokes first.

  python -B scripts/run_addendum.py snapshot     # public endpoint quote, no key
  python -B scripts/run_addendum.py plan         # freeze the plan (binds the addendum prereg)
  python -B scripts/run_addendum.py check        # the plan still binds what it names
  python -B scripts/run_addendum.py preflight --env-file <path>
  python -B scripts/run_addendum.py collect --env-file <path> --limit 2    # smokes, then stop
  python -B scripts/run_addendum.py collect --env-file <path> --limit 30   # evaluations
  python -B scripts/run_addendum.py status [--write]
  python -B scripts/run_addendum.py keycheck --env-file <path> --label after   # read-only
  python -B scripts/run_addendum.py report       # observations, analysis, HTML

Set LOCALAPPDATA to the run's own base (FDABench-run5) for every call that touches the ledger.

Philosophical: Angela asked for Opus after seeing the six-model results ("literally everyone
uses claude opus"). A model added after the results is an addendum, and an addendum is honest
only if it is visibly one. So it has its own plan, its own preregistration written before
its first paid call, its own ledger and its own row, and it never joins the preregistered
six-model contrast. It also carries a heavier overlap than any of the six: the agent that
designed and ran the answer-key review, and drafted the key's repairs, runs on Opus 5.5.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
from decimal import Decimal
from html import escape
import hashlib
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
from fda_bench.mvp_runner import (CollectionLedger, OpenRouterTransport, RESOURCE_LABEL, MAX_TOKENS,
    GENERATION_ALLOWANCE, INPUT_OVERHEAD_ALLOWANCE, PLAN_VERSION, SYSTEM, _quote, make_body,
    read_json, save_json, load_key, execute_job, sha, digest, strict_json, score_mvp_response,
    cost_bound, stamp, BudgetError, response_schema, validate_mvp_packet, canonical)
from fda_bench.live_policy import key_budget_receipt
from fda_bench.live_analysis import _weighted, WEIGHTS
from fda_bench.synthetic_mvp import generate_mvp_cases
from build_synthetic_mvp import build_payloads
from run_synthetic_mvp import smoke_compatible, verified_saved_result
from snapshot_catalog import fetch_metadata

MODEL_ID = "anthropic/claude-opus-5.5"
PROVIDER_TAG = "anthropic"
RUN_ID = "addendum-opus-5.5-30NOV2026"
ADD = ROOT / "mvp/addendum-opus-5.5"
PLAN = ADD / "run-plan.json"
CATALOG = ADD / "catalog"
PREREG = "mvp/ADDENDUM-01-OPUS-5.5-30NOV2026.md"
PARENT = "mvp/run-plan.json"
CAP_USD, HOLDBACK_USD = "8", "1"


def packets():
    rows = [strict_json(line) for line in (ROOT / "mvp/data/public-packets.jsonl").read_text(encoding="utf-8").splitlines() if line]
    if len(rows) != 30:
        raise ValueError("Expected the frozen thirty-packet corpus")
    for packet in rows:
        validate_mvp_packet(packet)
    return rows


def verify_bundle():
    for filename, expected in build_payloads().items():
        if (ROOT / "mvp/data" / filename).read_bytes() != expected:
            raise ValueError("Candidate corpus or gold changed: " + filename)


def snapshot():
    if PLAN.exists():
        raise ValueError("A plan is frozen; archive it before refreshing its quote")
    CATALOG.mkdir(parents=True, exist_ok=True)
    url = "https://openrouter.ai/api/v1/models/" + MODEL_ID + "/endpoints"
    raw, _ = fetch_metadata(url)
    filename = MODEL_ID.replace("/", "--") + ".json"
    (CATALOG / filename).write_bytes(raw)
    receipt = {"inference_requests": 0, "receipts": [{"file": filename, "url": url,
               "retrieved_at": datetime.now(timezone.utc).isoformat(), "sha256": sha(raw)}]}
    (CATALOG / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"saved": filename, "bytes": len(raw)}))


def build_addendum_plan(*, dry=False):
    """Deterministic and offline, the run-4 builder's rules for one model. `dry` sizes the
    budget before the preregistration exists (the plan binds it, so it comes first)."""
    parent = read_json(ROOT / PARENT)
    rows = packets()
    receipt = read_json(CATALOG / "receipt.json")["receipts"][0]
    raw = (CATALOG / receipt["file"]).read_bytes()
    if sha(raw) != receipt["sha256"]:
        raise ValueError("Endpoint snapshot hash mismatch")
    data = strict_json(raw)["data"]
    endpoints = [e for e in data["endpoints"] if e["tag"] == PROVIDER_TAG]
    if len(endpoints) != 1:
        raise ValueError("Exactly one pinned provider endpoint is required")
    endpoint = endpoints[0]
    if not {"reasoning", "max_tokens", "response_format"}.issubset(endpoint["supported_parameters"]):
        raise ValueError("Pinned endpoint lacks a requested parameter")
    model = {"id": MODEL_ID, "provider_tag": PROVIDER_TAG, "developer_origin": "US",
             "provider_name": endpoint["provider_name"], "quote": _quote(endpoint, sha(raw)),
             "accepted_returned_models": sorted({MODEL_ID, data.get("id", MODEL_ID), endpoint["name"].split(" | ")[-1]}),
             "quantization": endpoint.get("quantization"), "retrieved_at": receipt["retrieved_at"]}
    # The same wire as run 4: every evaluation body equals Fable 5.2's in run 4 except
    # for the model name and the provider pin's prices. Checked here, not assumed.
    parent_bodies = {j["packet_id"]: json.loads(j["body"]) for j in parent["jobs"]
                     if j["phase"] == "evaluation" and j["spec"]["model"] == "anthropic/claude-fable-5.2"}
    ordered = [("smoke_echo", rows[0]), ("smoke_schema", rows[0])] + [("evaluation", p) for p in rows]
    jobs = []
    for phase, packet in ordered:
        body = make_body(packet, model, data_class="synthetic", smoke_echo=phase == "smoke_echo")
        if phase == "evaluation":
            mine, theirs = json.loads(body), dict(parent_bodies[packet["packet_id"]])
            for side in (mine, theirs):
                side.pop("model")
                side["provider"].pop("max_price")
            if mine != theirs:
                raise ValueError("Addendum wire differs from run 4 beyond model and price pin: " + packet["packet_id"])
        allowance = len(body.encode("utf-8")) + INPUT_OVERHEAD_ALLOWANCE
        if allowance > 20000:
            raise ValueError("Input exceeds the quote's bounded tier envelope")
        request_id = phase + "-" + sha((model["id"] + body).encode())[:28]
        spec = {"request_id": request_id, "model": model["id"], "provider": model["provider_tag"],
                "mode": "sync", "endpoint": "/v1/chat/completions", "body_sha256": sha(body.encode()),
                "quote": model["quote"], "input_token_cap": allowance,
                "generated_token_cap": GENERATION_ALLOWANCE, "reasoning_in_output": True}
        jobs.append({"phase": phase, "packet_id": packet["packet_id"], "body": body, "spec": spec})
    if len(jobs) != 32 or len({j["spec"]["request_id"] for j in jobs}) != 32:
        raise ValueError("Allocation count or request identity collision")
    total = sum((cost_bound(j["spec"]["quote"], j["spec"]["input_token_cap"], j["spec"]["generated_token_cap"])
                 for j in jobs), Decimal(0))
    schema_sha, system_sha = digest(response_schema()), sha(SYSTEM.encode())
    if schema_sha != parent["schema_sha256"] or system_sha != parent["system_prompt_sha256"]:
        raise ValueError("Response schema or system prompt differs from run 4")
    bindings = ["mvp/data/manifest.json", "mvp/data/public-packets.jsonl", "mvp/data/private-gold.jsonl",
                "mvp/data/pattern-records.json", "src/fda_bench/synthetic_mvp.py", "src/fda_bench/mvp_runner.py",
                "src/fda_bench/budget.py", "src/fda_bench/live_policy.py", "src/fda_bench/live_analysis.py",
                "scripts/build_synthetic_mvp.py", "scripts/run_synthetic_mvp.py", "scripts/run_addendum.py",
                "mvp/addendum-opus-5.5/catalog/receipt.json", PREREG, PARENT]
    return {"schema_version": PLAN_VERSION + "-addendum-1", "run_id": RUN_ID,
            "addendum_to": {"plan": PARENT, "plan_sha256": sha((ROOT / PARENT).read_bytes()), "run": "run 4"},
            "added_after_results": True,
            "reason": "Added after the six-model results were seen, at the study lead's request",
            "study_status": "agent_proposed_answers_no_expert_gold", "data_class": "synthetic",
            "resource_label": RESOURCE_LABEL, "schema_sha256": schema_sha, "system_prompt_sha256": system_sha,
            "bindings": {name: (sha((ROOT / name).read_bytes()) if not (dry and not (ROOT / name).exists()) else None)
                         for name in bindings},
            "models": [model], "jobs": jobs, "evaluation_calls": 30, "smoke_calls": 2,
            "requested_generation_cap": MAX_TOKENS, "generation_reservation_allowance": GENERATION_ALLOWANCE,
            "reservation_usd": str(total), "holdback_usd": HOLDBACK_USD, "operational_cap_usd": CAP_USD,
            "within_budget": total + Decimal(HOLDBACK_USD) <= Decimal(CAP_USD),
            "route_weights": parent["route_weights"],
            "author_overlap": ["answer-key review designed and run, and the key's post-panel repairs drafted, by an agent running on Claude Opus 5.5",
                               "drafting model of the patterns: Claude Fable 5.2, as recorded by the drafting agent",
                               "TV-4 OpenAI-family construction and scoring"],
            "contrast": "Reported as a separate addendum row; not part of the preregistered six-model author-overlap contrast",
            "interpretation": "Mechanical diagnostics only; no model capability ranking"}


def verify(plan, *, check_age):
    if canonical(plan) != canonical(build_addendum_plan()):
        raise ValueError("Addendum plan or a bound file changed; no dispatch permitted")
    if not plan["within_budget"]:
        raise BudgetError("Reservations plus holdback exceed the addendum cap")
    if check_age:
        age = (datetime.now(timezone.utc) - datetime.fromisoformat(plan["models"][0]["retrieved_at"])).total_seconds()
        if age < -60 or age > 86400:
            raise ValueError("Endpoint quote is outside its 24-hour collection window")


def runtime_directory():
    base = os.environ.get("LOCALAPPDATA")
    if not base or "FDABench-run5" not in base:
        raise ValueError("Set LOCALAPPDATA to the addendum's own base (…\\FDABench-run5)")
    destination = Path(base).resolve() / "TV4FDABench" / RUN_ID
    if any(part.lower() == "onedrive" for part in destination.parts):
        raise ValueError("The SQLite collection ledger must be outside OneDrive")
    destination.mkdir(parents=True, exist_ok=True)
    return destination


def key_preflight(transport, runtime, plan, *, required_usd, label=None):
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
    if label:
        save_json(ADD / f"key-reading-{label}.json", receipt)
    return receipt


def require_smoke(ledger, job, result):
    if not smoke_compatible(job, result):
        ledger.halt_collection("Frozen transport smoke failed; no prompt tuning or automatic retry")
        raise ValueError("Transport smoke failed; retain its cost and stop before evaluation")


def smokes_passed(plan, ledger, runtime):
    passed = 0
    for job in plan["jobs"]:
        if job["phase"] == "evaluation":
            continue
        row = ledger.connection.execute("SELECT state FROM batches WHERE batch_id=?", (job["spec"]["request_id"],)).fetchone()
        if row is None:
            continue
        if row["state"] != "settled":
            raise ValueError("A smoke has no settled, compatible result")
        require_smoke(ledger, job, verified_saved_result(ledger, job, runtime / "results" / (job["spec"]["request_id"] + ".json")))
        passed += 1
    return passed


def observations(plan, ledger, runtime):
    detail = []
    for job in plan["jobs"]:
        request_id = job["spec"]["request_id"]
        row = ledger.connection.execute("SELECT state FROM batches WHERE batch_id=?", (request_id,)).fetchone()
        if row is None or row["state"] in {"reserved", "void"}:
            continue
        path = runtime / "results" / (request_id + ".json")
        if row["state"] != "settled" or not path.exists():
            detail.append({"request_id": request_id, "phase": job["phase"], "packet_id": job["packet_id"], "status": "unresolved"})
            continue
        detail.append({"request_id": request_id, "phase": job["phase"], "packet_id": job["packet_id"],
                       "status": "settled", "result": verified_saved_result(ledger, job, path)})
    out = {"run_id": plan["run_id"], "plan_sha256": sha(PLAN.read_bytes()), "ledger": ledger.snapshot(), "results": detail}
    save_json(ADD / "observations-detail.json", out)
    return out


def analyze(plan, detail):
    """The run-4 analysis's rules for one model: completed-only numerators over a fixed
    thirty, the same outcome labels, the same route weights."""
    if detail["plan_sha256"] != sha(PLAN.read_bytes()):
        raise ValueError("Observation detail is not bound to this plan")
    cases = {c["packet"]["packet_id"]: c for c in generate_mvp_cases()}
    rows, outcomes, values, confusions, near_miss = [], Counter(), {}, [], {"valid": 0, "flagged": 0, "other": 0}
    eval_cost, smoke_cost, max_tokens, cap_flags = Decimal(0), Decimal(0), 0, 0
    for item in detail["results"]:
        result = item.get("result")
        if item["phase"] != "evaluation":
            smoke_cost += Decimal(result["charged_usd"]) if result else Decimal(0)
            continue
        case = cases[item["packet_id"]]
        text = result.get("response_text") if result else None
        finish = result.get("finish_reason") if result else None
        completed = bool(result) and finish == "stop" and bool(text)
        score = score_mvp_response(case["packet"], case["gold"], text or "")
        agree = int(completed and bool(score["mechanical_agreement"]))
        status = int(completed and bool(score["status_agreement"]))
        if result is None:
            outcome = "unresolved_transport"
        elif finish != "stop":
            outcome = "truncated" if finish == "length" else "transport_noncompletion"
        elif not text:
            outcome = "empty_response"
        elif not score["schema_valid"]:
            outcome = "malformed_response"
        elif score.get("abstained"):
            outcome = "abstention"
        elif agree:
            outcome = "mechanical_agreement"
        elif not status:
            outcome = "candidate_state_disagreement"
        else:
            outcome = "citation_or_format_disagreement"
        outcomes[outcome] += 1
        values[item["packet_id"]] = Decimal(agree)
        gold = case["gold"]["candidate_disposition"]
        said = json.loads(text)["disposition"] if completed and score["schema_valid"] else None
        # "Flagged a problem that was not there" = a valid answer to a supported near miss
        # that called it inadequate or not evidenced (the README's run-4 sentence).
        if gold == "supported" and completed and score["schema_valid"]:
            near_miss["valid"] += 1
            near_miss["flagged"] += int(said in {"inadequate", "not_evidenced"})
        if result:
            eval_cost += Decimal(result["charged_usd"])
            usage = result.get("resource_usage") or {}
            max_tokens = max(max_tokens, usage.get("combined_tokens") or 0)
            cap_flags += int(usage.get("tolerance_exceeded") is True)
        if not agree:
            confusions.append({"packet_id": item["packet_id"], "family_id": case["family_id"], "route": case["packet"]["route"],
                               "key": gold, "model": said, "outcome": outcome,
                               "summary": json.loads(text)["summary"] if said else None,
                               "finding_issue": (json.loads(text)["findings"][0]["issue"] if said and json.loads(text)["findings"] else None)})
        rows.append({"packet_id": item["packet_id"], "outcome": outcome, "agreement": agree, "key": gold, "model": said})
    if len(values) != 30:
        raise ValueError(f"Expected thirty evaluation attempts, found {len(values)}")
    weighted, _ = _weighted(values, cases)
    analysis = {"schema_version": "tv4-addendum-analysis-1", "run_id": plan["run_id"], "plan_sha256": detail["plan_sha256"],
                "model": MODEL_ID, "resource_label": RESOURCE_LABEL,
                "mechanical_agreements": sum(values.values()), "planned_evaluations": 30,
                "route_weighted_mechanical_agreement": str(weighted.quantize(Decimal("0.0001"))),
                "outcome_counts": dict(outcomes),
                "supported_near_misses": {"valid_answers": near_miss["valid"], "flagged_a_problem": near_miss["flagged"]},
                "misses": confusions, "per_case": rows,
                "evaluation_cost_usd": str(eval_cost), "smoke_cost_usd": str(smoke_cost),
                "maximum_reported_combined_tokens": max_tokens, "tolerance_cap_exceptions": cap_flags,
                "ledger": detail["ledger"], "author_overlap": plan["author_overlap"], "contrast": plan["contrast"],
                "semantic_score": None, "expert_correctness": None}
    save_json(ADD / "analysis.json", analysis)
    (ROOT / "demo/addendum-opus-5.5.html").write_text(render(analysis), encoding="utf-8")
    return analysis


def render(a):
    misses = "".join(f"<tr><td>{escape(m['packet_id'])}</td><td>{escape(m['route'])}</td><td>{escape(m['key'])}</td>"
                     f"<td>{escape(str(m['model']))}</td><td>{escape(m['outcome'])}</td><td>{escape(m['summary'] or '')}</td></tr>"
                     for m in a["misses"])
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>FDA Dossier Bench · Addendum 1 · Claude Opus 5.5</title>
<style>body{{font:16px/1.5 system-ui,sans-serif;max-width:60rem;margin:2rem auto;padding:0 1rem;color:#111}}table{{border-collapse:collapse;width:100%;font-size:.9rem}}td,th{{border-top:1px solid #ccc;padding:.4rem;text-align:left;vertical-align:top}}.note{{background:#f3f1ea;padding:1rem}}</style></head><body>
<p>FDA DOSSIER BENCH · ADDENDUM 1 · 30 NOVEMBER 2026</p>
<h1>Claude Opus 5.5, added after the results</h1>
<p class="note">Added after the six-model results were seen, at the study lead's request. Same thirty packets, system prompt, schema, settings and scorer as run 4; its own plan, preregistration and ledger. <strong>Author overlap:</strong> the agent that designed and ran the answer-key review, and drafted the key's post-panel repairs, runs on Claude Opus 5.5, so this score is not an independent measure. It is not part of the preregistered six-model contrast.</p>
<p><strong>{a['mechanical_agreements']} / 30</strong> in agreement · route-weighted {escape(a['route_weighted_mechanical_agreement'])} · evaluation cost ${escape(a['evaluation_cost_usd'])} (smokes ${escape(a['smoke_cost_usd'])}) · on supported near misses, {a['supported_near_misses']['flagged_a_problem']} of {a['supported_near_misses']['valid_answers']} valid answers flagged a problem</p>
<p>Outcomes: {escape(json.dumps(a['outcome_counts']))} · largest reported completion {a['maximum_reported_combined_tokens']} tokens · cap exceptions {a['tolerance_cap_exceptions']}</p>
<h2>Misses</h2><table><tr><th>Case</th><th>Route</th><th>Key</th><th>Model</th><th>Outcome</th><th>Model's summary</th></tr>{misses}</table>
<p>Every response and billing receipt is in <code>runs/run-5/</code>. Plan: <code>mvp/addendum-opus-5.5/run-plan.json</code>. Preregistration: <code>mvp/ADDENDUM-01-OPUS-5.5-30NOV2026.md</code>.</p>
</body></html>
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("snapshot", "plan", "dry", "check", "preflight", "collect", "status", "keycheck", "report"))
    parser.add_argument("--env-file", type=Path)
    parser.add_argument("--limit", type=int, default=2)
    parser.add_argument("--label")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    verify_bundle()
    if args.action == "snapshot":
        return snapshot()
    if args.action == "dry":
        plan = build_addendum_plan(dry=True)
        print(json.dumps({k: plan[k] for k in ("reservation_usd", "holdback_usd", "operational_cap_usd", "within_budget")}
                         | {"provider": plan["models"][0]["provider_name"], "quote": plan["models"][0]["quote"],
                            "accepted": plan["models"][0]["accepted_returned_models"]}, indent=2))
        return
    if args.action == "plan":
        plan = build_addendum_plan()
        if PLAN.exists() and read_json(PLAN) != plan:
            raise ValueError("An existing frozen addendum plan differs; archive it before replacing it")
        save_json(PLAN, plan)
        print(json.dumps({"plan_sha256": sha(PLAN.read_bytes()), "reservation_usd": plan["reservation_usd"],
                          "within_budget": plan["within_budget"]}, indent=2))
        return
    plan = read_json(PLAN)
    verify(plan, check_age=args.action == "collect")
    if args.action == "check":
        print(json.dumps({"verified": True, "plan_sha256": sha(PLAN.read_bytes()), "jobs": len(plan["jobs"])}))
        return
    if args.action == "report":
        runtime = runtime_directory()
        with CollectionLedger(runtime / "spending.sqlite3", plan, cap_usd=CAP_USD, holdback_usd=HOLDBACK_USD) as ledger:
            detail = observations(plan, ledger, runtime)
        a = analyze(plan, detail)
        print(json.dumps({k: a[k] for k in ("mechanical_agreements", "route_weighted_mechanical_agreement", "outcome_counts",
                                            "supported_near_misses", "evaluation_cost_usd", "smoke_cost_usd",
                                            "maximum_reported_combined_tokens", "tolerance_cap_exceptions")}, indent=2))
        return
    runtime = runtime_directory()
    if args.action in {"preflight", "keycheck", "collect"}:
        transport = OpenRouterTransport(load_key(args.env_file))
    if args.action in {"preflight", "keycheck"}:
        print(json.dumps(key_preflight(transport, runtime, plan, required_usd="0", label=args.label), indent=2))
        return
    ledger_path = runtime / "spending.sqlite3"
    if args.action == "status":
        if not ledger_path.exists():
            print(json.dumps({"status": "not_started"}))
            return
        with CollectionLedger(ledger_path, plan, cap_usd=CAP_USD, holdback_usd=HOLDBACK_USD) as ledger:
            snap = ledger.snapshot()
        if args.write:
            save_json(Path(os.environ["LOCALAPPDATA"]) / "ledger-snapshot.json", snap)
        print(json.dumps(snap, indent=2))
        return
    # collect
    first = plan["jobs"][0]["spec"]
    key_preflight(transport, runtime, plan, label=None if ledger_path.exists() else "before",
                  required_usd=str(cost_bound(first["quote"], first["input_token_cap"], first["generated_token_cap"]))
                  if not ledger_path.exists() else "0")
    with CollectionLedger(ledger_path, plan, cap_usd=CAP_USD, holdback_usd=HOLDBACK_USD) as ledger:
        snap = ledger.snapshot()
        if snap["halted"] or snap["unresolved_batches"]:
            raise ValueError("Prior incident or ambiguous charge requires explicit reconciliation")
        collecting_smoke = smokes_passed(plan, ledger, runtime) < 2
        count = 0
        model = plan["models"][0]
        for job in plan["jobs"]:
            spec = job["spec"]
            if ledger.connection.execute("SELECT 1 FROM batches WHERE batch_id=?", (spec["request_id"],)).fetchone():
                continue
            if collecting_smoke and job["phase"] == "evaluation":
                break
            key_preflight(transport, runtime, plan, required_usd=str(cost_bound(spec["quote"], spec["input_token_cap"], spec["generated_token_cap"])))
            try:
                result = execute_job(ledger, job, model, transport, runtime / "results", data_class="synthetic")
                if job["phase"] != "evaluation":
                    require_smoke(ledger, job, result)
            except Exception:
                observations(plan, ledger, runtime)
                raise
            print(json.dumps({"request_id": spec["request_id"], "phase": job["phase"], "packet_id": job["packet_id"],
                              "charged_usd": result["charged_usd"], "finish": result["finish_reason"],
                              "billing_source": result["billing"].get("billing_source", "generation")}), flush=True)
            count += 1
            if count >= args.limit:
                break
        observations(plan, ledger, runtime)
        print(json.dumps({"ledger": ledger.snapshot()}, indent=2), flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        reason = str(error) if isinstance(error, (ValueError, BudgetError, RuntimeError)) else "A local file or transport operation failed"
        print(json.dumps({"status": "stopped", "error_type": type(error).__name__, "reason": reason}), file=sys.stderr)
        raise SystemExit(1)
