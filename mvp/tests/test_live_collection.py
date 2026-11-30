"""Independent probes for the prospective live policy, without paid inference.

Purpose: catch resource-accounting and phase-boundary mistakes before a real
request. The fake transport has explicit counters and uses the actual durable
ledger. Synthetic echo/abstention responses exist only in temporary test folders;
they must never become an observed-results artifact in the repository.
"""
from contextlib import redirect_stdout
import copy
from datetime import datetime, timezone
from decimal import Decimal
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
from fda_bench import mvp_runner as runner
from fda_bench.budget import BudgetError
from fda_bench.live_policy import classify_usage, key_budget_receipt

_spec = importlib.util.spec_from_file_location("tv4_independent_live_cli", ROOT / "scripts/run_synthetic_mvp.py")
cli = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cli)
NOW = datetime(2026, 11, 22, 12, 0, tzinfo=timezone.utc)


def usage(total=4000, reasoning=3000):
    value = {"completion_tokens": total}
    if reasoning is not None:
        value["completion_tokens_details"] = {"reasoning_tokens": reasoning}
    return value


class UsagePolicyTests(unittest.TestCase):
    def test_reasoning_is_a_subset_not_added_again(self):
        result = classify_usage(usage(), {"native_tokens_completion": 4000, "native_tokens_reasoning": 3000})
        self.assertEqual(result["combined_tokens"], 4000)
        self.assertEqual(result["reasoning_tokens"], 3000)
        self.assertEqual(result["visible_tokens"], 1000)
        self.assertEqual(result["accounting_status"], "known")
        self.assertFalse(result["nominal_exceeded"])
        self.assertFalse(result["tolerance_exceeded"])

    def test_exact_nominal_and_analytical_boundaries(self):
        for total, nominal, tolerated in ((4096, False, False), (4097, True, False),
                                           (4106, True, False), (4107, True, True)):
            with self.subTest(total=total):
                result = classify_usage(usage(total, 1))
                self.assertIs(result["nominal_exceeded"], nominal)
                self.assertIs(result["tolerance_exceeded"], tolerated)
                self.assertEqual(result["combined_tokens"], total)

    def test_absent_optional_breakdown_does_not_invent_tokens(self):
        result = classify_usage({"completion_tokens": 4000})
        self.assertEqual(result["accounting_status"], "known")
        self.assertEqual(result["combined_tokens"], 4000)
        self.assertIsNone(result["reasoning_tokens"])
        self.assertIsNone(result["visible_tokens"])

    def test_missing_or_invalid_total_is_unknown_not_zero(self):
        for total in (None, True, -1, "4000", 4000.0, Decimal("4000")):
            with self.subTest(total=total):
                result = classify_usage(usage(total))
                self.assertEqual(result["accounting_status"], "unknown")
                self.assertIsNone(result["combined_tokens"])
                self.assertIsNone(result["tolerance_exceeded"])
        self.assertEqual(classify_usage(None)["accounting_status"], "unknown")

    def test_invalid_or_impossible_reasoning_is_unknown(self):
        for reasoning in (-1, True, "3000", 4001):
            with self.subTest(reasoning=reasoning):
                self.assertEqual(classify_usage(usage(4000, reasoning))["accounting_status"], "unknown")
        self.assertEqual(classify_usage({"completion_tokens": 10,
                                         "completion_tokens_details": []})["accounting_status"], "unknown")

    def test_native_disagreement_keeps_reported_total_and_breach(self):
        result = classify_usage(usage(5000, 2000), {"native_tokens_completion": 4900,
                                                  "native_tokens_reasoning": 2000})
        self.assertEqual(result["accounting_status"], "unknown")
        self.assertEqual(result["combined_tokens"], 5000)
        self.assertTrue(result["nominal_exceeded"])
        self.assertTrue(result["tolerance_exceeded"])

    def test_native_reasoning_cannot_exceed_total_when_response_split_absent(self):
        result = classify_usage(usage(4000, None), {"native_tokens_completion": 4000,
                                                  "native_tokens_reasoning": 5000})
        self.assertEqual(result["accounting_status"], "unknown")
        self.assertEqual(result["combined_tokens"], 4000)


class KeyPolicyTests(unittest.TestCase):
    def receipt(self, data, required="0.25"):
        return key_budget_receipt({"data": data}, required_usd=required, now=NOW)

    def test_finite_hundred_dollar_key_is_allowed_with_local_project_limit(self):
        result = self.receipt({"limit": "100", "limit_remaining": "75", "limit_reset": None})
        self.assertTrue(result["finite_provider_cap_verified"])
        self.assertEqual(Decimal(result["effective_remaining_usd"]), Decimal("75"))

    def test_unlimited_key_cannot_inherit_a_local_hard_cap(self):
        with self.assertRaises(BudgetError):
            self.receipt({"limit": None, "limit_remaining": None})

    def test_missing_half_of_cap_is_not_assumed_unlimited_or_zero(self):
        for data in ({"limit": "100"}, {"limit_remaining": "10"}):
            with self.subTest(data=data), self.assertRaises(ValueError):
                self.receipt(data)

    def test_all_applicable_caps_use_the_smallest_remaining_amount(self):
        data = {"limit": "100", "limit_remaining": "75", "budgets": [
            {"scope": "workspace", "limit_usd": "20", "remaining_usd": "0.24", "reset_interval": "daily"}]}
        with self.assertRaises(BudgetError):
            self.receipt(data)
        result = self.receipt(data, "0.24")
        self.assertEqual(Decimal(result["effective_remaining_usd"]), Decimal("0.24"))

    def test_resetting_cap_is_disclosed_and_does_not_reset_project_ledger(self):
        for reset in (None, "daily", "weekly", "monthly", "lifetime"):
            with self.subTest(reset=reset):
                result = self.receipt({"limit": "100", "limit_remaining": "1", "limit_reset": reset})
                self.assertEqual(result["budgets"][0]["reset_interval"], reset)
        with self.assertRaises(ValueError):
            self.receipt({"limit": "100", "limit_remaining": "1", "limit_reset": "hourly"})

    def test_insufficient_remaining_and_malformed_money_reject(self):
        with self.assertRaises(BudgetError):
            self.receipt({"limit": "100", "limit_remaining": "0.249999999"})
        for value in (True, "NaN", "Infinity", "-1", 0.25):
            with self.subTest(value=value), self.assertRaises((ValueError, BudgetError)):
                self.receipt({"limit": "100", "limit_remaining": value})
        with self.assertRaises(ValueError):
            self.receipt({"limit": "100", "limit_remaining": "101"})

    def test_expired_and_management_credentials_reject(self):
        base = {"limit": "100", "limit_remaining": "75"}
        for extra in ({"expires_at": "2026-11-22T11:59:59Z"},
                      {"expires_at": "2026-11-23T12:00:00"},
                      {"is_management_key": True}, {"is_provisioning_key": True}):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                self.receipt({**base, **extra})

    def test_metadata_receipt_does_not_contain_labels_ids_or_key_material(self):
        data = {"limit": "100", "limit_remaining": "75", "label": "PRIVATE KEY LABEL",
                "hash": "private-key-hash", "key": "sk-or-testnotasecret", "workspace_id": "private-id",
                "budgets": [{"scope": "private-scope-label", "limit_usd": "20", "remaining_usd": "1",
                             "reset_interval": None, "id": "secret-budget-id", "label": "private budget"}]}
        before = copy.deepcopy(data)
        encoded = json.dumps(self.receipt(data))
        for value in ("PRIVATE KEY LABEL", "private-key-hash", "sk-or-testnotasecret", "private-id",
                      "private-scope-label", "secret-budget-id", "private budget"):
            self.assertNotIn(value, encoded)
        self.assertEqual(data, before)

    def test_explicit_env_file_wins_over_an_ambient_shared_key(self):
        with tempfile.TemporaryDirectory(prefix="tv4-env-fixture-") as directory:
            path = Path(directory) / "private.env"
            path.write_text('OPENROUTER_API_KEY="sk-or-ownedfixture"\n', encoding="utf-8")
            with patch.dict(os.environ, {"OPENROUTER_API_KEY": "sk-or-sharedfixture"}, clear=True):
                self.assertEqual(runner.load_key(path), "sk-or-ownedfixture")

    def test_missing_or_invalid_explicit_file_never_falls_back_to_shared_key(self):
        with tempfile.TemporaryDirectory(prefix="tv4-env-fixture-") as directory:
            path = Path(directory) / "private.env"
            with patch.dict(os.environ, {"OPENROUTER_API_KEY": "sk-or-sharedfixture"}, clear=True):
                with self.assertRaises(FileNotFoundError):
                    runner.load_key(path)
                path.write_text("OPENROUTER_API_KEY=invalid\n", encoding="utf-8")
                with self.assertRaises(ValueError):
                    runner.load_key(path)

    def test_absent_key_is_an_explicit_error(self):
        with patch.dict(os.environ, {}, clear=True), self.assertRaises(ValueError):
            runner.load_key()


class FakeTransport:
    """Plan-sequenced offline responses; every POST and GET is counted."""
    def __init__(self, plan, *, total=4200, cost="0.001", metadata=None):
        self.jobs = plan["jobs"]
        self.models = {row["id"]: row for row in plan["models"]}
        self.total, self.cost = total, cost
        self.posts = []
        self.gets = []
        self.metadata_calls = 0
        self.fingerprint = "f" * 64
        self.metadata = metadata if metadata is not None else {"data": {"limit": "100", "limit_remaining": "75"}}
        self.current = None

    def post(self, raw):
        job = self.jobs[len(self.posts)]
        if runner.sha(raw) != job["spec"]["body_sha256"]:
            raise AssertionError("Dispatch did not follow the frozen body/order")
        self.posts.append(job["spec"]["request_id"])
        model = self.models[job["spec"]["model"]]
        content = '{"ok":true}' if job["phase"] == "smoke_echo" else json.dumps({
            "packet_id": job["packet_id"], "disposition": "unable_to_assess", "summary": "Offline fixture only.",
            "witnesses": [], "findings": []})
        total = self.total if model["id"] == "google/gemini-4-carbon" else 100
        reasoning = min(3000, total)
        self.current = {"id": "gen-fixture-" + str(len(self.posts)), "model": model["id"],
            "provider": model["provider_name"], "usage": {**usage(total, reasoning), "cost": Decimal(self.cost)},
            "choices": [{"finish_reason": "stop", "message": {"content": content}}]}
        return copy.deepcopy(self.current)

    def generation(self, remote):
        self.gets.append(remote)
        return {"data": {"id": self.current["id"], "model": self.current["model"],
            "provider_name": self.current["provider"], "is_byok": False, "total_cost": Decimal(self.cost),
            "native_tokens_prompt": 100, "native_tokens_completion": self.current["usage"]["completion_tokens"],
            "native_tokens_reasoning": self.current["usage"]["completion_tokens_details"]["reasoning_tokens"]}}

    def key_metadata(self):
        self.metadata_calls += 1
        return copy.deepcopy(self.metadata)

    def credential_fingerprint(self):
        return self.fingerprint


class LiveCollectionBoundaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = runner.build_plan(ROOT)

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="tv4-live-independent-")
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.runtime = self.directory / "runtime"
        self.runtime.mkdir()
        self.output_root = self.directory / "package"
        self.output_root.mkdir()
        self.plan_path = self.output_root / "mvp/run-plan.json"
        runner.save_json(self.plan_path, self.plan)
        # Real corpus files are read only; all mock receipts and derived reports
        # are redirected to the disposable package root below.
        for name in ("public-packets.jsonl", "private-gold.jsonl"):
            path = self.output_root / "mvp/data" / name
            path.parent.mkdir(exist_ok=True)
            path.write_bytes((ROOT / "mvp/data" / name).read_bytes())

    def invoke(self, transport, *args):
        with patch.object(cli, "ROOT", self.output_root), patch.object(cli, "PLAN", self.plan_path), \
             patch.object(cli, "verify_bundle"), patch.object(cli, "verify_plan"), \
             patch.object(cli, "runtime_directory", return_value=self.runtime), \
             patch.object(cli, "load_key", return_value="sk-or-testnotasecret"), \
             patch.object(cli, "OpenRouterTransport", return_value=transport), \
             patch.object(sys, "argv", ["run_synthetic_mvp.py", *args]), redirect_stdout(io.StringIO()):
            cli.main()

    def test_plan_preserves_the_allocation_and_gemini_pair_first(self):
        jobs = self.plan["jobs"]
        self.assertEqual(len(jobs), 192)
        self.assertEqual([j["phase"] for j in jobs[:2]], ["smoke_echo", "smoke_schema"])
        self.assertEqual({j["spec"]["model"] for j in jobs[:2]}, {"google/gemini-4-carbon"})
        self.assertTrue(all(j["phase"] != "evaluation" for j in jobs[:12]))
        self.assertTrue(all(j["phase"] == "evaluation" for j in jobs[12:]))
        self.assertEqual(len({j["spec"]["request_id"] for j in jobs}), 192)
        self.assertEqual(self.plan["live_blockers"], [])

    def test_large_limit_cannot_cross_smoke_checkpoint_and_overcap_is_labeled(self):
        transport = FakeTransport(self.plan)
        self.invoke(transport, "collect", "--limit", "192")
        self.assertEqual(len(transport.posts), 12)
        self.assertEqual(len(transport.gets), 12)
        self.assertGreaterEqual(transport.metadata_calls, 12)
        checkpoint = runner.read_json(self.output_root / "mvp/smoke-checkpoint.json")
        self.assertTrue(checkpoint["complete"])
        gemini = next(row for row in checkpoint["configurations"] if row["model"] == "google/gemini-4-carbon")
        self.assertEqual(gemini["status"], "separate_over_tolerance")
        with runner.CollectionLedger(self.runtime / "spending.sqlite3", self.plan) as ledger:
            self.assertFalse(ledger.snapshot()["halted"])
            self.assertEqual(Decimal(ledger.snapshot()["settled_usd"]), Decimal(".012"))
        detail = runner.read_json(self.output_root / "mvp/observations-detail.json")
        self.assertEqual(len(detail["smoke_results"]), 12)
        self.assertEqual(detail["results"], [])
        self.invoke(transport, "collect", "--limit", "1")
        self.assertEqual(len(transport.posts), 13)
        detail = runner.read_json(self.output_root / "mvp/observations-detail.json")
        self.assertEqual(len(detail["results"]), 1)
        self.assertEqual(len(detail["smoke_results"]), 12)

    def test_dollar_overrun_still_halts_even_though_cap_exception_is_allowed(self):
        transport = FakeTransport(self.plan, cost="46")
        with self.assertRaises(BudgetError):
            self.invoke(transport, "collect", "--limit", "1")
        self.assertEqual(len(transport.posts), 1)
        with runner.CollectionLedger(self.runtime / "spending.sqlite3", self.plan) as ledger:
            snapshot = ledger.snapshot()
            self.assertTrue(snapshot["halted"])
            self.assertGreaterEqual(Decimal(snapshot["exposure_usd"]), Decimal("46"))

    def test_unknown_combined_usage_is_retained_and_classified(self):
        transport = FakeTransport(self.plan)
        original = transport.post
        def post(raw):
            response = original(raw)
            response["usage"].pop("completion_tokens")
            return response
        transport.post = post
        self.invoke(transport, "collect", "--limit", "1")
        self.assertEqual(len(transport.posts), 1)
        checkpoint = runner.read_json(self.output_root / "mvp/smoke-checkpoint.json")
        gemini = next(row for row in checkpoint["configurations"] if row["model"] == "google/gemini-4-carbon")
        self.assertEqual(gemini["status"], "separate_unknown_accounting")
        with runner.CollectionLedger(self.runtime / "spending.sqlite3", self.plan) as ledger:
            self.assertFalse(ledger.snapshot()["halted"])

    def test_changed_credential_cannot_continue_a_partly_collected_run(self):
        transport = FakeTransport(self.plan)
        self.invoke(transport, "collect", "--limit", "1")
        transport.fingerprint = "e" * 64
        with self.assertRaises(ValueError):
            self.invoke(transport, "collect", "--limit", "1")
        self.assertEqual(len(transport.posts), 1)

    def test_unlimited_key_never_posts_or_binds_an_empty_run_ledger(self):
        transport = FakeTransport(self.plan, metadata={"data": {"limit": None, "limit_remaining": None}})
        with self.assertRaises(BudgetError):
            self.invoke(transport, "collect", "--limit", "1")
        self.assertEqual(transport.posts, [])
        self.assertFalse((self.runtime / "spending.sqlite3").exists(),
                         "A rejected credential should not lock an unstarted run to a plan")

    def test_generation_metadata_retries_do_not_repeat_a_post(self):
        transport = runner.OpenRouterTransport("sk-or-testnotasecret")
        with patch.object(transport, "_request", side_effect=[runner.TransportError(404), runner.TransportError(503), {"data": {"id": "gen-test"}}]) as request, \
             patch.object(runner.time, "sleep") as wait:
            result = transport.generation("gen-test")
        self.assertEqual(result["data"]["id"], "gen-test")
        self.assertEqual(request.call_count, 3)
        self.assertTrue(all(call.args == ("/generation?id=gen-test",) for call in request.call_args_list))
        self.assertEqual([call.args[0] for call in wait.call_args_list], [2, 4])

    def test_lagging_billing_metadata_gets_about_two_minutes_then_halts(self):
        # Incident 1 (25 and 30 Nov 2026): the POST succeeded and the bill lagged past 4 s.
        transport = runner.OpenRouterTransport("sk-or-testnotasecret")
        ok = {"data": {"id": "gen-test"}}
        with patch.object(transport, "_request", side_effect=[runner.TransportError(404)] * 7 + [ok]) as request,              patch.object(runner.time, "sleep") as wait:
            self.assertEqual(transport.generation("gen-test"), ok)
        self.assertEqual(request.call_count, 8)
        self.assertEqual(sum(call.args[0] for call in wait.call_args_list), 119)
        with patch.object(transport, "_request", side_effect=runner.TransportError(404)) as request,              patch.object(runner.time, "sleep"):
            with self.assertRaises(runner.TransportError):
                transport.generation("gen-test")
        self.assertEqual(request.call_count, 8)

    def test_nonretryable_metadata_error_stops_without_post(self):
        transport = runner.OpenRouterTransport("sk-or-testnotasecret")
        with patch.object(transport, "_request", side_effect=runner.TransportError(401)) as request, \
             patch.object(runner.time, "sleep") as wait:
            with self.assertRaises(runner.TransportError):
                transport.generation("gen-test")
        self.assertEqual(request.call_count, 1)
        wait.assert_not_called()


if __name__ == "__main__":
    unittest.main()


class MissingGenerationRecordTests(unittest.TestCase):
    """Incident 1, third form (30 Nov 2026): the POST succeeded, its usage carried
    the billed cost, and /generation answered 404 'not found' indefinitely."""

    setUpClass = classmethod(lambda cls: setattr(cls, "plan", runner.build_plan(ROOT)))
    setUp = None  # replaced below

    def _transport(self, missing_at, drop_cost=False):
        transport = FakeTransport(self.plan)
        post, generation = transport.post, transport.generation

        def post_with_byok(raw):
            value = post(raw)
            for usage_block in (value["usage"], transport.current["usage"]):
                usage_block["is_byok"] = False          # real OpenRouter usage carries both
                usage_block.setdefault("prompt_tokens", 100)
            if drop_cost and len(transport.posts) == missing_at:
                value["usage"].pop("cost"); transport.current["usage"].pop("cost")
            return value

        def generation_missing(remote):
            if len(transport.posts) == missing_at:
                transport.gets.append(remote)
                raise runner.TransportError(404)
            return generation(remote)
        transport.post, transport.generation = post_with_byok, generation_missing
        return transport

    def test_missing_generation_record_uses_marked_inline_bill_and_continues(self):
        transport = self._transport(missing_at=2)
        self.invoke(transport, "collect", "--limit", "12")
        self.assertEqual(len(transport.posts), 12)
        with runner.CollectionLedger(self.runtime / "spending.sqlite3", self.plan) as ledger:
            snapshot = ledger.snapshot()
        self.assertFalse(snapshot["halted"])
        self.assertEqual(snapshot["unresolved_batches"], [])
        second = self.plan["jobs"][1]["spec"]["request_id"]
        billing = runner.read_json(self.runtime / "results" / (second + ".billing.json"))
        self.assertIn("inline_usage", billing["data"]["billing_source"])
        record = runner.read_json(self.runtime / "results" / (second + ".json"))
        self.assertEqual(Decimal(record["charged_usd"]), Decimal(transport.cost))

    def test_missing_generation_record_without_inline_cost_still_halts(self):
        transport = self._transport(missing_at=1, drop_cost=True)
        with self.assertRaises(ValueError):
            self.invoke(transport, "collect", "--limit", "1")
        with runner.CollectionLedger(self.runtime / "spending.sqlite3", self.plan) as ledger:
            self.assertTrue(ledger.snapshot()["halted"])


def _adopt_harness():
    harness = next(c for c in list(globals().values())
                   if isinstance(c, type) and issubclass(c, unittest.TestCase) and hasattr(c, "invoke") and c is not MissingGenerationRecordTests)
    MissingGenerationRecordTests.setUp = harness.setUp
    MissingGenerationRecordTests.invoke = harness.invoke


_adopt_harness()
