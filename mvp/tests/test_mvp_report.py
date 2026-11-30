"""Inspect the report's real HTML/DOM boundaries, not its appearance in strings.

The optional browser class runs local Chromium with network requests blocked and
recorded. Synthetic hostile text is a test fixture, never a model observation.
Missing Playwright/browser installs are explicit skips, not claimed browser QA.
"""

import base64
import copy
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from fda_bench import mvp_report as report
from fda_bench.synthetic_mvp import digest, generate_mvp_cases, project_mvp_input


HOSTILE = '</script><img src="https://invalid.example/probe" onerror="window.tv4Pwned=1"><svg onload="window.tv4Pwned=2">&\u2028\u2029'


def observations(attempts=3):
    return {"schema_version": report.OBSERVATION_VERSION, "run_id": "local-fixture-not-model-performance",
            "source_artifact_sha256": "a" * 64, "resource_label": report.RESOURCE_LABEL,
            "models": [{"model_id": "openai/gpt-6-astra", "attempts": attempts,
                        "succeeded_evaluations": attempts, "schema_valid": attempts,
                        "status_agreements": 1, "complete_witness_sets": 1, "mechanical_agreements": 1,
                        "semantic_score": None, "expert_correctness": None,
                        "cost_usd": None, "receipt_sha256": "b" * 64, "notes": "Authored test fixture only."}]}


def hostile_case():
    case = next(copy.deepcopy(item) for item in generate_mvp_cases()
                if item["family_id"] == "D01" and item["variant"] == "inadequate")
    packet, gold = case["packet"], case["gold"]
    packet["packet_id"] += HOSTILE
    packet["scope"] += HOSTILE
    packet["dossier"]["title"] += HOSTILE
    packet["dossier"]["inventory_scope"] += HOSTILE
    replacements = {}
    for di, doc in enumerate(packet["documents"]):
        old_doc = doc["document_id"]
        doc["document_id"] += HOSTILE
        doc["title"] += HOSTILE
        doc["version"] += HOSTILE
        for pi, para in enumerate(doc["paragraphs"]):
            old = (old_doc, para["paragraph_id"])
            para["paragraph_id"] += HOSTILE
            para["text"] += HOSTILE
            replacements[old] = {"document_id": doc["document_id"], "paragraph_id": para["paragraph_id"]}
    packet["dossier"]["inventory"] = [doc["document_id"] for doc in packet["documents"]]
    def refs(items):
        return [copy.deepcopy(replacements[(item["document_id"], item["paragraph_id"])]) for item in items]
    gold["accepted_witness_sets"] = [refs(group) for group in gold["accepted_witness_sets"]]
    gold["candidate_finding"]["witnesses"] = refs(gold["candidate_finding"]["witnesses"])
    for name in ("submitted", "issue", "basis", "resolution"):
        gold["candidate_finding"][name] += HOSTILE
    gold["candidate_interpretation"] += HOSTILE
    gold["limits"] += HOSTILE
    gold["accepted_resolutions"] = [text + HOSTILE for text in gold["accepted_resolutions"]]
    gold["packet_id"] = packet["packet_id"]
    gold["packet_sha256"] = digest(packet)
    gold["guided_packet_sha256"] = digest(project_mvp_input(case, guided=True))
    gold["source_paragraphs"] = [
        {"witness": {"document_id": doc["document_id"], "paragraph_id": para["paragraph_id"]},
         "text_sha256": hashlib.sha256(para["text"].encode()).hexdigest()}
        for doc in packet["documents"] for para in doc["paragraphs"]]
    return case


class Inventory(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.csp, self.scripts, self.styles, self.resources, self.events = [], [], [], [], []
        self.active = None
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "meta" and attrs.get("http-equiv", "").lower() == "content-security-policy":
            self.csp.append(attrs["content"])
        if tag in ("script", "style"):
            item = {"attrs": attrs, "text": ""}
            (self.scripts if tag == "script" else self.styles).append(item)
            self.active = item
        for name, value in attrs.items():
            if name.lower().startswith("on"):
                self.events.append((tag, name, value))
            if name in ("src", "href", "action", "poster") and value and not value.startswith("#"):
                self.resources.append(value)

    def handle_data(self, text):
        if self.active is not None:
            self.active["text"] += text

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.active = None

    def data(self):
        return json.loads(next(item["text"] for item in self.scripts if item["attrs"].get("id") == "report-data"))


class MVPReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = generate_mvp_cases()

    def test_pending_and_observed_cards(self):
        pending = Inventory(report.render_mvp_report(self.cases)).data()
        self.assertEqual(len(pending["cases"]), 30)
        self.assertEqual(len(pending["observations"]["cards"]), 6)
        self.assertTrue(all(card["observation"] is None for card in pending["observations"]["cards"]))
        observed = Inventory(report.render_mvp_report(self.cases, observations())).data()
        self.assertEqual(sum(card["observation"] is not None for card in observed["observations"]["cards"]), 1)
        self.assertIsNone(observed["observations"]["cards"][0]["observation"]["cost_usd"])
        for card in observed["observations"]["cards"]:
            self.assertEqual(card["resource_label"], report.RESOURCE_LABEL)

    def test_csp_hashes_and_no_remote_resources(self):
        parsed = Inventory(report.render_mvp_report(self.cases))
        self.assertEqual(len(parsed.csp), 1)
        self.assertEqual(len(parsed.scripts), 2)
        self.assertEqual(len(parsed.styles), 1)
        self.assertEqual(parsed.resources, [])
        self.assertEqual(parsed.events, [])
        self.assertIn("default-src 'none'", parsed.csp[0])
        self.assertIn("connect-src 'none'", parsed.csp[0])
        self.assertNotIn("unsafe-inline", parsed.csp[0])
        script = next(item["text"] for item in parsed.scripts if item["attrs"].get("type") != "application/json")
        for directive, content in (("script-src", script), ("style-src", parsed.styles[0]["text"])):
            encoded = base64.b64encode(hashlib.sha256(content.encode()).digest()).decode()
            self.assertIn(directive + " 'sha256-" + encoded + "'", parsed.csp[0])
        for forbidden in ("innerHTML", "outerHTML", "insertAdjacentHTML", "document.write", "localStorage", "sessionStorage"):
            self.assertNotIn(forbidden, script)
        self.assertIsNone(re.search(r"\b(fetch|XMLHttpRequest|WebSocket|EventSource|eval)\s*\(", script))

    def test_hostile_prose_stays_data(self):
        case = hostile_case()
        run = observations(1)
        run["run_id"] = HOSTILE
        run["models"][0]["notes"] = HOSTILE
        rendered = report.render_mvp_report([case], run)
        self.assertNotIn(HOSTILE, rendered)
        parsed = Inventory(rendered)
        self.assertEqual(len(parsed.scripts), 2)
        self.assertEqual(parsed.events, [])
        self.assertEqual(parsed.resources, [])
        decoded = parsed.data()
        self.assertEqual(decoded["cases"][0]["packet"], case["packet"])
        self.assertEqual(decoded["cases"][0]["gold"], case["gold"])
        self.assertEqual(decoded["observations"]["run_id"], HOSTILE)

    def test_counts_and_cost_fail_closed(self):
        for field, value in (
            ("attempts", True), ("attempts", 0), ("attempts", 31), ("attempts", -1),
            ("succeeded_evaluations", 4), ("schema_valid", 4), ("status_agreements", 4),
            ("complete_witness_sets", 4), ("mechanical_agreements", 2),
            ("cost_usd", 0.1), ("cost_usd", "NaN"), ("cost_usd", "-0.01"),
            ("cost_usd", "1e5"), ("cost_usd", True), ("semantic_score", 0),
            ("expert_correctness", False), ("receipt_sha256", HOSTILE),
            ("model_id", HOSTILE), ("notes", {}),
        ):
            run = observations()
            run["models"][0][field] = value
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                report.render_mvp_report(self.cases, run)
        run = observations()
        run["models"][0]["cost_usd"] = "0.013400"
        self.assertEqual(Inventory(report.render_mvp_report(self.cases, run)).data()["observations"]["cards"][0]["observation"]["cost_usd"], "0.013400")

    def test_invalid_observation_envelope_and_duplicate_models(self):
        for field, value in (("resource_label", "high effort"), ("source_artifact_sha256", ""),
                             ("models", []), ("schema_version", "expert-approved"), ("run_id", "")):
            run = observations()
            run[field] = value
            with self.assertRaises(ValueError):
                report.render_mvp_report(self.cases, run)
        run = observations()
        run["models"].append(copy.deepcopy(run["models"][0]))
        with self.assertRaises(ValueError):
            report.render_mvp_report(self.cases, run)

    def test_case_integrity_and_no_mutations(self):
        cases = copy.deepcopy(self.cases)
        run = observations()
        before = copy.deepcopy((cases, run))
        report.render_mvp_report(cases, run)
        self.assertEqual((cases, run), before)
        cases[0]["packet"]["documents"][0]["paragraphs"][0]["text"] += " Edited."
        with self.assertRaises(ValueError):
            report.render_mvp_report(cases)
        for bad in ([], self.cases + [self.cases[0]]):
            with self.assertRaises(ValueError):
                report.render_mvp_report(bad)

    def test_case_label_mismatch_and_human_promotion_rejected(self):
        for mutate in (lambda item: item.update(variant="inadequate" if item["variant"] == "supported" else "supported"),
                       lambda item: item["gold"].update(human_validation="approved")):
            cases = copy.deepcopy(self.cases)
            mutate(cases[0])
            with self.assertRaises(ValueError):
                report.render_mvp_report(cases)

    def test_generated_page_is_reproducible(self):
        expected = report.render_mvp_report(self.cases).encode("utf-8")
        self.assertEqual(expected, (ROOT / "demo/mvp.html").read_bytes())


class MVPReportBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            from playwright.sync_api import sync_playwright
        except ImportError as error:
            raise unittest.SkipTest("Playwright unavailable; browser checks not performed") from error
        cls.runtime = sync_playwright().start()
        try:
            cls.browser = cls.runtime.chromium.launch(headless=True)
        except Exception as error:
            cls.runtime.stop()
            raise unittest.SkipTest(f"Chromium unavailable; browser checks not performed: {error}") from error
        cls.directory = tempfile.TemporaryDirectory(prefix="tv4-mvp-browser-")
        cls.cases = generate_mvp_cases()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.runtime.stop()
        cls.directory.cleanup()

    def setUp(self):
        self.context = self.browser.new_context(viewport={"width": 1440, "height": 1000}, accept_downloads=True)
        self.requests, self.errors = [], []
        self.page = self.context.new_page()
        self.page.on("request", lambda request: self.requests.append(request.url) if not request.url.startswith("file:") else None)
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        self.page.on("console", lambda message: self.errors.append(message.text) if message.type == "error" else None)
        self.context.route(re.compile(r"^https?://"), lambda route: route.abort())

    def tearDown(self):
        self.context.close()
        self.assertEqual(self.requests, [], "Page attempted a network request")
        self.assertEqual(self.errors, [], "Page had a script or CSP error")

    def open(self, content=None):
        path = ROOT / "demo/mvp.html"
        if content is not None:
            path = Path(self.directory.name) / "hostile.html"
            path.write_text(content, encoding="utf-8", newline="\n")
        self.page.goto(path.as_uri(), wait_until="load")
        self.page.wait_for_selector("#family-list button")

    def test_every_case_keyboard_selection_and_pending_cards(self):
        self.open()
        self.assertEqual(self.page.locator("#family-list button").count(), 10)
        self.assertEqual(self.page.locator(".model-card .pending").count(), 6)
        visited = set()
        for family in sorted({case["family_id"] for case in self.cases}):
            control = self.page.locator(f'[data-family="{family}"]')
            control.focus()
            control.press("Enter")
            self.assertEqual(self.page.locator(f'[data-family="{family}"]').get_attribute("aria-pressed"), "true")
            for index in range(3):
                variant = self.page.locator("#variant-buttons button").nth(index)
                variant.focus()
                variant.press("Enter")
                identifier = self.page.locator("#case-id").inner_text()
                visited.add(identifier)
                self.assertEqual(self.page.locator(".document").count(), 4)
                self.assertEqual(self.page.locator(".paragraph").count(), 8)
                self.assertFalse(self.page.locator("#candidate-answer").evaluate("node=>node.open"))
                actual = json.loads(self.page.locator("#public-json").text_content())
                expected = next(case["packet"] for case in self.cases if case["packet"]["packet_id"] == identifier)
                self.assertEqual(actual, expected)
                self.page.locator("#candidate-answer > summary").click()
                self.assertTrue(self.page.locator("#candidate-answer").evaluate("node=>node.open"))
        self.assertEqual(len(visited), 30)

    def test_public_download_has_no_gold(self):
        self.open()
        self.page.locator("#candidate-answer > summary").click()
        expected = json.loads(self.page.locator("#public-json").text_content())
        with self.page.expect_download() as pending:
            self.page.locator("#download-input").click()
        download = pending.value
        self.assertIsNone(download.failure())
        downloaded = json.loads(Path(download.path()).read_text(encoding="utf-8"))
        self.assertEqual(downloaded, expected)
        self.assertNotIn("gold", downloaded)
        self.assertNotIn("variant", downloaded)
        self.assertNotIn("family_id", downloaded)

    def test_mobile_layout_and_witness_navigation(self):
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.open()
        self.page.locator('[data-family="D01"]').click()
        self.page.locator("#candidate-answer > summary").click()
        self.page.locator("#candidate-answer details > summary").first.click()
        self.page.locator("#candidate-answer .witness").first.click()
        self.assertTrue(self.page.evaluate("document.activeElement.classList.contains('paragraph')"))
        self.assertLessEqual(self.page.evaluate("document.documentElement.scrollWidth"), 390)
        self.assertEqual(self.page.locator("#family-list button").count(), 10)

    def test_hostile_strings_are_inert_and_observations_are_visible(self):
        case = hostile_case()
        run = observations(1)
        run["run_id"] = HOSTILE
        run["models"][0]["notes"] = HOSTILE
        self.open(report.render_mvp_report([case], run))
        self.assertEqual(self.page.locator("img,svg,iframe,object").count(), 0)
        self.assertIsNone(self.page.evaluate("window.tv4Pwned"))
        self.assertIn(HOSTILE, self.page.locator("#case-heading").inner_text())
        self.page.locator("#candidate-answer > summary").click()
        self.assertIn(HOSTILE, self.page.locator("#candidate-answer .finding-part").first.inner_text())
        self.assertEqual(self.page.locator(".model-card .pending").count(), 5)
        self.assertIn("1 / 1", self.page.locator(".metric").first.inner_text())
        self.page.locator(".model-details > summary").click()
        self.assertIn("Unreconciled / unavailable", self.page.locator(".model-details").inner_text())
        self.assertIn(HOSTILE, self.page.locator(".model-details").inner_text())
        self.page.set_viewport_size({"width": 390, "height": 844})
        self.assertLessEqual(self.page.evaluate("document.documentElement.scrollWidth"), 390)


if __name__ == "__main__":
    unittest.main()
