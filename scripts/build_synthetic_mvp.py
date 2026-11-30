"""Build/check the synthetic MVP bundle; never modify human-review artifacts.

Purpose: reproducibly render the authorized AI feedback into thirty inspectable
packets and separate candidate gold. Contract: four fixed mvp/data outputs only;
--check writes nothing. Invariant: provenance stays agent_proposed/pending and
mechanical fixtures are never presented as expert or model performance.
Failure: changed source, linked destinations, content drift or excessive length
imbalance stops the build. Evidence: mvp/tests/test_synthetic_mvp.py validates
bundle bytes, provenance, projection and meaningful scoring failure cases.
"""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from fda_bench.synthetic_mvp import (  # noqa: E402
    DEFAULT_SEED, PROVENANCE_LABEL, SOURCE_RELATIVE, SOURCE_SHA256, VERSION,
    generate_mvp_cases, leakage_diagnostics, load_pattern_records, project_mvp_input,
)


def _json(value) -> bytes:
    return (json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False, sort_keys=True) + "\n").encode("utf-8")


def build_payloads(seed: int = DEFAULT_SEED) -> dict[str, bytes]:
    patterns = load_pattern_records()
    cases = generate_mvp_cases(seed)
    diagnostics = leakage_diagnostics(cases)
    # Development rendering bounds, not evidence of scientific validity. Actual
    # profiles and the classifier result are retained even when within bounds.
    # Evidence: SyntheticMVPTests.test_length_bounds_and_positive_control.
    if not diagnostics["structural_triplets_matched"]:
        raise ValueError("Unmatched triplet structure")
    for profile in diagnostics["length_profiles"].values():
        if (profile["packet_text_max_min_ratio"] > 1.06
                or profile["record_char_max_min_ratio"] > 1.20
                or profile["record_word_max_min_ratio"] > 1.12):
            raise ValueError("Natural prose exceeds the declared comparable-length bounds")
    payloads = {
        "public-packets.jsonl": "".join(json.dumps(project_mvp_input(case), sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n" for case in cases).encode("utf-8"),
        "private-gold.jsonl": "".join(json.dumps(case["gold"], sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n" for case in cases).encode("utf-8"),
        "pattern-records.json": _json(patterns),
    }
    manifest = {
        "schema_version": VERSION, "label": PROVENANCE_LABEL, "seed": seed,
        "source_snapshot": {"path": SOURCE_RELATIVE, "sha256": SOURCE_SHA256},
        "families": 10, "packets": 30, "variants_per_family": 3,
        "family_cells": dict(Counter(case["gold"]["cell"] for case in cases if case["variant"] == "supported")),
        "cell_weights_for_descriptive_macro": {cell: 0.25 for cell in sorted({case["gold"]["cell"] for case in cases})},
        "route_weights_for_descriptive_macro": {"IDE": 0.25, "IND": 0.25, "510(k)": 0.125, "PMA": 0.125, "NDA": 0.125, "BLA": 0.125},
        "aggregation_order": "Average variants within each family, then families within each route, then apply route weights. No inferential rank or independent-packet confidence interval.",
        "human_validation": "pending", "expert_gold": False, "model_calls": 0,
        "semantic_score": None, "expert_correctness": None,
        "authoring_lineage": {"pattern_author": patterns["pattern_author_lineage"], "renderer": patterns["renderer_lineage"],
                              "candidate_overlap": patterns["candidate_author_overlap"]},
        "mechanical_scoring": "Candidate disposition agreement and private required-witness coverage only; no entailment, scientific correctness or semantic F1.",
        "dependence": "Thirty packets are ten dependent scenario triplets, not thirty independent families.",
        "human_gate_interaction": "Builder does not modify pattern intake, reviewer registry or release approvals.",
        "leakage_diagnostics": diagnostics,
        "files": {name: {"sha256": hashlib.sha256(payload).hexdigest(), "bytes": len(payload)} for name, payload in payloads.items()},
    }
    payloads["manifest.json"] = _json(manifest)
    return payloads


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    args = parser.parse_args()
    destination = ROOT / "mvp" / "data"
    if destination.resolve() != ROOT / "mvp" / "data" or destination.is_symlink():
        raise ValueError("Refusing linked MVP data directory")
    payloads = build_payloads(args.seed)
    for name in payloads:
        path = destination / name
        if path.is_symlink() or path.resolve().parent != destination:
            raise ValueError("Refusing linked MVP output")
    if args.check:
        for name, expected in payloads.items():
            if not (destination / name).is_file() or (destination / name).read_bytes() != expected:
                raise ValueError(f"Synthetic MVP bundle drift: {name}")
    else:
        destination.mkdir(parents=True, exist_ok=True)
        for name, payload in payloads.items():
            (destination / name).write_bytes(payload)
    print(json.dumps({"status": "verified" if args.check else "written", "label": PROVENANCE_LABEL,
                      "families": 10, "packets": 30, "model_calls": 0, "semantic_score": None,
                      "files": {name: hashlib.sha256(payload).hexdigest() for name, payload in payloads.items()}}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
