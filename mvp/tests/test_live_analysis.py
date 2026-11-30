"""Local synthetic fixtures for analysis; these are never claimed model results."""
import copy
from decimal import Decimal
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from fda_bench.live_analysis import (analyze_live_run, render_live_report, MODEL_NAMES,
                                   OVERLAP, OTHER, WEIGHTS)
from fda_bench.synthetic_mvp import generate_mvp_cases, score_mvp_response


def good_response(case):
    gold = case["gold"]
    return json.dumps({"packet_id": case["packet"]["packet_id"],
        "disposition": gold["candidate_disposition"], "summary": "Synthetic test fixture only.",
        "witnesses": gold["accepted_witness_sets"][0],
        "findings": [gold["candidate_finding"]] if gold["candidate_finding"] else []})


def fixture():
    cases = generate_mvp_cases()
    plan = {"run_id": "test-fixture-not-a-model-run", "models": [{"id": model} for model in MODEL_NAMES],
            "route_weights": {key: str(value) for key, value in WEIGHTS.items()}, "jobs": []}
    detail = {"run_id": plan["run_id"], "plan_sha256": "a" * 64,
              "ledger": {"scope": "test fixture only"}, "results": [], "smoke_results": []}
    for index, model in enumerate(MODEL_NAMES):
        for phase, selected in (("smoke_echo", cases[:1]), ("smoke_schema", cases[:1]), ("evaluation", cases)):
            for case in selected:
                packet_id = case["packet"]["packet_id"]
                request_id = f"fixture-{index}-{phase}-{packet_id}"
                job = {"phase": phase, "packet_id": packet_id, "spec": {"request_id": request_id,
                         "model": model, "provider": f"fixture-provider-{index}"}}
                plan["jobs"].append(job)
                response = '{"ok":true}' if phase == "smoke_echo" else good_response(case)
                result = {"request_id": request_id, "model": model, "packet_id": packet_id,
                    "phase": phase, "provider_tag": job["spec"]["provider"], "finish_reason": "stop",
                    "response_text": response, "charged_usd": "0.01", "semantic_score": None,
                    "expert_correctness": None, "resource_usage": {"combined_tokens": 4096,
                        "reasoning_tokens": 4000, "visible_tokens": 96, "accounting_status": "known",
                        "requested_cap": 4096, "tolerance_tokens": 10,
                        "nominal_exceeded": False, "tolerance_exceeded": False}}
                if phase == "evaluation":
                    score = score_mvp_response(case["packet"], case["gold"], response)
                    detail["results"].append({"request_id": request_id, "completed": True,
                                               "result": result, "diagnostics": score})
                else:
                    detail["smoke_results"].append(result)
    return plan, detail, cases


class LiveAnalysisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = fixture()

    def setUp(self):
        self.plan, self.detail, self.cases = copy.deepcopy(self.base)
        self.case_map = {case["packet"]["packet_id"]: case for case in self.cases}

    def analyze(self):
        return analyze_live_run(self.plan, self.detail, self.cases, plan_sha256="a" * 64)

    def replace_response(self, row, text, *, finish="stop"):
        row["result"]["response_text"] = text
        row["result"]["finish_reason"] = finish
        row["completed"] = finish == "stop" and bool(text)
        case = self.case_map[row["result"]["packet_id"]]
        row["diagnostics"] = score_mvp_response(case["packet"], case["gold"], text or "")

    def test_combined_count_includes_reasoning_once(self):
        result = self.analyze()
        self.assertEqual(result["observed_evaluation_attempts"], 180)
        self.assertEqual(result["observed_smoke_attempts"], 12)
        self.assertTrue(all(row["bounded_eligible"] for row in result["models"]))
        self.assertTrue(all(row["maximum_reported_combined_tokens"] == 4096 for row in result["models"]))
        self.assertEqual(result["author_overlap"]["difference_overlap_minus_others"], "0")
        self.assertEqual(result["author_overlap"]["bounded_difference_overlap_minus_others"], "0")

    def test_empty_observations_are_pending_not_zero_performance_or_free(self):
        self.detail["results"] = []
        self.detail["smoke_results"] = []
        result = self.analyze()
        self.assertEqual(result["observed_evaluation_attempts"], 0)
        for model in result["models"]:
            self.assertIsNone(model["counts"]["mechanical_agreement"])
            self.assertIsNone(model["evaluation_cost"]["cost_usd"])
            self.assertEqual(model["pending_evaluations"], 30)
            self.assertEqual(model["configuration_status"], "pending")
        self.assertIsNone(result["author_overlap"]["difference_overlap_minus_others"])

    def test_one_unattempted_case_keeps_full_contrast_pending(self):
        absent = self.detail["results"].pop()
        result = self.analyze()
        model = next(row for row in result["models"] if row["model_id"] == absent["result"]["model"])
        self.assertEqual(model["attempted_evaluations"], 29)
        self.assertEqual(model["counts"]["mechanical_agreement"], 29)
        self.assertIsNone(model["route_weighted_mechanical_agreement"])
        self.assertIsNone(result["author_overlap"]["difference_overlap_minus_others"])

    def test_attempted_unresolved_failure_is_zero_with_unknown_cost(self):
        row = self.detail["results"][0]
        original = row["result"]
        self.detail["results"][0] = {"request_id": row["request_id"], "status": "unresolved",
            "model": original["model"], "packet_id": original["packet_id"], "phase": "evaluation"}
        result = self.analyze()
        model = result["models"][0]
        self.assertEqual(model["attempted_evaluations"], 30)
        self.assertEqual(model["counts"]["mechanical_agreement"], 29)
        self.assertEqual(model["incomplete_or_failed_evaluations"], 1)
        self.assertIsNone(model["evaluation_cost"]["cost_usd"])
        self.assertEqual(model["evaluation_cost"]["known_cost_usd"], "0.29")
        self.assertEqual(model["configuration_status"], "outside_unknown_accounting")
        self.assertEqual(result["author_overlap"]["status"], "complete_fixed_all_model_contrast")
        self.assertIsNone(result["author_overlap"]["bounded_difference_overlap_minus_others"])

    def test_truncated_and_malformed_outputs_are_not_selected_away(self):
        self.replace_response(self.detail["results"][0], self.detail["results"][0]["result"]["response_text"], finish="length")
        self.replace_response(self.detail["results"][1], "not JSON")
        result = self.analyze()
        model = result["models"][0]
        self.assertEqual(model["counts"]["mechanical_agreement"], 28)
        self.assertEqual(model["counts"]["schema_valid"], 28)
        self.assertEqual(model["attempted_evaluations"], 30)
        self.assertEqual(result["author_overlap"]["status"], "complete_fixed_all_model_contrast")

    def test_late_excess_moves_whole_configuration_not_one_row(self):
        row = next(row for row in self.detail["results"] if row["result"]["model"] == "google/gemini-4-carbon")
        row["result"]["resource_usage"].update(combined_tokens=4107, reasoning_tokens=4000, visible_tokens=107,
                                               nominal_exceeded=True, tolerance_exceeded=True)
        result = self.analyze()
        google = next(model for model in result["models"] if model["model_id"] == "google/gemini-4-carbon")
        self.assertEqual(google["configuration_status"], "outside_reported_cap")
        self.assertEqual(google["late_evaluation_cap_exceptions"], 1)
        self.assertEqual(google["counts"]["mechanical_agreement"], 30)
        self.assertEqual(google["attempted_evaluations"], 30)
        self.assertEqual(result["author_overlap"]["difference_overlap_minus_others"], "0")
        self.assertIsNone(result["author_overlap"]["bounded_difference_overlap_minus_others"])

    def test_tolerance_boundary_keeps_nominal_exception_visible(self):
        self.detail["smoke_results"][0]["resource_usage"].update(combined_tokens=4106, visible_tokens=106,
                    nominal_exceeded=True, tolerance_exceeded=False)
        result = self.analyze()
        model = result["models"][0]
        self.assertTrue(model["bounded_eligible"])
        self.assertEqual(model["nominal_cap_exceptions"], 1)
        self.assertEqual(model["tolerance_cap_exceptions"], 0)

    def test_unknown_accounting_cannot_erase_valid_reported_excess(self):
        record = self.detail["results"][0]["result"]["resource_usage"]
        record.update(combined_tokens=5000, reasoning_tokens=6000, visible_tokens=None,
                      nominal_exceeded=True, tolerance_exceeded=True, accounting_status="unknown")
        result = self.analyze()
        model = result["models"][0]
        self.assertEqual(model["maximum_reported_combined_tokens"], 5000)
        self.assertEqual(model["unknown_accounting_attempts"], 1)
        self.assertEqual(model["late_evaluation_cap_exceptions"], 1)
        self.assertEqual(model["configuration_status"], "outside_reported_cap")
        observed = next(row for row in result["observed_requests"] if row["request_id"] == self.detail["results"][0]["request_id"])
        self.assertIsNone(observed["resource_usage"]["visible_tokens"])

    def test_missing_smoke_does_not_change_fixed_groups(self):
        self.detail["smoke_results"].pop()
        result = self.analyze()
        self.assertEqual(result["author_overlap"]["difference_overlap_minus_others"], "0")
        self.assertIsNone(result["author_overlap"]["bounded_difference_overlap_minus_others"])
        self.assertEqual(result["author_overlap"]["overlap_models"], list(OVERLAP))
        self.assertEqual(result["author_overlap"]["other_models"], list(OTHER))

    def test_route_weighting_does_not_overweight_extra_ind_family(self):
        # The overlap pair succeeds only on the9IND variants. A flat packet mean
        # would be0.30; the preregistered route-weighted mean must be0.25.
        for row in self.detail["results"]:
            case = self.case_map[row["result"]["packet_id"]]
            success = row["result"]["model"] in OVERLAP and case["packet"]["route"] == "IND"
            if not success:
                self.replace_response(row, "not JSON")
        result = self.analyze()
        contrast = result["author_overlap"]
        self.assertEqual(contrast["overlap_mean"], "0.25")
        self.assertEqual(contrast["other_mean"], "0")
        self.assertEqual(contrast["difference_overlap_minus_others"], "0.25")
        self.assertEqual(len(contrast["family_contrasts"]), 10)
        self.assertEqual(result["independent_family_clusters"], 10)
        model = result["models"][0]
        self.assertEqual(len(model["family_metrics"]), 10)
        ind = next(row for row in model["route_metrics"] if row["route"] == "IND")
        self.assertEqual(ind["counts"]["mechanical_agreement"], 9)
        self.assertEqual(ind["family_count"], 3)
        self.assertEqual(ind["mean_family_joint_proportion"], "1")

    def test_exact_decimal_costs_and_separate_smoke_cost(self):
        result = self.analyze()
        for row in result["models"]:
            self.assertEqual(row["evaluation_cost"]["cost_usd"], "0.30")
            self.assertEqual(row["smoke_cost"]["cost_usd"], "0.02")
            self.assertIsNone(row["semantic_score"])

    def test_identity_duplicate_and_metric_tampering_fail(self):
        for corruption in ("identity", "duplicate", "metric", "plan"):
            with self.subTest(corruption=corruption):
                self.plan, self.detail, self.cases = copy.deepcopy(self.base)
                if corruption == "identity":
                    self.detail["results"][0]["result"]["model"] = OTHER[0]
                elif corruption == "duplicate":
                    self.detail["results"].append(copy.deepcopy(self.detail["results"][0]))
                elif corruption == "metric":
                    self.detail["results"][0]["diagnostics"]["mechanical_agreement"] = 0
                else:
                    self.detail["plan_sha256"] = "b" * 64
                with self.assertRaises(ValueError):
                    self.analyze()

    def test_invalid_count_or_fake_resource_flag_is_rejected(self):
        for mutation in ({"combined_tokens": True}, {"reasoning_tokens": 5000}, {"nominal_exceeded": True},
                         {"visible_tokens": 4096}, {"tolerance_tokens": 100}):
            with self.subTest(mutation=mutation):
                self.plan, self.detail, self.cases = copy.deepcopy(self.base)
                self.detail["results"][0]["result"]["resource_usage"].update(mutation)
                with self.assertRaises(ValueError):
                    self.analyze()

    def test_report_escapes_model_text_and_has_no_active_script_or_external_assets(self):
        hostile = '</pre><script>alert(1)</script><img src="https://invalid.example/x" onerror="pwn()">'
        self.replace_response(self.detail["results"][0], hostile)
        self.plan["run_id"] = self.detail["run_id"] = hostile
        report = render_live_report(self.analyze())
        self.assertIn("&lt;script&gt;", report)
        self.assertNotIn("<script", report)
        self.assertNotIn("<img", report)
        self.assertIn("default-src &#x27;none&#x27;", report)
        self.assertIn("whole configuration", report)
        self.assertIn("not capability or causal evidence", report)
        self.assertIn("4,096-token generation cap", report)
        class Nodes(HTMLParser):
            def __init__(self):
                super().__init__()
                self.bad = []
            def handle_starttag(self, tag, attrs):
                if tag in {"script", "img", "iframe", "form"}:
                    self.bad.append(tag)
                if any(key.startswith("on") for key, _ in attrs):
                    self.bad.append("event")
        parser = Nodes()
        parser.feed(report)
        self.assertEqual(parser.bad, [])

    def test_local_browser_layout_and_hostile_text_remain_inert(self):
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            self.skipTest("Playwright is unavailable; real browser QA not claimed")
        hostile = '</pre><script>window.tv4LivePwned=true</script><img src="https://invalid.example/probe" onerror="window.tv4LivePwned=true">'
        self.replace_response(self.detail["results"][0], hostile)
        report = render_live_report(self.analyze())
        with sync_playwright() as playwright:
            try:
                browser = playwright.chromium.launch()
            except Exception as error:
                self.skipTest("Chromium is unavailable: " + type(error).__name__)
            try:
                page = browser.new_page(viewport={"width": 1440, "height": 1000})
                requests = []
                page.on("request", lambda request: requests.append(request.url))
                page.route("http://**/*", lambda route: route.abort())
                page.route("https://**/*", lambda route: route.abort())
                page.set_content(report, wait_until="load")
                self.assertEqual(page.get_by_role("heading", name="Observed review results.").count(), 1)
                self.assertIsNone(page.evaluate("window.tv4LivePwned"))
                self.assertEqual(requests, [])
                page.get_by_text("Inspect system identity, coverage and scorer components", exact=True).first.click()
                self.assertTrue(page.get_by_role("heading", name="Observed outcome types").first.is_visible())
                for width in (1440, 390):
                    with self.subTest(width=width):
                        page.set_viewport_size({"width": width, "height": 900})
                        dimensions = page.evaluate("({scroll:document.documentElement.scrollWidth,client:document.documentElement.clientWidth})")
                        self.assertLessEqual(dimensions["scroll"], dimensions["client"])
                self.assertEqual(page.locator("script,img,iframe,form").count(), 0)
            finally:
                browser.close()


if __name__ == "__main__":
    unittest.main()
