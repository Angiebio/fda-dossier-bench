"""Break-it-on-purpose tests for the computation oracles (quality/oracles.py).

Version 0.1 · 25NOV2026 · Flame Johnson (The Real Cat Labs)

Each test edits one packet's prose in memory the way a careless revision might
(wrong divisor, swapped multiplicity procedure, longer dosing, changed count, a
deleted sentence) and checks that the oracle notices. An oracle that still
agrees after its numbers change was never reading them.
"""

from __future__ import annotations

import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "quality"))
import oracles  # noqa: E402


def edited(cases, family, variant, old, new):
    cases = copy.deepcopy(cases)
    packet, gold = cases[(family, variant)]
    hits = 0
    for document in packet["documents"]:
        for paragraph in document["paragraphs"]:
            if old in paragraph["text"]:
                paragraph["text"] = paragraph["text"].replace(old, new)
                hits += 1
    if not hits:
        raise AssertionError(f"test edit did not apply: {old!r}")
    return cases


class OracleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases = oracles.load_cases()

    def test_all_oracles_agree_with_current_key(self):
        rows = oracles.run_all()
        self.assertEqual(len(rows), 10)
        self.assertTrue(all(r["agrees"] for r in rows), [r for r in rows if not r["agrees"]])

    def test_d01_wrong_divisor_is_caught(self):
        cases = edited(self.cases, "D01", "supported",
                       "divides by 12.5 mg salt per mL, instructing 5 mL", "divides by 10 mg base-equivalent per mL, instructing 6.25 mL")
        row = next(r for r in oracles.oracle_d01(cases) if r["variant"] == "supported")
        self.assertEqual(row["oracle_disposition"], "inadequate")
        self.assertFalse(row["agrees"])

    def test_d01_inconsistent_volume_raises(self):
        cases = edited(self.cases, "D01", "supported", "instructing 5 mL", "instructing 5.5 mL")
        with self.assertRaises(AssertionError):
            oracles.oracle_d01(cases)

    def test_n01_procedure_swap_is_caught(self):
        cases = edited(self.cases, "N01", "supported", "uses Holm's step-down procedure", "uses a fixed-sequence procedure that tests H1 first")
        row = next(r for r in oracles.oracle_n01(cases) if r["variant"] == "supported")
        self.assertEqual(row["oracle_disposition"], "inadequate")

    def test_n01_holm_threshold_is_real(self):
        cases = edited(self.cases, "N01", "supported", "H2 p=0.010", "H2 p=0.030")
        row = next(r for r in oracles.oracle_n01(cases) if r["variant"] == "supported")
        self.assertEqual(row["computed"]["confirmatory_rejections"], [])  # 0.030 > 0.05/2

    def test_nc01_longer_dosing_is_caught(self):
        cases = edited(self.cases, "NC01", "supported", "receives two weeks of dosing", "receives six weeks of dosing")
        row = next(r for r in oracles.oracle_nc01(cases) if r["variant"] == "supported")
        self.assertEqual(row["oracle_disposition"], "inadequate")

    def test_p01_changed_count_is_caught(self):
        cases = edited(self.cases, "P01", "supported", "224 responders", "200 responders")
        row = next(r for r in oracles.oracle_p01(cases) if r["variant"] == "supported")
        self.assertFalse(row["agrees"])

    def test_d02_wrong_container_is_caught(self):
        cases = edited(self.cases, "D02", "supported", "uses the intended clinical dilution, bag and room-temperature condition",
                       "uses undiluted vials under refrigeration")
        row = next(r for r in oracles.oracle_d02(cases) if r["variant"] == "supported")
        self.assertEqual(row["oracle_disposition"], "inadequate")

    # Astra's four in-memory probes (25 Nov 2026). Each passed v0.1 silently,
    # because P01 and D02 read a premise from the sibling packet.
    def test_astra_d02_longer_allowed_hold_is_caught(self):
        cases = edited(self.cases, "D02", "supported", "room temperature for up to 24 hours", "room temperature for up to 48 hours")
        row = next(r for r in oracles.oracle_d02(cases) if r["variant"] == "supported")
        self.assertEqual(row["oracle_disposition"], "inadequate")

    def test_astra_d02_failing_results_are_caught(self):
        cases = edited(self.cases, "D02", "supported", "with passing results", "with failing results")
        row = next(r for r in oracles.oracle_d02(cases) if r["variant"] == "supported")
        self.assertEqual(row["oracle_disposition"], "inadequate")

    def test_astra_p01_prescribed_population_change_is_caught(self):
        cases = edited(self.cases, "P01", "supported", "effectiveness as 280 treated participants", "effectiveness as 300 treated participants")
        row = next(r for r in oracles.oracle_p01(cases) if r["variant"] == "supported")
        self.assertEqual(row["oracle_disposition"], "inadequate")

    def test_astra_p01_claimed_percent_change_is_caught(self):
        cases = edited(self.cases, "P01", "supported", "showed an 80 percent response", "showed an 50 percent response")
        row = next(r for r in oracles.oracle_p01(cases) if r["variant"] == "supported")
        self.assertFalse(row["agrees"])

    def test_p01_wrong_stated_percent_is_arithmetic_error(self):
        cases = edited(self.cases, "P01", "inadequate", "140 responders among 280, or 50 percent", "140 responders among 280, or 60 percent")
        row = next(r for r in oracles.oracle_p01(cases) if r["variant"] == "inadequate")
        self.assertEqual(row["oracle_disposition"], "arithmetic_error")

    def test_missing_sentence_fails_loud(self):
        cases = edited(self.cases, "D01", "inadequate", "proposes a 50 mg free-base dose", "proposes a dose")
        with self.assertRaises(RuntimeError):
            oracles.oracle_d01(cases)


if __name__ == "__main__":
    unittest.main()
