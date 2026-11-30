"""Independent offline collector probes; no credentials or inference requests.

Purpose: test the real dispatch/accounting boundary with durable SQLite and a
mocked network. A transport fixture is not evidence of provider compatibility.
Invariant: one POST follows a committed reservation; ambiguous charges survive
restart, and a larger credible bill cannot disappear behind a parse failure.
"""
import copy
from decimal import Decimal
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from contextlib import redirect_stdout
from urllib.error import URLError

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from fda_bench import mvp_runner as runner
from fda_bench.budget import BudgetError, digest
from fda_bench.synthetic_mvp import generate_mvp_cases, response_schema

FAKE_KEY = "sk-or-testnotasecret"
Ledger = runner.CollectionLedger
sys.path.insert(0, str(ROOT / "scripts"))
_cli_spec = importlib.util.spec_from_file_location("independent_mvp_cli", ROOT / "scripts/run_synthetic_mvp.py")
cli = importlib.util.module_from_spec(_cli_spec)
_cli_spec.loader.exec_module(cli)


class HTTPResponse:
    def __init__(self, raw=b'{}', *, url=runner.API + "/chat/completions", status=200, headers=None):
        self.raw, self.url, self.status = raw, url, status
        self.headers = {} if headers is None else headers
    def __enter__(self):
        return self
    def __exit__(self, *_):
        return False
    def geturl(self):
        return self.url
    def read(self, limit):
        return self.raw[:limit]


class Opener:
    def __init__(self, response=None, error=None):
        self.response, self.error, self.calls = response, error, []
    def open(self, request, *, timeout):
        self.calls.append((request, timeout))
        if self.error:
            raise self.error
        return self.response


class CollectorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="tv4-collector-mock-")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.manifest = {"test": "synthetic-offline-collector"}
        self.ledger = Ledger(self.root / "ledger.sqlite", self.manifest)
        self.addCleanup(self.ledger.close)
        self.packet = generate_mvp_cases()[0]["packet"]
        self.model = {"id": "test/synthetic", "provider_tag": "test-provider",
                      "provider_name": "Test Provider", "accepted_returned_models": ["test/synthetic"],
                      "quote": {"input_per_token": "0.000001", "output_per_token": "0.000001",
                                "request_fee": "0", "source_sha256": "a" * 64}}
        body = runner.make_body(self.packet, self.model, data_class="synthetic")
        spec = {"request_id": "test-one", "model": self.model["id"], "provider": self.model["provider_tag"],
                "mode": "sync", "endpoint": "/v1/chat/completions", "body_sha256": runner.sha(body.encode()),
                "quote": self.model["quote"], "input_token_cap": len(body.encode()) + 2048,
                "generated_token_cap": runner.GENERATION_ALLOWANCE, "reasoning_in_output": True}
        self.job = {"phase": "evaluation", "packet_id": self.packet["packet_id"], "body": body, "spec": spec}
        self.response = {"id": "gen-test", "model": self.model["id"], "provider": "Test Provider",
                         "usage": {"cost": Decimal("0.001"), "completion_tokens": 100,
                                   "completion_tokens_details": {"reasoning_tokens": 20}},
                         "choices": [{"finish_reason": "stop", "message": {"content": '{"synthetic":true}'}}]}
        self.bill = {"data": {"id": "gen-test", "model": self.model["id"], "provider_name": "Test Provider",
                              "is_byok": False, "total_cost": Decimal("0.001"), "native_tokens_prompt": 100,
                              "native_tokens_completion": 100, "native_tokens_reasoning": 20}}

    def transport(self, *, post_error=None, get_error=None, inspect=None):
        outer = self
        class Transport:
            def __init__(self):
                self.posts, self.gets = [], []
            def post(self, body):
                self.posts.append(body)
                if inspect:
                    inspect(body)
                if post_error:
                    raise post_error
                return copy.deepcopy(outer.response)
            def generation(self, remote):
                self.gets.append(remote)
                if get_error:
                    raise get_error
                return copy.deepcopy(outer.bill)
        return Transport()

    def execute(self, transport):
        return runner.execute_job(self.ledger, self.job, self.model, transport, self.root / "output", data_class="synthetic")

    def row(self):
        return self.ledger.connection.execute("SELECT * FROM batches WHERE batch_id='test-one'").fetchone()

    def test_actual_wire_hash_and_committed_reservation_precede_only_post(self):
        def inspect(body):
            # Separate connection proves the transition was committed, not just
            # visible inside the dispatching connection's open transaction.
            with Ledger(self.root / "ledger.sqlite", self.manifest) as reopened:
                row = reopened.connection.execute("SELECT state FROM batches WHERE batch_id='test-one'").fetchone()
                self.assertEqual(row["state"], "submission_started")
            self.assertEqual(hashlib.sha256(body).hexdigest(), self.job["spec"]["body_sha256"])
            wire = json.loads(body)
            self.assertEqual(json.loads(wire["messages"][1]["content"]), self.packet)
            self.assertIn(response_schema()["description"], wire["messages"][0]["content"])
            self.assertEqual(wire["provider"]["only"], ["test-provider"])
            self.assertIs(wire["provider"]["allow_fallbacks"], False)
            self.assertIs(wire["provider"]["require_parameters"], True)
        transport = self.transport(inspect=inspect)
        result = self.execute(transport)
        self.assertEqual(len(transport.posts), 1)
        self.assertEqual(transport.gets, ["gen-test"])
        self.assertEqual(self.row()["state"], "settled")
        self.assertEqual(Decimal(result["charged_usd"]), Decimal("0.001"))
        self.assertIsNone(result["semantic_score"])
        with self.assertRaises((ValueError, BudgetError)):
            self.execute(transport)
        self.assertEqual(len(transport.posts), 1)

    def test_classification_and_changed_body_stop_before_dispatch(self):
        transport = self.transport()
        for bad in (None, False, "private", "Synthetic"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                runner.execute_job(self.ledger, self.job, self.model, transport, self.root, data_class=bad)
        with self.assertRaises(TypeError):
            runner.execute_job(self.ledger, self.job, self.model, transport, self.root)
        self.job["body"] += " "
        with self.assertRaises(ValueError):
            self.execute(transport)
        self.assertEqual(transport.posts, [])
        self.assertIsNone(self.row())

    def test_timeout_after_post_holds_across_restart_and_never_reposts(self):
        transport = self.transport(post_error=TimeoutError("simulated remote acceptance then disconnect"))
        with self.assertRaises(TimeoutError):
            self.execute(transport)
        before = self.ledger.snapshot()
        self.assertEqual(self.row()["state"], "uncertain")
        with Ledger(self.root / "ledger.sqlite", self.manifest) as reopened:
            self.assertEqual(reopened.snapshot(), before)
            with self.assertRaises((ValueError, BudgetError)):
                runner.execute_job(reopened, self.job, self.model, transport, self.root, data_class="synthetic")
        self.assertEqual(len(transport.posts), 1)

    def test_lookup_failure_preserves_identified_response_and_hold(self):
        transport = self.transport(get_error=TimeoutError("metadata unavailable"))
        with self.assertRaises(TimeoutError):
            self.execute(transport)
        saved = runner.read_json(self.root / "output/test-one.transport.json")
        self.assertEqual(saved["id"], "gen-test")
        self.assertEqual(self.row()["state"], "uncertain")
        self.assertEqual(len(transport.posts), 1)

    def test_lookup_failure_cannot_hide_known_completion_charge(self):
        self.response["usage"]["cost"] = Decimal("46")
        with self.assertRaises((TimeoutError, BudgetError)):
            self.execute(self.transport(get_error=TimeoutError("metadata unavailable")))
        self.assertTrue(self.ledger.snapshot()["halted"])
        self.assertGreaterEqual(Decimal(self.ledger.snapshot()["exposure_usd"]), Decimal("46"))

    def test_invalid_first_cost_does_not_hide_valid_second_bill(self):
        self.response["usage"]["cost"] = True
        self.bill["data"]["total_cost"] = Decimal("46")
        # Both receipts are already available during explicit reconciliation.
        # Do not pretend an early POST validation failure has fetched this bill.
        spec = self.job["spec"]
        self.ledger.reserve(spec["request_id"], [spec])
        self.ledger.begin_submission(spec["request_id"], [spec])
        with self.assertRaises((ValueError, BudgetError)):
            runner.reconcile_job(self.ledger, self.job, self.model, self.response, self.bill, self.root / "reconciled.json")
        self.assertTrue(self.ledger.snapshot()["halted"])
        self.assertGreaterEqual(Decimal(self.ledger.snapshot()["exposure_usd"]), Decimal("46"))

    def test_invalid_money_and_input_token_types_never_settle(self):
        changes = [("total_cost", True), ("total_cost", -1), ("total_cost", Decimal("NaN")),
                   ("native_tokens_prompt", True)]
        for index, (field, bad) in enumerate(changes):
            with self.subTest(field=field, value=bad), Ledger(self.root / f"invalid-{index}.sqlite", self.manifest) as ledger:
                self.bill["data"][field] = bad
                with self.assertRaises((ValueError, BudgetError)):
                    runner.execute_job(ledger, self.job, self.model, self.transport(), self.root / str(index), data_class="synthetic")
                row = ledger.connection.execute("SELECT state FROM batches WHERE batch_id='test-one'").fetchone()
                self.assertNotEqual(row["state"], "settled")
                self.bill["data"][field] = Decimal("0.001") if field == "total_cost" else 100

    def test_optional_native_output_counts_become_unknown_without_hiding_bill(self):
        # The 22-Nov policy preserves a reconciled observation and marks this
        # configuration unknown, rather than using native fields as an invented
        # additive cap. Money and required input-count validation remain strict.
        for index, (field, bad) in enumerate((("native_tokens_completion", Decimal("1.5")), ("native_tokens_reasoning", -1))):
            with self.subTest(field=field), Ledger(self.root / f"native-unknown-{index}.sqlite", self.manifest) as ledger:
                previous = self.bill["data"][field]
                self.bill["data"][field] = bad
                result = runner.execute_job(ledger, self.job, self.model, self.transport(), self.root / f"native-{index}", data_class="synthetic")
                self.assertEqual(result["resource_usage"]["accounting_status"], "unknown")
                self.assertEqual(ledger.snapshot()["settled_usd"], "0.001000000")
                self.assertFalse(ledger.snapshot()["halted"])
                self.bill["data"][field] = previous

    def test_generation_identity_mismatch_cannot_settle(self):
        self.bill["data"]["id"] = "another-generation"
        with self.assertRaises(ValueError):
            self.execute(self.transport())
        self.assertNotEqual(self.row()["state"], "settled")

    def test_missing_cost_is_not_zero(self):
        del self.bill["data"]["total_cost"]
        with self.assertRaises((KeyError, ValueError, BudgetError)):
            self.execute(self.transport())
        self.assertNotEqual(self.row()["state"], "settled")

    def test_conflicting_larger_bill_retains_exposure_and_halts(self):
        self.bill["data"]["total_cost"] = Decimal("46")
        with self.assertRaises((ValueError, BudgetError)):
            self.execute(self.transport())
        snapshot = self.ledger.snapshot()
        self.assertTrue(snapshot["halted"])
        self.assertGreaterEqual(Decimal(snapshot["exposure_usd"]), Decimal("46"))
        self.assertNotEqual(self.row()["state"], "settled")
        with Ledger(self.root / "ledger.sqlite", self.manifest) as reopened:
            self.assertTrue(reopened.snapshot()["halted"])

    def test_agreeing_overrun_is_recorded_and_halts(self):
        self.bill["data"]["total_cost"] = self.response["usage"]["cost"] = Decimal("46")
        with self.assertRaises(BudgetError):
            self.execute(self.transport())
        self.assertTrue(self.ledger.snapshot()["halted"])
        self.assertGreaterEqual(Decimal(self.ledger.snapshot()["exposure_usd"]), Decimal("46"))

    def test_invalid_usage_cannot_hide_a_known_larger_bill(self):
        self.bill["data"]["total_cost"] = self.response["usage"]["cost"] = Decimal("46")
        self.bill["data"]["native_tokens_prompt"] = self.job["spec"]["input_token_cap"] + 1
        with self.assertRaises((ValueError, BudgetError)):
            self.execute(self.transport())
        self.assertTrue(self.ledger.snapshot()["halted"])
        self.assertGreaterEqual(Decimal(self.ledger.snapshot()["exposure_usd"]), Decimal("46"))

    def test_reconciliation_after_acknowledgement_crash_is_idempotent(self):
        spec = self.job["spec"]
        self.ledger.reserve(spec["request_id"], [spec])
        self.ledger.begin_submission(spec["request_id"], [spec])
        self.ledger.acknowledge(spec["request_id"], "gen-test", model=spec["model"], provider=spec["provider"])
        path = self.root / "recovered.json"
        first = runner.reconcile_job(self.ledger, self.job, self.model, self.response, self.bill, path)
        second = runner.reconcile_job(self.ledger, self.job, self.model, self.response, self.bill, path)
        self.assertEqual(first, second)
        self.assertEqual(self.row()["state"], "settled")

    def test_crash_after_result_receipt_recovers_without_new_post(self):
        transport = self.transport()
        with patch.object(self.ledger, "settle", side_effect=RuntimeError("simulated process loss after receipt")):
            with self.assertRaises(RuntimeError):
                self.execute(transport)
        row = self.ledger.connection.execute("SELECT receipt_json FROM requests WHERE request_id='test-one'").fetchone()
        self.assertIsNotNone(row["receipt_json"])
        runner.reconcile_job(self.ledger, self.job, self.model, self.response, self.bill, self.root / "recovered.json")
        self.assertEqual(self.row()["state"], "settled")
        self.assertEqual(len(transport.posts), 1)

    def test_settled_bill_cannot_be_replaced_by_lower_receipt(self):
        self.execute(self.transport())
        self.bill["data"]["total_cost"] = self.response["usage"]["cost"] = Decimal("0")
        with self.assertRaises((ValueError, BudgetError)):
            runner.reconcile_job(self.ledger, self.job, self.model, self.response, self.bill, self.root / "changed.json")
        snapshot = self.ledger.snapshot()
        self.assertTrue(snapshot["halted"])
        self.assertGreaterEqual(Decimal(snapshot["exposure_usd"]), Decimal("0.001"))
        self.assertNotEqual(self.row()["state"], "settled")

    def test_report_rejects_result_changed_after_ledger_settlement(self):
        runtime = self.root / "runtime"
        runner.execute_job(self.ledger, self.job, self.model, self.transport(), runtime / "results", data_class="synthetic")
        path = runtime / "results/test-one.json"
        changed = runner.read_json(path)
        changed["response_text"] = '{"tampered":true}'
        changed["charged_usd"] = "0"
        runner.save_json(path, changed)
        fixture = self.root / "report-fixture"
        data = fixture / "mvp/data"
        data.mkdir(parents=True)
        case = generate_mvp_cases()[0]
        (data / "public-packets.jsonl").write_text(json.dumps(case["packet"]) + "\n", encoding="utf-8")
        (data / "private-gold.jsonl").write_text(json.dumps(case["gold"]) + "\n", encoding="utf-8")
        plan = {"models": [self.model], "jobs": [self.job], "run_id": "offline-test"}
        plan_path = fixture / "plan.json"
        runner.save_json(plan_path, plan)
        with patch.object(cli, "ROOT", fixture), patch.object(cli, "PLAN", plan_path):
            with self.assertRaises((ValueError, BudgetError)):
                cli.observations(plan, self.ledger, runtime)
        self.assertFalse((fixture / "mvp/observations.json").exists())


class PlanTests(unittest.TestCase):
    def test_altered_or_duplicate_roster_cannot_keep_fixed_180_call_claim(self):
        original = runner.read_json
        for mode in ("missing", "duplicate"):
            def read(path):
                result = original(path)
                if Path(path).name == "pilot-v0.2.json":
                    result["models"] = result["models"][:-1] if mode == "missing" else [result["models"][0]] * 6
                return result
            with self.subTest(mode=mode), patch.object(runner, "read_json", side_effect=read):
                with self.assertRaises(ValueError):
                    runner.build_plan(ROOT)

    def test_applicable_tier_cannot_hide_reasoning_or_request_fees(self):
        endpoint = {"supports_implicit_caching": False, "pricing": {
            "prompt": "0.000001", "completion": "0.000002", "request": "0.01",
            "overrides": [{"min_prompt_tokens": 0, "internal_reasoning": "0.00001", "request": "0.50"}]}}
        quote = runner._quote(endpoint, "a" * 64)
        self.assertGreaterEqual(Decimal(quote["output_per_token"]), Decimal("0.00001"))
        self.assertGreaterEqual(Decimal(quote["request_fee"]), Decimal("0.50"))

    def test_plan_has_192_unique_jobs_and_binds_private_artifacts(self):
        plan = runner.build_plan(ROOT)
        self.assertEqual(len(plan["models"]), 6)
        self.assertEqual(len(plan["jobs"]), 192)
        self.assertEqual(len({j["spec"]["request_id"] for j in plan["jobs"]}), 192)
        self.assertEqual(sum(j["phase"] == "evaluation" for j in plan["jobs"]), 180)
        self.assertIn("mvp/data/private-gold.jsonl", plan["bindings"])
        self.assertIn("mvp/data/manifest.json", plan["bindings"])
        changed = copy.deepcopy(plan)
        changed["jobs"][0]["body"] += " "
        with self.assertRaises(ValueError):
            runner.verify_plan(ROOT, changed, check_age=False)

    def test_actual_recost_over_operational_cap_blocks_dispatch_plan(self):
        # A real recomputation with inflated unit prices must reject, even if the
        # caller supplies its matching plan and source identity fields.
        quote = {"input_per_token": "0.01", "output_per_token": "0.01", "request_fee": "0", "source_sha256": "a" * 64}
        with patch.object(runner, "_quote", return_value=quote):
            plan = runner.build_plan(ROOT)
            self.assertFalse(plan["within_budget"])
            with self.assertRaises(BudgetError):
                runner.verify_plan(ROOT, plan, check_age=False)


class HTTPBoundaryTests(unittest.TestCase):
    def test_exact_origin_auth_and_one_call(self):
        opener = Opener(HTTPResponse(b'{"ok":true}'))
        transport = runner.OpenRouterTransport(FAKE_KEY, opener=opener)
        self.assertEqual(transport.post(b'{}'), {"ok": True})
        request, timeout = opener.calls[0]
        self.assertEqual(request.full_url, runner.API + "/chat/completions")
        self.assertEqual(request.data, b'{}')
        self.assertEqual(request.get_header("Authorization"), "Bearer " + FAKE_KEY)
        self.assertEqual(len(opener.calls), 1)
        self.assertNotIn(FAKE_KEY, repr(transport))
        self.assertGreater(timeout, 0)

    def test_redirects_encoding_and_actual_or_declared_size_rejected(self):
        responses = [HTTPResponse(url="https://other.invalid/"), HTTPResponse(status=302),
                     HTTPResponse(headers={"Content-Encoding": "gzip"}),
                     HTTPResponse(headers={"Content-Length": str(runner.MAX_RESPONSE_BYTES + 1)}),
                     HTTPResponse(b' ' * (runner.MAX_RESPONSE_BYTES + 1))]
        for response in responses:
            opener = Opener(response)
            with self.subTest(headers=response.headers), self.assertRaises(ValueError):
                runner.OpenRouterTransport(FAKE_KEY, opener=opener).post(b'{}')
            self.assertEqual(len(opener.calls), 1)
        with self.assertRaises(ValueError):
            runner.NoRedirect().redirect_request(None, None, 302, None, {}, "https://other.invalid")

    def test_strict_json_and_missing_generation_id(self):
        for raw in (b'{"cost":1,"cost":2}', b'{"cost":NaN}', b'{"cost":Infinity}', b'[]', b'{'):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                runner.OpenRouterTransport(FAKE_KEY, opener=Opener(HTTPResponse(raw))).post(b'{}')
        opener = Opener(HTTPResponse())
        with self.assertRaises(ValueError):
            runner.OpenRouterTransport(FAKE_KEY, opener=opener).generation("../?key=oops")
        self.assertEqual(opener.calls, [])

    def test_decimal_billing_parse_is_exact(self):
        value = runner.strict_json(b'{"cost":0.123456789123456789}')
        self.assertEqual(value["cost"], Decimal("0.123456789123456789"))

    def test_transport_error_does_not_echo_credential_or_retry(self):
        opener = Opener(error=URLError("upstream included " + FAKE_KEY))
        with self.assertRaises(RuntimeError) as failure:
            runner.OpenRouterTransport(FAKE_KEY, opener=opener).post(b'{}')
        self.assertNotIn(FAKE_KEY, str(failure.exception))
        self.assertEqual(len(opener.calls), 1)

    def test_escaped_credential_in_response_is_rejected(self):
        raw = ('{"message":"' + FAKE_KEY.replace("sk-or", "s\\u006b-or") + '"}').encode()
        self.assertNotIn(FAKE_KEY.encode(), raw)
        with self.assertRaises(ValueError):
            runner.OpenRouterTransport(FAKE_KEY, opener=Opener(HTTPResponse(raw))).post(b'{}')


class CLIGateTests(unittest.TestCase):
    def setUp(self):
        self.plan = runner.build_plan(ROOT)
        self.assertEqual(self.plan["live_blockers"], [])

    def invoke(self, arguments, plan):
        original = cli.read_json
        def read(path):
            return copy.deepcopy(plan) if Path(path) == cli.PLAN else original(path)
        with patch.object(sys, "argv", ["run_synthetic_mvp.py", *arguments]), patch.object(cli, "read_json", side_effect=read):
            cli.main()

    def test_frozen_live_blocker_stops_before_key_transport_or_ledger(self):
        blocked_plan = copy.deepcopy(self.plan)
        blocked_plan["live_blockers"] = ["Explicit future collection stop"]
        with tempfile.TemporaryDirectory(prefix="tv4-cli-gate-") as directory:
            with patch.object(cli, "verify_plan"), patch.object(cli, "runtime_directory", return_value=Path(directory)), \
                 patch.object(cli, "load_key") as key, patch.object(cli, "OpenRouterTransport") as transport, \
                 patch.object(cli, "CollectionLedger") as ledger:
                with self.assertRaises(ValueError):
                    self.invoke(["collect"], blocked_plan)
                key.assert_not_called()
                transport.assert_not_called()
                ledger.assert_not_called()

    def test_changed_dependency_hash_stops_before_runtime_or_network(self):
        changed = copy.deepcopy(self.plan)
        changed["bindings"]["src/fda_bench/mvp_runner.py"] = "0" * 64
        with patch.object(cli, "runtime_directory") as runtime, patch.object(cli, "load_key") as key:
            with self.assertRaises(ValueError):
                self.invoke(["collect"], changed)
            runtime.assert_not_called()
            key.assert_not_called()

    def test_invalid_limit_stops_before_credential_or_ledger_creation(self):
        # Simulate a future unblocked plan only to exercise the limit boundary;
        # never instantiate a real transport or modify the actual frozen plan.
        plan = copy.deepcopy(self.plan)
        plan["live_blockers"] = []
        for limit in ("0", "193", "-1"):
            with self.subTest(limit=limit), patch.object(cli, "verify_plan"), \
                 patch.object(cli, "runtime_directory") as runtime, patch.object(cli, "load_key") as key, \
                 patch.object(cli, "CollectionLedger") as ledger, patch.object(cli, "OpenRouterTransport") as transport:
                with self.assertRaises(ValueError):
                    self.invoke(["collect", "--limit", limit], plan)
                key.assert_not_called()
                transport.assert_not_called()
                ledger.assert_not_called()

    def test_offline_check_never_reads_credential_or_opens_network(self):
        with patch.object(cli, "load_key") as key, patch.object(cli, "OpenRouterTransport") as transport, \
             patch.object(cli, "runtime_directory") as runtime, redirect_stdout(io.StringIO()) as output:
            self.invoke(["check"], self.plan)
            self.assertTrue(json.loads(output.getvalue())["verified"])
            key.assert_not_called()
            transport.assert_not_called()
            runtime.assert_not_called()

    def test_resume_revalidates_settled_smoke_before_any_evaluation(self):
        # Reproduce a process death after paid smoke settlement but before its
        # compatibility check. A settled bill alone cannot certify the smoke.
        for content in ("not JSON", '{"ok":1}'):
            with self.subTest(content=content), tempfile.TemporaryDirectory(prefix="tv4-cli-resume-") as directory:
                runtime = Path(directory)
                plan = copy.deepcopy(self.plan)
                plan["live_blockers"] = []
                smoke = next(j for j in plan["jobs"] if j["phase"] == "smoke_echo")
                evaluation = next(j for j in plan["jobs"] if j["phase"] == "evaluation" and j["spec"]["model"] == smoke["spec"]["model"])
                model = next(m for m in plan["models"] if m["id"] == smoke["spec"]["model"])
                plan["jobs"], plan["models"] = [smoke, evaluation], [model]
                response = {"id": "gen-resume", "model": model["id"], "provider": model["provider_name"],
                            "usage": {"cost": Decimal("0.001")},
                            "choices": [{"finish_reason": "stop", "message": {"content": content}}]}
                billing = {"data": {"id": "gen-resume", "model": model["id"], "provider_name": model["provider_name"],
                           "is_byok": False, "total_cost": Decimal("0.001"), "native_tokens_prompt": 10,
                           "native_tokens_completion": 10, "native_tokens_reasoning": 0}}
                class SyntheticTransport:
                    def post(self, _):
                        return response
                    def generation(self, _):
                        return billing
                with Ledger(runtime / "spending.sqlite3", plan) as ledger:
                    runner.execute_job(ledger, smoke, model, SyntheticTransport(), runtime / "results", data_class="synthetic")
                with patch.object(cli, "verify_plan"), patch.object(cli, "runtime_directory", return_value=runtime), \
                     patch.object(cli, "load_key", return_value=FAKE_KEY), patch.object(cli, "OpenRouterTransport"), \
                     patch.object(cli, "key_preflight"), \
                     patch.object(cli, "execute_job", side_effect=AssertionError("evaluation dispatch attempted")) as dispatch:
                    outcome = None
                    try:
                        self.invoke(["collect", "--limit", "1"], plan)
                    except Exception as error:
                        outcome = error
                    self.assertEqual(dispatch.call_count, 0, "Evaluation dispatch attempted after an unvalidated settled smoke")
                    self.assertIsInstance(outcome, ValueError)


if __name__ == "__main__":
    unittest.main()
