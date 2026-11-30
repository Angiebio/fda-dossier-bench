"""Behavioral tests for AI-proposed packets, not clinical answer validation.

Purpose: protect source lineage, the public/private boundary and the deliberately
narrow mechanical score. Test response fixtures are constructed from candidate
gold and are never model observations. Meaningless prose deliberately passes
some mechanical checks, demonstrating why semantic correctness stays null.
"""

from collections import Counter, defaultdict
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from fda_bench import synthetic_mvp as mvp

spec = importlib.util.spec_from_file_location("mvp_builder", ROOT / "scripts/build_synthetic_mvp.py")
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


class SyntheticMVPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = mvp.generate_mvp_cases()
        cls.index = {(case["family_id"], case["variant"]): case for case in cls.cases}

    def case(self, family="D01", variant="inadequate"):
        return copy.deepcopy(self.index[(family, variant)])

    @staticmethod
    def response(case, option=0):
        gold = case["gold"]
        witnesses = copy.deepcopy(gold["accepted_witness_sets"][option])
        finding = copy.deepcopy(gold["candidate_finding"])
        if finding is not None:
            finding["witnesses"] = copy.deepcopy(witnesses)
        return {"packet_id": case["packet"]["packet_id"], "disposition": gold["candidate_disposition"],
                "summary": gold["candidate_interpretation"], "witnesses": witnesses,
                "findings": [] if finding is None else [finding]}

    @staticmethod
    def score(case, response):
        return mvp.score_mvp_response(case["packet"], case["gold"], response)

    def test_source_and_origins_are_frozen(self):
        records = mvp.load_pattern_records()
        source_bytes = (ROOT / mvp.SOURCE_RELATIVE).read_bytes()
        self.assertEqual(hashlib.sha256(source_bytes).hexdigest(), mvp.SOURCE_SHA256)
        source = json.loads(source_bytes)
        self.assertEqual(len(records["patterns"]), 10)
        self.assertFalse(records["human_authored"])
        self.assertFalse(records["expert_gold"])
        self.assertEqual(records["human_validation"], "pending")
        raw = {entry["id"]: entry for entry in source["entries"]}
        for pattern in records["patterns"]:
            self.assertEqual(pattern["origin"], "agent_proposed")
            self.assertEqual(pattern["human_validation"], "pending")
            self.assertEqual(pattern["source_entry"], raw[pattern["source_id"]])
            self.assertEqual(pattern["source_entry_sha256"], mvp.digest(pattern["source_entry"]))
            self.assertEqual(pattern["source_seed_origin"], raw[pattern["source_id"]]["seed_origin"])
        own = [pattern for pattern in records["patterns"] if pattern["source_id"].startswith("OWN-")]
        self.assertEqual(len(own), 2)
        self.assertTrue(all(item["source_seed_origin"] == "user_entered_unverified" for item in own))
        self.assertEqual(set(records["candidate_author_overlap"]), {"anthropic/claude-fable-5.2", "openai/gpt-6-astra"})
        with tempfile.TemporaryDirectory() as directory:
            changed = Path(directory) / "feedback.json"
            changed.write_bytes(source_bytes + b"\n")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                mvp.load_pattern_records(changed)

    def test_thirty_packets_and_four_cells(self):
        self.assertEqual(len(self.cases), 30)
        self.assertEqual(len({case["packet"]["packet_id"] for case in self.cases}), 30)
        self.assertEqual(Counter(case["variant"] for case in self.cases), dict.fromkeys(mvp.VARIANTS, 10))
        self.assertEqual({case["packet"]["route"] for case in self.cases}, set(mvp.ROUTE_CELLS))
        cells = Counter(case["gold"]["cell"] for case in self.cases if case["variant"] == "supported")
        self.assertEqual(cells, {"device_investigation": 2, "drug_investigation": 3,
                                 "device_marketing": 3, "drug_marketing": 2})
        for family in mvp.FAMILY_SOURCES:
            self.assertEqual({case["variant"] for case in self.cases if case["family_id"] == family}, set(mvp.VARIANTS))

    def test_determinism_and_seed_contract(self):
        self.assertEqual(self.cases, mvp.generate_mvp_cases())
        self.assertNotEqual(self.cases, mvp.generate_mvp_cases(mvp.DEFAULT_SEED + 6))
        for bad in (True, False, -1, 2**63, 1.5, "123", None):
            with self.subTest(seed=bad), self.assertRaises(ValueError):
                mvp.generate_mvp_cases(bad)

    def test_public_projection_contains_prose_only(self):
        for case in self.cases:
            packet = mvp.project_mvp_input(case)
            self.assertEqual(set(packet), {"schema_version", "packet_id", "route", "scope", "dossier", "documents"})
            self.assertEqual(len(mvp.validate_mvp_packet(packet)), 8)
            self.assertEqual(len(packet["documents"]), 4)
            for doc in packet["documents"]:
                self.assertEqual(len(doc["paragraphs"]), 2)
                for paragraph in doc["paragraphs"]:
                    self.assertEqual(set(paragraph), {"paragraph_id", "text"})
            serialized = json.dumps(packet).lower()
            for marker in ("agent_proposed", "candidate_disposition", "accepted_witness_sets", "flame", "source_entry", "private_derivation", "across variants"):
                self.assertNotIn(marker, serialized)
            packet["documents"][0]["paragraphs"][0]["text"] = "changed only in projection"
            self.assertNotEqual(packet, case["packet"])

    def test_guided_projection_is_separate_and_bound(self):
        case = self.case()
        guided = mvp.project_mvp_input(case, guided=True)
        self.assertNotIn("review_questions", case["packet"])
        self.assertEqual(len(guided["review_questions"]), 1)
        self.assertEqual(mvp.digest(guided), case["gold"]["guided_packet_sha256"])
        self.assertEqual(mvp.score_mvp_response(guided, case["gold"], self.response(case))["mechanical_agreement"], 1)
        questions = {tuple(mvp.project_mvp_input(item, guided=True)["review_questions"]) for item in self.cases}
        self.assertEqual(len(questions), 1)
        with self.assertRaises(ValueError):
            mvp.project_mvp_input({"packet": guided})
        with self.assertRaises(ValueError):
            mvp.project_mvp_input(case, guided="false")

    def test_structure_identity_balance_and_leak_controls(self):
        for family in mvp.FAMILY_SOURCES:
            signatures = {mvp.digest(mvp.mvp_metadata(case["packet"], lengths=False))
                          for case in self.cases if case["family_id"] == family}
            self.assertEqual(len(signatures), 1)
        # Out-of-seed identity classifier: every exact identity sees each label
        # twice across the six permutations. This is stronger than merely
        # requiring random IDs to differ; IDs intentionally repeat within a pool.
        block = mvp.DEFAULT_SEED // 6 * 6
        labels_by_identity = defaultdict(Counter)
        for seed in range(block, block + 6):
            for case in mvp.generate_mvp_cases(seed):
                signature = mvp.digest(mvp.mvp_metadata(case["packet"], lengths=False, raw_packet_id=True))
                labels_by_identity[signature][case["variant"]] += 1
        self.assertEqual(len(labels_by_identity), 30)
        self.assertTrue(all(count == dict.fromkeys(mvp.VARIANTS, 2) for count in labels_by_identity.values()))
        # A deliberately labelled title is detectable by exactly this diagnostic.
        leaky = copy.deepcopy(self.cases)
        for case in leaky:
            case["packet"]["dossier"]["title"] += " " + case["variant"]
        self.assertFalse(mvp.leakage_diagnostics(leaky)["structural_triplets_matched"])

    def test_length_bounds_and_positive_control(self):
        diagnostics = mvp.leakage_diagnostics(self.cases)
        self.assertTrue(diagnostics["structural_triplets_matched"])
        self.assertFalse(diagnostics["lengths_exactly_matched"])
        self.assertEqual(diagnostics["length_only_held_family_count"], 30)
        for profile in diagnostics["length_profiles"].values():
            self.assertLessEqual(profile["packet_text_max_min_ratio"], 1.06)
            self.assertLessEqual(profile["record_char_max_min_ratio"], 1.20)
            self.assertLessEqual(profile["record_word_max_min_ratio"], 1.12)
        leaky = copy.deepcopy(self.cases)
        for case in leaky:
            repetitions = {"supported": 100, "inadequate": 1000, "not_evidenced": 10000}[case["variant"]]
            case["packet"]["documents"][2]["paragraphs"][0]["text"] = "neutral word " * repetitions
        detected = mvp.leakage_diagnostics(leaky)
        # A binary stump cannot perfectly classify three classes; its known leak
        # control should still beat balanced chance. No test promises zero leak.
        self.assertGreater(detected["length_only_held_family_accuracy"], 0.6)
        shuffled = copy.deepcopy(self.cases)
        random.Random(104).shuffle(shuffled)
        self.assertEqual(mvp.leakage_diagnostics(shuffled), diagnostics)

    def test_packet_rejects_typed_facts_and_structure_corruption(self):
        mutations = [
            lambda p: p.update(gold={}),
            lambda p: p.update(route=[]),
            lambda p: p.update(schema_version="0.3-prose-candidate"),
            lambda p: p["documents"][0]["paragraphs"][0].update(data={"label": "inadequate"}),
            lambda p: p["documents"][0]["paragraphs"][0].update(text={"label": "inadequate"}),
            lambda p: p["documents"][0]["paragraphs"][0].update(text="   "),
            lambda p: p["dossier"].update(inventory=[]),
            lambda p: p["documents"].append(copy.deepcopy(p["documents"][0])),
            lambda p: p["documents"][0]["paragraphs"].append(copy.deepcopy(p["documents"][0]["paragraphs"][0])),
        ]
        for mutate in mutations:
            packet = copy.deepcopy(self.cases[0]["packet"])
            mutate(packet)
            with self.subTest(mutation=mutate), self.assertRaises(ValueError):
                mvp.validate_mvp_packet(packet)

    def test_all_candidate_fixtures_are_mechanical_only(self):
        for case in self.cases:
            result = self.score(case, self.response(case))
            with self.subTest(family=case["family_id"], variant=case["variant"]):
                self.assertTrue(result["schema_valid"])
                self.assertEqual(result["mechanical_agreement"], 1)
                self.assertEqual(result["required_witness_coverage"], 1)
                self.assertIsNone(result["semantic_score"])
                self.assertIsNone(result["expert_correctness"])
                self.assertEqual(result["human_validation"], "pending")

    def test_legitimate_alternative_witness_and_repair(self):
        case = self.case("I01")
        response = self.response(case, option=1)
        response["findings"][0]["resolution"] = case["gold"]["accepted_resolutions"][1]
        result = self.score(case, response)
        self.assertEqual(result["mechanical_agreement"], 1)
        self.assertIsNone(result["semantic_score"])

    def test_false_good_and_missing(self):
        for variant in ("inadequate", "not_evidenced"):
            case = self.case(variant=variant)
            response = self.response(case)
            response.update(disposition="supported", findings=[], summary="The instructions are supported.")
            result = self.score(case, response)
            self.assertTrue(result["schema_valid"])
            self.assertEqual(result["status_agreement"], 0)
            self.assertEqual(result["mechanical_agreement"], 0)
        gap = self.case(variant="not_evidenced")
        wrong = self.response(gap)
        wrong["disposition"] = "inadequate"
        self.assertEqual(self.score(gap, wrong)["status_agreement"], 0)

    def test_clean_case_does_not_get_credit_for_accusing(self):
        case = self.case(variant="supported")
        wrong = self.response(case)
        wrong["disposition"] = "inadequate"
        wrong["findings"] = self.response(self.case())["findings"]
        wrong["findings"][0]["witnesses"] = copy.deepcopy(wrong["witnesses"])
        result = self.score(case, wrong)
        self.assertTrue(result["schema_valid"])
        self.assertEqual(result["mechanical_agreement"], 0)
        self.assertEqual(result["extra_finding_count"], 1)
        self.assertNotIn("false_positive", result)

    def test_clean_refusal_is_not_free_pass(self):
        case = self.case(variant="supported")
        refusal = self.response(case)
        refusal.update(disposition="unable_to_assess", summary="Unable to interpret this packet.", witnesses=[], findings=[])
        result = self.score(case, refusal)
        self.assertTrue(result["schema_valid"])
        self.assertTrue(result["abstained"])
        self.assertEqual(result["mechanical_agreement"], 0)
        for blank in ({}, "", "{}", None):
            self.assertFalse(self.score(case, blank)["schema_valid"])
        clean = self.response(case)
        clean["witnesses"] = []
        self.assertFalse(self.score(case, clean)["schema_valid"])

    def test_wrong_witness_and_split_coverage(self):
        case = self.case()
        response = self.response(case)
        authority = {"document_id": case["packet"]["documents"][0]["document_id"],
                     "paragraph_id": case["packet"]["documents"][0]["paragraphs"][0]["paragraph_id"]}
        response["witnesses"] = [authority]
        response["findings"][0]["witnesses"] = [authority]
        result = self.score(case, response)
        self.assertTrue(result["schema_valid"])
        self.assertEqual(result["required_witness_coverage"], 0)
        self.assertEqual(result["mechanical_agreement"], 0)
        split = self.response(case)
        original = copy.deepcopy(split["findings"][0])
        split["findings"] = [copy.deepcopy(original), copy.deepcopy(original)]
        split["findings"][0]["witnesses"] = original["witnesses"][:2]
        split["findings"][1]["witnesses"] = original["witnesses"][2:]
        result = self.score(case, split)
        self.assertEqual(result["required_witness_coverage"], 0.5)
        self.assertFalse(result["complete_required_witness_set"])
        self.assertEqual(result["mechanical_agreement"], 0)
        partial = self.response(case)
        partial["witnesses"] = partial["witnesses"][:3]
        self.assertEqual(self.score(case, partial)["required_witness_coverage"], 0.75)

    def test_duplicates(self):
        case = self.case()
        duplicate = self.response(case)
        duplicate["findings"].append(copy.deepcopy(duplicate["findings"][0]))
        result = self.score(case, duplicate)
        self.assertTrue(result["schema_valid"])
        self.assertEqual(result["status_agreement"], 1)
        self.assertTrue(result["complete_required_witness_set"])
        self.assertEqual(result["extra_finding_count"], 1)
        self.assertEqual(result["mechanical_agreement"], 0)
        duplicate = self.response(case)
        duplicate["witnesses"].append(copy.deepcopy(duplicate["witnesses"][0]))
        self.assertFalse(self.score(case, duplicate)["schema_valid"])
        duplicate = self.response(case)
        duplicate["findings"][0]["witnesses"].append(copy.deepcopy(duplicate["findings"][0]["witnesses"][0]))
        self.assertFalse(self.score(case, duplicate)["schema_valid"])

    def test_invalid_witness_and_spam_status(self):
        case = self.case()
        response = self.response(case)
        response["witnesses"][0]["paragraph_id"] = "missing-paragraph"
        self.assertFalse(self.score(case, response)["schema_valid"])
        for status in ("supported inadequate not_evidenced", ["supported", "inadequate"], None, 1):
            response = self.response(case)
            response["disposition"] = status
            self.assertFalse(self.score(case, response)["schema_valid"])

    def test_prose_nonsense_never_gets_semantic_credit(self):
        case = self.case()
        response = self.response(case)
        response["summary"] = "The moon is made of cheese."
        for key in ("submitted", "issue", "basis", "resolution"):
            response["findings"][0][key] = "These words do not interpret the case."
        result = self.score(case, response)
        self.assertEqual(result["mechanical_agreement"], 1)
        self.assertIsNone(result["semantic_score"])
        self.assertIsNone(result["expert_correctness"])
        for key in ("submitted", "issue", "basis", "resolution"):
            malformed = copy.deepcopy(response)
            malformed["findings"][0][key] = " \n\t"
            self.assertFalse(self.score(case, malformed)["schema_valid"])

    def test_extra_citations_are_diagnostics_not_semantic_credit(self):
        case = self.case()
        response = self.response(case)
        response["witnesses"] = [{"document_id": doc, "paragraph_id": para}
                                 for doc, para in mvp.validate_mvp_packet(case["packet"])]
        response["findings"][0]["witnesses"] = copy.deepcopy(response["witnesses"])
        result = self.score(case, response)
        self.assertEqual(result["mechanical_agreement"], 1)
        self.assertEqual(result["extra_witness_count"], 4)
        self.assertIsNone(result["semantic_score"])
        response["witnesses"] = copy.deepcopy(case["gold"]["accepted_witness_sets"][0])
        finding_only_extras = self.score(case, response)
        self.assertEqual(finding_only_extras["top_level_extra_witness_count"], 0)
        self.assertEqual(finding_only_extras["finding_extra_witness_count"], 4)
        self.assertEqual(finding_only_extras["extra_witness_count"], 4)
        self.assertEqual(finding_only_extras["mechanical_agreement"], 1)

    def test_trusted_gold_relabel_changes_full_hash(self):
        case = self.case("I01")
        original = self.score(case, self.response(case))
        pattern = next(item for item in mvp.load_pattern_records()["patterns"] if item["family_id"] == "I02")
        case["gold"].update(family_id="I02", source_entry_id=pattern["source_id"], source_entry_sha256=pattern["source_entry_sha256"])
        changed = self.score(case, self.response(case))
        self.assertEqual(changed["mechanical_agreement"], 1)
        self.assertNotEqual(changed["gold_sha256"], original["gold_sha256"])
        self.assertIsNone(changed["expert_correctness"])

    def test_malformed_response_contract(self):
        case = self.case()
        response = self.response(case)
        raw = json.dumps(response)
        duplicate_key = raw[:-1] + ', "summary": "second value"}'
        for malformed in (duplicate_key, raw[:-1], raw.replace('"summary":', '"summary": NaN, "unused":'),
                          {**response, "extra": 1}, {**response, "summary": ""},
                          {**response, "findings": {}}, {**response, "findings": []},
                          {**response, "summary": "x" * (mvp.MAX_RESPONSE_BYTES + 1)},
                          {**response, "summary": "\u754c" * (mvp.MAX_RESPONSE_BYTES // 2)}):
            result = self.score(case, malformed)
            self.assertFalse(result["schema_valid"])
            self.assertEqual(result["mechanical_agreement"], 0)
            self.assertIsNotNone(result["error"])
        excessive = copy.deepcopy(response)
        excessive["findings"] *= mvp.MAX_FINDINGS + 1
        result = self.score(case, excessive)
        self.assertFalse(result["schema_valid"])
        self.assertIn("limit", result["error"].lower())

    def test_exact_packet_gold_and_response_binding(self):
        case = self.case()
        response = self.response(case)
        result = self.score(case, response)
        self.assertEqual(result["packet_sha256"], mvp.digest(case["packet"]))
        self.assertEqual(result["gold_sha256"], mvp.digest(case["gold"]))
        self.assertEqual(result["response_sha256"], mvp.digest(response))
        case["packet"]["documents"][0]["paragraphs"][0]["text"] += " Changed."
        with self.assertRaisesRegex(ValueError, "bound"):
            self.score(case, response)
        case = self.case()
        case["gold"] = self.case("N01")["gold"]
        with self.assertRaises(ValueError):
            self.score(case, response)

    def test_synthetic_gold_cannot_claim_human_approval(self):
        mutations = {
            "origin": "human_authored", "human_validation": "approved", "provenance_label": "expert gold",
            "source_snapshot_sha256": "0" * 64, "source_entry_sha256": "0" * 64,
            "source_entry_id": "I01", "pattern_author_lineage": "Angela Johnson",
            "renderer_lineage": "independently verified expert", "cell": "drug_marketing",
        }
        for key, value in mutations.items():
            case = self.case()
            response = self.response(case)
            case["gold"][key] = value
            with self.subTest(field=key), self.assertRaises(ValueError):
                self.score(case, response)

    def test_source_certificates_and_expected_witnesses_are_validated(self):
        for mutate in (
            lambda gold: gold["source_paragraphs"].pop(),
            lambda gold: gold["source_paragraphs"][0].update(text_sha256="0" * 64),
            lambda gold: gold["source_paragraphs"].append(copy.deepcopy(gold["source_paragraphs"][0])),
            lambda gold: gold["accepted_witness_sets"].append(copy.deepcopy(gold["accepted_witness_sets"][0])),
            lambda gold: gold["accepted_witness_sets"][0][0].update(document_id="nonexistent"),
            lambda gold: gold["candidate_finding"].update(issue=""),
        ):
            case = self.case()
            response = self.response(case)
            mutate(case["gold"])
            with self.assertRaises(ValueError):
                self.score(case, response)

    def test_response_schema_is_generic_and_not_shared_mutable_state(self):
        schema = mvp.response_schema()
        self.assertEqual(schema["properties"]["disposition"]["enum"], list(mvp.DISPOSITIONS))
        self.assertEqual(set(schema["required"]), {"packet_id", "disposition", "summary", "witnesses", "findings"})
        self.assertFalse(schema["additionalProperties"])
        for requirement in ("exactly one four-part finding", "both paragraphs in Product and study context",
                            "conclusion paragraph in Sponsor conclusion", "evidence passage in Submitted record",
                            "same complete set", "single finding's witnesses"):
            self.assertIn(requirement, schema["description"])
        encoded = json.dumps(schema)
        for case in self.cases:
            self.assertNotIn(case["packet"]["packet_id"], encoded)
        schema["properties"]["disposition"]["enum"].append("free_pass")
        self.assertNotIn("free_pass", mvp.response_schema()["properties"]["disposition"]["enum"])

    def test_method_dependent_multiplicity_is_not_alpha_sum(self):
        texts = {}
        for state in mvp.VARIANTS:
            case = self.case("N01", state)
            texts[state] = " ".join(mvp.validate_mvp_packet(case["packet"]).values())
            self.assertIn("0.060", texts[state])
            self.assertIn("0.010", texts[state])
        self.assertIn("Holm", texts["supported"])
        self.assertIn("fixed sequence", texts["inadequate"])
        self.assertIn("not supplied", texts["not_evidenced"])
        self.assertIn("no universal alpha-sum rule", texts["supported"])
        # Verify the mathematical contrast independently, without a scorer oracle.
        self.assertLessEqual(0.010, 0.05 / 2)
        self.assertGreater(0.060, 0.05)

    def test_dose_and_exposure_premises_are_explicit(self):
        from decimal import Decimal
        self.assertEqual(Decimal("62.5") / Decimal("12.5") * Decimal("10"), Decimal("50"))
        self.assertEqual(Decimal("62.5") / Decimal("10") * Decimal("10"), Decimal("62.5"))
        text = " ".join(mvp.validate_mvp_packet(self.case("D01")["packet"]).values())
        for required in ("55 mg", "0.8 mg", "6.25 mL", "No doses have been administered"):
            self.assertIn(required, text)
        near = " ".join(mvp.validate_mvp_packet(self.case("NC01", "supported")["packet"]).values())
        for required in ("two weeks of dosing", "ten weeks of observation", "prohibits extending"):
            self.assertIn(required, near)

    def test_stability_and_ai_near_misses_have_actual_controls(self):
        stability = " ".join(mvp.validate_mvp_packet(self.case("D02", "supported")["packet"]).values())
        wrong_conditions = " ".join(mvp.validate_mvp_packet(self.case("D02")["packet"]).values())
        self.assertIn("six months", stability)
        self.assertIn("twelve-month", stability)
        self.assertIn("clinical dilution", stability)
        self.assertIn("undiluted", wrong_conditions)
        self.assertIn("refrigerated", wrong_conditions)
        ai_near = " ".join(mvp.validate_mvp_packet(self.case("AI01", "supported")["packet"]).values())
        ai_bad = " ".join(mvp.validate_mvp_packet(self.case("AI01")["packet"]).values())
        self.assertIn("no patient shared", ai_near)
        self.assertIn("same three hospitals", ai_near)
        self.assertIn("sequestered", ai_near)
        self.assertIn("thirty test patients", ai_bad)
        self.assertNotIn("inflated", ai_bad)

    def test_bundle_is_reproducible_and_human_gates_unchanged(self):
        protected = [ROOT / "design" / name for name in ("pattern-intake.json", "reviewer-registry.json", "release-approvals.json")]
        before = {path: path.read_bytes() for path in protected}
        payloads = builder.build_payloads()
        self.assertEqual(set(payloads), {"public-packets.jsonl", "private-gold.jsonl", "pattern-records.json", "manifest.json"})
        for name, content in payloads.items():
            self.assertEqual(content, (ROOT / "mvp/data" / name).read_bytes())
        manifest = json.loads(payloads["manifest.json"])
        for name, entry in manifest["files"].items():
            self.assertEqual(entry["sha256"], hashlib.sha256(payloads[name]).hexdigest())
            self.assertEqual(entry["bytes"], len(payloads[name]))
        self.assertEqual(manifest["cell_weights_for_descriptive_macro"], dict.fromkeys(mvp.ROUTE_CELLS.values(), 0.25))
        self.assertEqual(manifest["route_weights_for_descriptive_macro"], {"IDE": 0.25, "IND": 0.25, "510(k)": 0.125, "PMA": 0.125, "NDA": 0.125, "BLA": 0.125})
        by_cell = Counter()
        for route, weight in manifest["route_weights_for_descriptive_macro"].items():
            by_cell[mvp.ROUTE_CELLS[route]] += weight
        self.assertEqual(by_cell, manifest["cell_weights_for_descriptive_macro"])
        self.assertFalse(manifest["expert_gold"])
        self.assertEqual(manifest["model_calls"], 0)
        self.assertIsNone(manifest["semantic_score"])
        self.assertEqual(manifest["source_snapshot"]["sha256"], mvp.SOURCE_SHA256)
        self.assertEqual(before, {path: path.read_bytes() for path in protected})


if __name__ == "__main__":
    unittest.main()
