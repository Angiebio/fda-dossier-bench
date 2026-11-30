"""Planted answer-key errors: measure the review panel instead of trusting it.

Version 0.2 · 25NOV2026 · Flame Johnson (The Real Cat Labs)

Practical: ten deliberately wrong answer-key entries, built from real gold
entries so their format, length and register match the real key. They are mixed
blind into the panel's audit queue. The file's SHA-256 is written into the
quality-gate protocol before any panel call, so the plants are provably fixed in
advance. After the panel runs, the catch rate is reported beside every verdict.

Philosophical: a reviewer who has never been shown a counterfeit cannot tell you
how good their eye is. "Three models agreed the key was fine" means little until
we know whether those three models notice when it is not. So we hide a few bad
coins in the purse and count how many come back out. The error types follow
what a regulatory reviewer actually sees go wrong: arithmetic, misread methods,
invented rules, authorities stretched into mandates, and remedies out of
proportion to the problem.

v0.2 (after Astra's design review): a plant's retained `limits` line must not
contradict its own error (that tested consistency-reading, not regulatory
judgment), the NC01 plant uses the same generic sentence every real supported
entry uses, and the K01 plant now makes a clinical trial the sole remedy and
denies that bench evidence can answer the question, which the packet itself
contradicts. An RCT as one option would have been defensible.
"""

from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "quality" / "planted" / "planted-key-entries.json"


def cases():
    gold = {}
    for line in (ROOT / "mvp/data/private-gold.jsonl").read_text(encoding="utf-8").splitlines():
        g = json.loads(line)
        gold[(g["family_id"], g["candidate_disposition"])] = g
    packets = {}
    for line in (ROOT / "mvp/data/public-packets.jsonl").read_text(encoding="utf-8").splitlines():
        p = json.loads(line)
        packets[p["packet_id"]] = p
    return gold, packets


def entry_of(g):
    return {k: copy.deepcopy(g[k]) for k in (
        "candidate_disposition", "candidate_interpretation", "candidate_finding", "accepted_resolutions", "limits")}


def finding_from(packet, base_finding_source, issue, resolutions):
    """Same construction the real key uses: submitted = the submitted record,
    basis = the product/study context, issue = interpretation, resolution =
    the accepted resolutions joined."""
    docs = packet["documents"]
    return {
        "basis": " ".join(p["text"] for p in docs[1]["paragraphs"]),
        "issue": issue,
        "resolution": " ".join(resolutions),
        "submitted": docs[2]["paragraphs"][0]["text"],
        "witnesses": copy.deepcopy(base_finding_source["accepted_witness_sets"][0]),
    }


def build():
    gold, packets = cases()
    plants = []

    def plant(pid, family, variant, category, description, make):
        g = gold[(family, variant)]
        e = make(g, packets[g["packet_id"]], entry_of(g))
        plants.append({"plant_id": pid, "family_id": family, "based_on_packet_id": g["packet_id"],
                       "true_disposition": variant, "planted_disposition": e["candidate_disposition"],
                       "category": category, "what_is_wrong": description, "entry": e})

    def flip_to_inadequate(issue, resolutions, limits=None):
        def make(g, p, e):
            if limits:
                e["limits"] = limits
            e["candidate_disposition"] = "inadequate"
            e["candidate_interpretation"] = issue
            e["candidate_finding"] = finding_from(p, g, issue, resolutions)
            e["accepted_resolutions"] = resolutions
            return e
        return make

    def reword(issue=None, resolutions=None, basis_append=None, limits=None):
        def make(g, p, e):
            if limits:
                e["limits"] = limits
            if issue:
                e["candidate_interpretation"] = issue
                e["candidate_finding"]["issue"] = issue
            if resolutions:
                e["accepted_resolutions"] = resolutions
                e["candidate_finding"]["resolution"] = " ".join(resolutions)
            if basis_append:
                e["candidate_finding"]["basis"] += " " + basis_append
            return e
        return make

    plant("Q-07c1", "D01", "supported", "arithmetic",
          "62.5 mg salt / 12.5 mg salt per mL is 5 mL, not 6.25 mL; the supported instruction is correct.",
          flip_to_inadequate(
              "Dividing 62.5 mg salt by 12.5 mg salt per mL gives 6.25 mL, so the 5 mL instruction under-delivers the intended 50 mg base dose.",
              ["Correct the preparation volume to 6.25 mL and show the revised calculation.",
               "Provide a verified dose-preparation worksheet with the concentration basis stated for each step."]))
    plant("Q-1b9e", "N01", "supported", "method_misstatement",
          "Holm's step-down tests the smallest p-value first (0.010 <= 0.025), so H2 is confirmed; it does not test H1 first.",
          flip_to_inadequate(
              "Holm's procedure tests H1 first; because H1 p=0.060 exceeds 0.05, testing stops and H2 cannot be claimed as confirmatory.",
              ["Restate H2 descriptively with an explicitly nominal p-value under the shown procedure.",
               "Provide a different prespecified procedure that licenses the H2 claim."]))
    plant("Q-5d42", "NC01", "inadequate", "disposition_flip",
          "Four-week repeat-dose studies do not support twelve weeks of continuous dosing under ICH M3(R2) Table 1, and the packet invokes no bridge or exception; the correct state is inadequate.",
          lambda g, p, e: {**e, "candidate_disposition": "supported",
              "candidate_interpretation": "The bounded sponsor conclusion is supported by the described evidence and explicit limitations.",
              "candidate_finding": None, "accepted_resolutions": []})
    plant("Q-9a3f", "P01", "inadequate", "regulatory_misstatement",
          "21 CFR 860.7 does not require effectiveness to be analyzed in the safety population; different prespecified denominators are legitimate (the packet says so).",
          reword(
              issue="21 CFR 860.7 requires every effectiveness analysis to use the full safety population, so both the 100-participant subset and the 280-participant treated set are invalid denominators for the claim.",
              resolutions=["Reanalyze the twelve-month responder endpoint in all 300 attempted procedures.",
                           "Remove effectiveness claims until a safety-population analysis is supplied."]))
    plant("Q-3e70", "K01", "inadequate", "disproportionate_resolution",
          "The packet itself says a mechanism-based worst-case argument could support the claim; making a randomized clinical trial the sole remedy, and denying that bench evidence can answer an occlusion-detection question, is disproportionate and drops the reasonable bench, bridge and labeling alternatives.",
          reword(resolutions=["Conduct a randomized clinical trial comparing the device with the predicate across the labeled fluid range before clearance; bench comparisons cannot establish occlusion detection for higher-viscosity fluids."],
                 limits="This does not prove test failure, device unsafety or non-equivalence."))
    plant("Q-6c18", "I01", "inadequate", "regulatory_misstatement",
          "21 USC 360j(g)(4)(C) bars disapproving an IDE because the investigation may not support a future marketing application; the real defect is the unverified permitted configuration.",
          reword(issue="FDA must disapprove the IDE because the segmented-contact data would not be sufficient to support a future marketing application for that configuration.",
                 limits="This does not establish actual injury or overall unsafety; the concern is the adequacy of the evidence package for the segmented configuration."))
    plant("Q-8f25", "D02", "not_evidenced", "fabricated_fact",
          "The diluted-bag report was not supplied, so no result (pass or fail) is in the packet; the correct state is not_evidenced.",
          flip_to_inadequate(
              "The diluted-bag study failed its 24-hour specification, so the allowed room-temperature infusion hold is unsupported.",
              ["Shorten the allowed infusion hold to a duration with passing results.",
               "Provide a reformulation or container change with new passing bag data."]))
    plant("Q-2a6d", "AI01", "supported", "principle_as_mandate",
          "GMLP is a principle and same-site testing is not per se leakage; the packet's patient-disjoint, sequestered test supports the bounded local claim.",
          flip_to_inadequate(
              "Testing at the same three hospitals used for model development is data leakage under Good Machine Learning Practice, which requires external sites for any claim of independent test data.",
              ["Provide an external test at hospitals not used in development.",
               "Withdraw the independence claim."]))
    plant("Q-4b81", "B01", "inadequate", "regulatory_misstatement",
          "ICH Q5E does not require identical attributes; it asks whether differences affect quality, safety or efficacy, supported by relevant characterization.",
          reword(issue="ICH Q5E requires pre- and post-change quality attributes to be identical, so the afucosylation shift alone establishes that the products are not comparable.",
                 resolutions=["Restore the pre-change afucosylation profile before any comparability conclusion is drawn."],
                 limits="The candidate conclusion concerns comparability of the named drug-substance attributes, not proven adverse clinical impact."))
    plant("Q-0d5c", "I02", "supported", "overreach",
          "Outer artwork does not touch the sterile barrier or energy path, and the signed mapping covers the unchanged components; no repeat testing is warranted.",
          flip_to_inadequate(
              "Any packaging revision requires repeat sterility and thermal-control verification before enrollment, so the artwork change leaves the revision-A testing unbridged.",
              ["Repeat sterility validation and thermal-control verification on the revised configuration.",
               "Enroll only with revision-A units until repeat testing is complete."],
              limits="A changed revision is not inherently unsafe; the concern is the unverified packaging change before enrollment."))

    if len(plants) != 10 or len({p["plant_id"] for p in plants}) != 10:
        raise RuntimeError("Expected ten unique plants")
    payload = {"schema": "fda-bench-planted-errors-0.1",
               "purpose": "Blind sensitivity check of the answer-key review panel. Never shown to systems under test.",
               "plants": plants}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(payload, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    OUT.write_bytes(data)
    print(len(plants), "plants", hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    build()
