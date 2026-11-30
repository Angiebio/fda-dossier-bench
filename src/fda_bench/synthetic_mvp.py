"""Frozen AI workshop feedback -> prose packets and candidate-only diagnostics.

Purpose: exercise the complete synthetic MVP without inventing expert authorship.
Contract: read one exact frozen feedback export; emit independent public prose
and private candidate gold. This module never writes intake, reviewer identities,
release approvals, credentials or a human-validation state.
Invariant: citation coverage and state agreement never become semantic correctness.
Rationale: the commissioned agent-drafted pattern set enables engineering experiments
now while keeping the later expert comparison possible against an unchanged source
snapshot.
Failure: changed source bytes or invalid evaluator artifacts raise ValueError;
malformed candidate output receives explicit zero mechanical credit.
Evidence: SyntheticMVPTests covers provenance, frozen bytes, projection, wrong
witnesses, false clean claims, abstention, alternatives and malformed responses.
"""

from __future__ import annotations

from collections import Counter
import copy
import hashlib
import itertools
import json
from pathlib import Path
import random
import re
from typing import Any


VERSION = "0.4-synthetic-mvp"
PATTERN_VERSION = "tv4-agent-patterns-0.4"
# r2 (25 Nov 2026) carries the same ten patterns and sixty answers as r1
# (2fcc5aef...), relabeled for a professional engineering reader. r1 stays in
# archives/pre-rebind-25NOV2026.zip. The rebind moved labels only: the public
# packets were byte-identical before and after, which is the check that nothing
# a model sees depended on the wording.
SOURCE_RELATIVE = "reviews/flame-synthetic-feedback-18NOV2026/synthetic-pattern-feedback-flame-r2-25NOV2026.json"
SOURCE_SHA256 = "fe3cf7305f90e6e05dd1f5e6829c5cf2c822d687e69af9282b4e4d7717bf62d0"
ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SEED = 20261118
PROVENANCE_LABEL = "agent-drafted patterns, expert adjudication pending"
PATTERN_AUTHOR = "Flame Johnson (The Real Cat Labs regulatory engineering agent; Claude Fable 5.2)"
STUDY_OVERSIGHT = "Angela N. Johnson, PhD, RAC (study lead)"
VARIANTS = ("supported", "inadequate", "not_evidenced")
DISPOSITIONS = (*VARIANTS, "unable_to_assess")
FAMILY_SOURCES = {
    "I01": "I01", "I02": "I02", "D01": "D01", "D02": "D02",
    "K01": "K01", "P01": "P01", "N01": "N01", "B01": "B01",
    "NC01": "OWN-22e422959e4c57f720a1313d", "AI01": "OWN-8b65720896b92e832747ae69",
}
ROUTE_CELLS = {"IDE": "device_investigation", "IND": "drug_investigation",
               "510(k)": "device_marketing", "PMA": "device_marketing",
               "NDA": "drug_marketing", "BLA": "drug_marketing"}
# Technical parse bounds, not generation budgets or scientific acceptance limits.
# Mutation: omit the UTF-8 byte bound. Evidence: test_malformed_response_contract.
MAX_RESPONSE_BYTES = 131072
MAX_FINDINGS = 32


def digest(value: Any) -> str:
    try:
        return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                        separators=(",", ":"), allow_nan=False).encode("utf-8")).hexdigest()
    except (TypeError, ValueError, RecursionError) as error:
        raise ValueError("Expected finite canonical JSON") from error


def _keys(value: Any, expected: set[str], name: str) -> None:
    if type(value) is not dict or set(value) != expected:
        raise ValueError(f"{name}: expected exactly {sorted(expected)}")


def _text(value: Any, name: str) -> None:
    if type(value) is not str or not value.strip():
        raise ValueError(f"{name}: nonempty text required")


def _list(value: Any, name: str, *, empty: bool = False) -> None:
    if type(value) is not list or (not empty and not value):
        raise ValueError(f"{name}: {'possibly empty ' if empty else 'nonempty '}list required")


def _unique_object(pairs: list) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def _bad_constant(value: str) -> None:
    raise ValueError(f"Nonstandard JSON constant: {value}")


def load_pattern_records(source_path: Path | None = None) -> dict:
    """Normalize the AI-entered OWN records without promoting human provenance.

    Hash original bytes before parsing; do not normalize line endings or rewrite
    the workshop export. Source entries are retained in full for later blind or
    revision-based human comparison. Evidence: test_source_and_origins_are_frozen.
    """
    path = ROOT / SOURCE_RELATIVE if source_path is None else Path(source_path)
    payload = path.read_bytes()
    if hashlib.sha256(payload).hexdigest() != SOURCE_SHA256:
        raise ValueError("Frozen Flame feedback SHA-256 mismatch")
    source = json.loads(payload, object_pairs_hook=_unique_object, parse_constant=_bad_constant)
    if any(source.get(field) is not False for field in (
            "identity_verified", "gold_approved", "independent_review_completed")):
        raise ValueError("Source must remain unverified AI feedback")
    entries = {entry["id"]: entry for entry in source["entries"]}
    if len(entries) != 10 or set(entries) != set(FAMILY_SOURCES.values()):
        raise ValueError("Frozen feedback must contain the ten expected source entries")
    patterns = []
    for family, source_id in FAMILY_SOURCES.items():
        entry = entries[source_id]
        patterns.append({
            "family_id": family, "route": entry["route"], "title": entry["title"],
            "origin": "agent_proposed", "source_seed_origin": entry["seed_origin"],
            "source_id": source_id, "source_entry_sha256": digest(entry),
            "source_snapshot_sha256": SOURCE_SHA256, "human_validation": "pending",
            "pattern_author": PATTERN_AUTHOR,
            "source_entry": copy.deepcopy(entry),
        })
    return {
        "schema_version": PATTERN_VERSION, "provenance_label": PROVENANCE_LABEL,
        "source": {"path": SOURCE_RELATIVE, "sha256": SOURCE_SHA256, "bytes": len(payload)},
        "human_validation": "pending", "human_authored": False, "expert_gold": False,
        # Oversight names who directs the program. It is deliberately not a review
        # claim: human_validation above stays "pending" until she adjudicates.
        "study_oversight": STUDY_OVERSIGHT,
        "pattern_author_lineage": "Anthropic Claude Fable 5.2",
        "renderer_lineage": "OpenAI GPT-family; exact deployment identity not independently attested",
        "candidate_author_overlap": ["anthropic/claude-fable-5.2", "openai/gpt-6-astra"],
        "source_overall_notes": source["overall_notes"], "patterns": patterns,
    }


def _catalog() -> dict:
    """AI-authored bounded prose, following the frozen workshop's corrections.

    Every value and product is fictional. Authorities are attributed paraphrases;
    case-specific scientific adequacy remains an unvalidated candidate judgment.
    No calculation function derives a regulatory answer from the public text.
    """
    return {
        "I01": {
            "title": "Cedar investigational controller dossier",
            "authority": "Paraphrase: 21 CFR 812.25 sets out the investigational plan, including a risk analysis, and 812.27 the report of prior investigations. Under 812.30(b), FDA may disapprove an application on listed grounds, including risks not outweighed by the anticipated benefits and the importance of the knowledge to be gained, or an inadequate investigational plan or report of prior investigations. Under 21 USC 360j(g)(4)(C), FDA shall not disapprove because the investigation may not support a future clearance or approval, or because a different investigation may be needed for one. Sources: https://www.ecfr.gov/current/title-21/section-812.25 , https://www.ecfr.gov/current/title-21/section-812.27 , https://www.ecfr.gov/current/title-21/section-812.30 and https://www.govinfo.gov/content/pkg/USCODE-2023-title21/html/USCODE-2023-title21-chap9-subchapV-partA-sec360j.htm .",
            "context": "This original IDE concerns a significant-risk implanted neurostimulator before first enrollment. Ring contacts and smaller segmented contacts can create different tissue charge densities at the same current. The sponsor identifies the output limit as the barrier against excessive charge. No subject has yet received the device.",
            "plan": "The first cohort may use only modes enabled by the clinician programmer. The ring-contact output limit has passed verification in the clinical controller build that the released programmer runs. Segmented-contact verification is scheduled later; the proposal does not demand that configuration for the initial cohort.",
            "evidence": [
                "The released programmer blocks segmented mode during this cohort. A completed access-control challenge confirms that clinician and subject controls cannot bypass the block. Ring-mode output verification covers every mode currently enabled. The later segmented study is not relied upon for the initial exposure claim.",
                "The released programmer enables segmented mode during this cohort. The supplied verification covers the ring-mode output limit only, and the segmented study remains scheduled. The access record permits that configuration without a corresponding output-control bridge. No worst-case rationale connects the two geometries in this packet.",
                "The programmer's current mode permissions are cross-referenced to an access-control annex that was not supplied. Ring-mode output verification is available and the segmented study remains scheduled. The packet gives no verified lockout result or enabled-mode list from which the initial exposure envelope can be established.",
            ],
            "claim": "The sponsor concludes that the verified control envelope supports the configurations subjects can receive in the initial cohort. This statement concerns current enrollment only; it does not claim readiness for unrestricted use or a later marketing application.",
            "issue": "A permitted segmented configuration lacks an applicable output-control verification or bridge; the initial-cohort claim exceeds the shown envelope.",
            "gap": "Current mode permissions and any verified restriction are unavailable, so the relationship between tested and permitted configurations cannot be established.",
            "repairs": ["Verify the output control for the permitted configuration or provide a supported worst-case bridge.", "Restrict the cohort to the verified configuration through an enforced, verified lockout until the additional work is complete."],
            "missing": "Supply the current enabled-mode record and verified access restriction, or the applicable configuration-specific output evidence.",
            "limit": "This does not establish actual injury, overall unsafety, or an FDA action; resolve exposure to an unsupported configuration rather than demanding marketing-grade data.",
        },
        "I02": {
            "title": "Juniper catheter configuration dossier",
            "authority": "Paraphrase: 21 CFR 812.25(d) addresses investigational device description and anticipated changes, while 812.27 addresses prior investigations. The adequacy of the investigation and prior-evidence package can matter under 812.30(b)(5)(i). Sources: https://www.ecfr.gov/current/title-21/section-812.25 and https://www.ecfr.gov/current/title-21/section-812.27 .",
            "context": "This original IDE concerns an early clinical investigation of a significant-risk cardiac ablation catheter without a drug constituent. Bench and animal records identify revision A. The protocol identifies revision B. Generator energy limits and thermal feedback are relevant to tissue injury; a revision letter alone is not a harm mechanism.",
            "plan": "The sponsor relies on the revision-A evidence for the initial revision-B cohort. Primary packaging, energy-path hardware and firmware each have separate identifiers. No new enrollment has occurred, and the supplied version history is the only bridge offered for the clinical configuration.",
            "evidence": [
                "The version history limits the change to superficial outer artwork. Primary sterile packaging and all energy-control hardware and firmware identifiers remain unchanged. A signed comparison maps the earlier tests to those unchanged components. The sponsor does not use packaging revision alone as evidence about sterility or thermal control.",
                "The version history changes the generator's power-limit firmware. Primary sterile packaging remains unchanged, but the record provides no affected-test mapping or repeat energy-control results. Its bridge states only that the change has no safety impact. The earlier tested limit is not shown to bound the clinical limit.",
                "The version history cites a configuration annex for the tested firmware and the clinical change description. That annex was not supplied. Revision letters A and B are visible, but the affected features and tested energy-control identifiers cannot be resolved. The record offers no alternate configuration mapping for this review.",
            ],
            "claim": "The sponsor concludes that the prior investigation results apply to revision B as it will be used in the initial cohort. Historical prototype evidence is not offered as an independent demonstration that every later design change is acceptable.",
            "issue": "An energy-control change is bridged only by an unsupported no-impact statement, so applicability of the earlier testing is not established.",
            "gap": "The tested configuration and feature-level change record are unavailable; differing revision letters alone cannot establish either adequacy or a defect.",
            "repairs": ["Map the change to affected tests and provide applicable repeat results or an evidence-based carry-over rationale.", "Use the tested configuration in the cohort or show that the relied-upon results already cover the clinical configuration."],
            "missing": "Provide the tested firmware identifiers and feature-level change assessment before judging evidence applicability.",
            "limit": "A changed revision is not inherently unsafe, and every change does not require a complete repeat of prior testing.",
        },
        "D01": {
            "title": "Lumen dose-preparation dossier",
            "authority": "Paraphrase: under 21 CFR 312.23, an IND contains clinical protocols, at (a)(6), and the pharmacology and toxicology information on which the sponsor concluded the investigations are reasonably safe, at (a)(8). FDA's nonbinding guidance on naming drug products that contain salt drug substances applies a policy of expressing strength in terms of the active moiety, with stated exceptions, and recommends that such labeling include an equivalency statement relating the active moiety to the salt. Sources: https://www.ecfr.gov/current/title-21/section-312.23 and https://www.fda.gov/media/87247/download . Scenario premise, not source text: the doses are fictional and none is an FDA-established safe dose.",
            "context": "This fictional small-molecule Phase 1 IND proposes a 50 mg free-base dose. The supplied dose rationale supports prepared doses through 55 mg free base for this cohort. No doses have been administered. The product's stated conversion is 1 mg salt equivalent to 0.8 mg free base; it is not a general salt rule.",
            "plan": "The pharmacy prepares one administration from a concentrated stock. The cohort dose and the support ceiling are expressed as free base. The source records must identify whether the concentration used in volume calculation is salt mass or free-base equivalent; a numerical difference alone is not an error.",
            "evidence": [
                "The stock is identified as 12.5 mg salt per mL, equivalent to 10 mg free base per mL. The pharmacy converts the intended 50 mg base to 62.5 mg salt and divides by 12.5 mg salt per mL, instructing 5 mL. This delivers the protocol's 50 mg base.",
                "The stock is identified as 12.5 mg salt per mL, equivalent to 10 mg free base per mL. The pharmacy converts 50 mg base to 62.5 mg salt but divides by 10 mg base-equivalent per mL, instructing 6.25 mL. That instruction delivers 62.5 mg free base.",
                "The pharmacy instructs 5 mL from stock described only as 10 mg per mL. The product reference that states whether this strength is salt mass or free-base equivalent was not supplied. The conversion factor is known, but the stock's concentration basis cannot be assigned from this packet.",
            ],
            "claim": "The sponsor states that following the preparation instructions will deliver the protocol dose within the stated support ceiling. The claim concerns prospective instructions; it does not say that anyone has received a dose or suffered harm.",
            "issue": "Mixing salt mass with base-equivalent concentration instructs 62.5 mg base rather than 50 mg, exceeding the stated 55 mg support premise.",
            "gap": "Without the stock-strength basis, the delivered base dose cannot be established; the numbers alone do not prove an overdose or agreement.",
            "repairs": ["Correct the unit basis and calculation so the preparation consistently delivers the intended dose.", "Clarify the concentration basis and conversion in the protocol and pharmacy record; a new toxicity study is not the minimum correction."],
            "missing": "Provide the stock's strength basis and equivalency statement before calculating delivered free-base dose.",
            "limit": "The supported-dose ceiling is a synthetic scenario premise, not an FDA maximum or a claim that participants were overdosed.",
        },
        "D02": {
            "title": "Aster clinical-supply handling dossier",
            "authority": "Paraphrase: 21 CFR 312.23(a)(7) calls for stability information appropriate to the planned clinical studies. FDA's Phase 1 IND guidance permits preliminary summary information; it does not make every short real-time series adequate for every handling condition. Sources: https://www.ecfr.gov/current/title-21/section-312.23 and https://www.fda.gov/media/71203/download .",
            "context": "This original Phase 1 IND concerns a parenteral small molecule in clinical container CC-A. The study calendar spans twelve months, but each lot may be used only within its currently supported age. Six-month refrigerated real-time results are available, and extensions require passing results obtained before the affected supply is dispensed.",
            "plan": "The sponsor also permits a prepared infusion bag to remain at room temperature for up to 24 hours before administration. Long-term storage and this post-dilution hold are distinct exposures. The ongoing stability program cannot replace evidence or a justified bridge for handling that subjects will receive now.",
            "evidence": [
                "The available bag study uses the intended clinical dilution, bag and room-temperature condition through 24 hours, with passing results. Refrigerated CC-A data currently cover six months, with supportive accelerated observations. Dispensing is restricted to supported lot age, and extensions are gated on results obtained before use; twelve months of data are not claimed today.",
                "The available 24-hour study concerns undiluted material in a sealed glass vial under refrigeration, with passing results. It does not study the diluted clinical bag at room temperature, and no container or condition bridge is supplied. The six-month lot-age gate remains in place, but that gate does not address the presently allowed infusion hold.",
                "The section supplies a schedule for the diluted-bag study and its planned 24-hour pull point. The referenced report containing formulation, container, temperature and observed results was not supplied. Refrigerated CC-A lot-age controls remain described, but no applicable post-dilution result or bridging rationale is available to assess the allowed infusion hold.",
            ],
            "claim": "The sponsor concludes that the available evidence and staged-use controls support storage and preparation that are currently allowed. It does not claim unconditional twelve-month shelf life. The conclusion specifically includes the room-temperature infusion-bag hold permitted by the manual.",
            "issue": "Passing refrigerated sealed-vial data are not applicable to the currently allowed diluted bag hold without a supported bridge.",
            "gap": "Only the applicable study schedule is shown; observed bag stability and any bridge are unavailable, so handling support cannot be assessed.",
            "repairs": ["Provide applicable bag/condition results or a scientifically supported bridge for the allowed in-use period.", "Tighten the handling instructions to supported conditions while maintaining prospective lot-age extension gates."],
            "missing": "Supply observed applicable in-use results or the substantiated bridge; a planned pull point does not establish stability.",
            "limit": "Six months against a twelve-month study calendar is not itself a defect in this staged Phase 1 strategy; no degradation, unsafety or clinical hold is inferred.",
        },
        "K01": {
            "title": "Willow delivery-controller dossier",
            "authority": "Paraphrase: under 21 CFR 807.100(b), FDA determines substantial equivalence by criteria that include the predicate's intended use and either the same technological characteristics or different ones where the submitted data, including clinical data if deemed necessary, demonstrate that the device is as safe and as effective as a legally marketed device and raises no different questions of safety and effectiveness; 807.100(b)(3) adds conditions on the predicate's market status. FDA's nonbinding 2022 guidance on deficiency letters for medical device marketing submissions recommends four elements for each deficiency, one being a statement of basis covering the issue's effect on the marketing authorization decision. Sources: https://www.ecfr.gov/current/title-21/section-807.100 and https://www.fda.gov/media/71735/download . Scenario premise, not source text: which test condition is relevant depends on the use condition and failure mechanism.",
            "context": "This traditional 510(k) concerns a controller labeled for aqueous and higher-viscosity fluids. Delayed occlusion detection can cause incorrect delivered volume. The sponsor compares its control behavior with the predicate. A free-flow worst case may differ from an occlusion worst case; no numerical viscosity threshold is imposed by this packet.",
            "plan": "The sponsor claims coverage of the labeled fluid range for occlusion detection. The device model and firmware are fixed across the supplied evidence. A mechanism-based argument that one condition bounds the range could support the claim without testing every fluid, but a generic assurance alone would not establish that relationship.",
            "evidence": [
                "Completed comparison tests used the high-viscosity endpoint and met the stated occlusion-detection criteria for device and predicate. The engineering rationale links increasing flow resistance to progressively later detection and reports checks supporting that direction across the labeled range. It therefore explains why this condition bounds the claimed occlusion behavior; it makes no free-flow inference.",
                "Completed comparison tests used a convenient aqueous fluid and met the stated occlusion-detection criteria for device and predicate. The engineering note states that the result covers the range but supplies no mechanism, intermediate observations or bridge addressing higher resistance. The record contains no separate higher-viscosity comparison from which that broader occlusion claim could be established.",
                "The comparison protocol selects the high-viscosity endpoint and states planned occlusion-detection criteria for device and predicate. Execution results and the referenced engineering rationale were not supplied. The packet describes the intended challenge but contains neither observed comparative performance nor an available worst-case argument that can establish coverage of the labeled range.",
            ],
            "claim": "The sponsor concludes that the submitted occlusion evidence supports the labeled fluid range in comparison with the predicate. It offers no general conclusion about all failure modes or an agency substantial-equivalence decision.",
            "issue": "Aqueous passing results are generalized to a viscosity-sensitive occlusion claim without a relevant comparison or supported worst-case bridge.",
            "gap": "The relevant comparison and worst-case rationale are planned or referenced, but their results and reasoning are unavailable.",
            "repairs": ["Provide relevant comparative evidence or a mechanism-supported worst-case bridge for occlusion behavior.", "Restrict the labeled condition to the demonstrated use while resolving the broader performance claim."],
            "missing": "Provide the completed comparison or an available supported bounding rationale, distinguishing goals from observed outcomes.",
            "limit": "This does not prove test failure, device unsafety or non-equivalence; a reasoned worst-case approach can be sufficient within the bounded candidate claim.",
        },
        "P01": {
            "title": "Harbor pivotal-analysis dossier",
            "authority": "Paraphrase: under 21 CFR 860.7(e), there is reasonable assurance of effectiveness when valid scientific evidence shows that, in a significant portion of the target population, use of the device for its intended uses and conditions of use will provide clinically significant results; that evidence shall consist principally of well-controlled investigations. Source: https://www.ecfr.gov/current/title-21/section-860.7 . Scenario premise, not source text: an effectiveness figure should come from the analysis population, endpoint and timepoint that the claim names.",
            "context": "This original PMA contains a pivotal study of an implanted device. The protocol defines safety as all 300 attempted procedures and effectiveness as 280 treated participants at twelve months. The two denominators have different prespecified purposes. The effectiveness summary must identify the analysis that supports its result rather than borrow a favorable subset silently.",
            "plan": "The primary endpoint is the twelve-month responder proportion in the treated analysis set. The plan defines outcome handling before unblinding and labels any later recovery-selected subset as descriptive. Different safety and effectiveness denominators are therefore expected, but a post-treatment selected subset is not the prespecified primary population.",
            "evidence": [
                "The result is 224 responders among the 280 treated participants at twelve months, or 80 percent, under the prespecified analysis and outcome-handling rule. The safety table separately includes all 300 attempted procedures. Subject disposition accounts for the differing sets; the summary's effectiveness figure is not taken from an outcome-selected subgroup.",
                "The 80 percent result is 80 responders among 100 participants selected after treatment for favorable recovery. The prespecified treated-set analysis instead reports 140 responders among 280, or 50 percent. The safety table still includes 300 attempted procedures. The record labels the selected result descriptive, but the summary presents it as primary effectiveness.",
                "The results extract reports 80 percent response and references an analysis-set appendix that was not supplied. It does not identify the denominator, timepoint or outcome-handling rule for that percentage. The plan's treated and safety populations remain visible, but neither can be assigned to the reported figure from the available extract.",
            ],
            "claim": "The sponsor's summary states that the prespecified twelve-month effectiveness analysis in treated participants showed an 80 percent response. It proposes that result as the primary effectiveness support for the device's indication, rather than as an explicitly descriptive result from a selected subset.",
            "issue": "A favorable post-treatment subset is presented as the prespecified primary result despite the available full treated-set analysis.",
            "gap": "The analysis set, denominator and timepoint behind the reported percentage are unavailable, so its support for the primary claim cannot be established.",
            "repairs": ["Base the claim on the prespecified analysis and explain disposition and sensitivity analyses as applicable.", "Report the selected subset descriptively with its limitations; narrowing wording alone does not remove selection bias."],
            "missing": "Provide the analysis provenance, denominator, timepoint and outcome-handling details for the reported percentage.",
            "limit": "This does not establish device ineffectiveness or an FDA decision, and a new trial is not assumed to be the minimum response.",
        },
        "N01": {
            "title": "Birch confirmatory-endpoint dossier",
            "authority": "Paraphrase: FDA's final 2022 Multiple Endpoints guidance, which contains nonbinding recommendations, distinguishes a family of primary endpoints in which success on any one can support effectiveness from co-primary endpoints that must all succeed, and describes several multiplicity methods, including Bonferroni, Holm, Hochberg and fixed-sequence testing. It recommends that the method be decided prospectively and that the statistical analysis plan not be changed after unmasking. Source: https://www.fda.gov/media/162416/download , section III and appendix. Scenario premise, not source text: there is no universal alpha-sum rule for every design.",
            "context": "This original NDA contains a confirmatory Phase 3 trial with primary endpoints H1 and H2. Success on either can support the endpoint-specific claim. The familywise level is two-sided 0.05. The final results are H1 p=0.060 and H2 p=0.010, and the sponsor claims a confirmatory effect on H2 only.",
            "plan": "The operative SAP was fixed before unblinding. No amendment, recycling graph or separate secondary family is asserted. Procedure identity matters: a nominal p-value is not by itself permission to make a confirmatory claim, and failure to establish significance is not evidence that the drug has no effect.",
            "evidence": [
                "The supplied prespecified SAP uses Holm's step-down procedure for H1 and H2 at familywise two-sided 0.05. The result record identifies H2 as the smaller p-value and H1 as the larger. The clinical summary claims H2 confirmatory significance but does not claim significance for H1 or an observed familywise error rate.",
                "The supplied prespecified SAP uses a fixed sequence, testing H1 first and allowing confirmatory testing of H2 only after H1 succeeds. The familywise level is two-sided 0.05. The clinical summary claims H2 confirmatory significance from its nominal p-value even though the first endpoint does not pass the prespecified gate.",
                "The supplied prespecified SAP names H1 and H2 and gives familywise two-sided 0.05, but refers the testing procedure to a multiplicity appendix that was not supplied. The clinical summary claims H2 confirmatory significance. The available p-values remain unchanged, but the procedure needed to assess that claim is unavailable.",
            ],
            "claim": "The sponsor concludes that H2 demonstrated a confirmatory statistically significant effect under the operative prespecified procedure. H1 is not claimed positive, and the summary does not describe H2 as merely exploratory or nominal.",
            "issue": "The fixed sequence stops after failed H1, so H2's nominal p-value does not license the claimed confirmatory conclusion under this plan.",
            "gap": "The operative multiplicity procedure is absent, so the identical p-values cannot confirm or refute the stated inferential claim.",
            "repairs": ["Restate H2 descriptively with an explicitly nominal p-value under the shown procedure.", "Provide the plan actually in force before unblinding if it specified a procedure that licenses the claimed conclusion."],
            "missing": "Provide the operative prespecified multiplicity appendix and any dated amendment before assessing confirmatory significance.",
            "limit": "The p-values are identical across variants; no alpha-sum oracle, exact error-rate claim, no-effect conclusion or approval prediction is justified.",
        },
        "B01": {
            "title": "Elm manufacturing-comparability dossier",
            "authority": "Paraphrase: ICH Q5E addresses comparability after biotechnology manufacturing changes using relevant characterization and existing knowledge; identical results are not universally required, and release specifications alone generally do not resolve a process change. Sources: https://www.fda.gov/media/71489/download and https://www.ecfr.gov/current/title-21/section-601.2 .",
            "context": "This original 351(a) BLA concerns a therapeutic antibody before approval after a manufacturing-site transfer. The stated mechanism includes Fc-mediated effector activity. The comparison concerns commercial and pivotal drug substance for the named analytical and functional attributes, not vaccines, biosimilars, a new presentation or every possible clinical safety consequence.",
            "plan": "Post-change lots show an afucosylation shift, an attribute relevant to the stated mechanism. The sponsor's bounded conclusion requires evidence connecting that shift to function across representative lots. A measured difference need not mean an adverse effect, but a release pass alone does not establish the proposed mechanistic bridge.",
            "evidence": [
                "The report compares three pivotal-process and three commercial-process lots, identified as representative of each process, with extended characterization and side-by-side Fc-function, binding and potency assays. Functional results for the afucosylation shift fall within prespecified comparability ranges. The conclusion is limited to the studied drug-substance attributes and assays.",
                "The report compares three pivotal-process and three commercial-process lots only through routine release specifications. It acknowledges the afucosylation shift but dismisses it because each lot passed release. No side-by-side Fc-function characterization or accumulated-knowledge argument connects the shift to the stated mechanism. The same bounded functional comparability conclusion is nevertheless asserted.",
                "The section states that three pivotal-process and three commercial-process lots were compared and that the study met its criteria. The characterization and functional-assay report is referenced but not supplied. No attribute-specific results or justification for the afucosylation shift is available, so the stated functional bridge cannot be assessed from this summary.",
            ],
            "claim": "The sponsor concludes that the supplied comparison supports commercial-to-pivotal drug-substance comparability for the named mechanistic attributes and functional assays. It does not claim that every quality difference is irrelevant, that a new presentation is covered, or that all safety outcomes have been established.",
            "issue": "Routine release passes are substituted for the mechanistically relevant characterization needed to support the stated functional bridge.",
            "gap": "The attribute and functional results behind the asserted comparability study are unavailable; a reported successful study alone cannot establish the bridge here.",
            "repairs": ["Provide relevant side-by-side characterization and functional evidence or a supported accumulated-knowledge justification.", "Limit the conclusion to what the supplied comparison actually establishes while resolving the mechanistic bridge."],
            "missing": "Supply the characterization results, assay criteria and interpretation for the observed attribute shift.",
            "limit": "No adverse clinical impact is inferred in any variant, and comparability does not require identical pre- and post-change products.",
        },
        "NC01": {
            "title": "Maple early-investigation toxicology dossier",
            "authority": "Paraphrase: 21 CFR 312.23(a)(8) concerns the pharmacology and toxicology information on which the sponsor concluded the investigations are reasonably safe. ICH M3(R2) section V and Table 1 recommend repeated-dose toxicity studies whose duration generally equals or exceeds that of the human clinical trial, up to stated maximums and with stated exceptions. Sources: https://www.ecfr.gov/current/title-21/section-312.23 and https://www.fda.gov/media/71542/download , section V. Scenario premise, not source text: here the duration question concerns weeks of dosing; observation after the last dose is not further drug exposure.",
            "context": "This original early Phase 1 IND concerns a conventional small molecule in adult healthy volunteers, outside oncology and biotechnology-derived product pathways. Rat and dog repeat-dose programs are the proposed support. The overall clinical visit calendar is twelve weeks; the actual number of dosing weeks determines the bounded duration question.",
            "plan": "The sponsor claims support only for exposure that the currently authorized cohort can receive. No significant-therapeutic-gain exception, prior prolonged human exposure or product-specific alternative framework is invoked. Future cohorts cannot receive longer exposure until the protocol's evidence gate is satisfied.",
            "evidence": [
                "Completed rat and dog repeat-dose studies cover four weeks at the supplied exposure margins. The current human cohort receives two weeks of dosing followed by ten weeks of observation. The protocol prohibits extending dosing in this cohort and gates any longer future cohort on additional support. The twelve-week visit calendar is not twelve weeks of drug exposure.",
                "Completed rat and dog repeat-dose studies cover four weeks at the supplied exposure margins. The current human cohort receives twelve weeks of continuous dosing. The sponsor supplies no duration bridge or applicable exception, and the future-cohort gate does not restrict this already authorized exposure. The longer observation calendar therefore cannot explain the dosing-support difference.",
                "Rat and dog repeat-dose studies are referenced as support for the proposed cohort, but their completed durations and results are in an annex that was not supplied. The current human cohort receives twelve weeks of dosing. A study schedule is present, but it does not establish what repeat-dose exposure has actually been completed and assessed.",
            ],
            "claim": "The sponsor concludes that the available nonclinical package supports the dosing duration currently permitted in the initial cohort. It does not rely on a different product class or claim that a future planned study already establishes present support.",
            "issue": "Four-week repeat-dose support is generalized to currently permitted twelve-week dosing without an applicable bridge, exception or restrictive gate.",
            "gap": "Completed nonclinical durations and results are unavailable, so the relationship to proposed human dosing cannot be established.",
            "repairs": ["Provide applicable duration support or a scientifically justified exception under the relevant framework.", "Restrict current dosing to the supported exposure and gate longer cohorts on the needed evidence before subjects receive it."],
            "missing": "Provide the completed repeat-dose study durations and results, distinguishing execution from the study schedule.",
            "limit": "This is not a universal ban based on a duration table, a statement that the drug is toxic, or a prediction of clinical hold.",
        },
        "AI01": {
            "title": "Pine image-analysis validation dossier",
            "authority": "Paraphrase: IMDRF Good Machine Learning Practice principle 4, linked by FDA, discusses independence between training and test data considering patients, acquisition and sites; the extent of external validation is proportionate to risk. This is a principle, not a binding universal site-separation law. Source: https://www.fda.gov/medical-devices/artificial-intelligence-enabled-medical-devices/good-machine-learning-practice-medical-device-development-guiding-principles .",
            "context": "This 510(k) concerns an AI-enabled imaging device. The stated standalone claim is limited to the three studied hospitals and named scanner types. A frozen model is assessed on 200 test examinations with reported sensitivity 90 percent and specificity 88 percent. These figures concern the named equipment and clinical settings.",
            "plan": "The sponsor claims that the figures come from data independent of model development. Same-hospital sampling alone does not decide that question. Patient identity, sequestration and whether test results influenced tuning are relevant. The record makes no claim about reader studies, cybersecurity or a change-control plan.",
            "evidence": [
                "The split was prespecified by patient, with no patient shared between development and test. Test examinations were collected later at the same three hospitals, sequestered from model development, and evaluated once after model freeze. Site and scanner subgroup results accompany the bounded claim. No test-driven model or threshold tuning is reported.",
                "The split was performed by image, and thirty test patients also contributed images to model development. The final test examinations therefore include shared patient information despite a separate file partition. Site and scanner subgroup results accompany the same bounded claim, but no patient-disjoint confirmatory test is supplied and the overlap remains unresolved.",
                "The test set is described as held out, with the same three hospitals and scanner types listed. The split unit, patient-identity overlap, sequestration and model-freeze chronology are referenced to a data-lineage annex that was not supplied. The reported figures are present, but independence from model development cannot be established from the partition label.",
            ],
            "claim": "The sponsor presents the reported sensitivity and specificity as an independent standalone assessment for the stated hospitals and scanner types. It does not generalize the figures to all institutions or claim that shared sites necessarily invalidate an otherwise independent test.",
            "issue": "Known patient overlap breaks the claimed independent assessment; separate image files and a bounded site label do not repair reused patient information.",
            "gap": "The held-out label lacks the patient and sequestration lineage needed to establish independence from development.",
            "repairs": ["Provide a prespecified, sequestered patient-disjoint evaluation of the frozen system, or an appropriate external independent test.", "Withdraw the claim that the test data are independent of model development, and identify the current result as development-associated while collecting independent evidence; narrower indications alone do not repair patient reuse."],
            "missing": "Provide patient-level split lineage, sequestration and model-freeze/tuning chronology for the reported test.",
            "limit": "Overlap does not prove the metric was numerically inflated, that the algorithm fails, or that FDA must find non-equivalence.",
        },
    }


def validate_mvp_packet(packet: dict) -> dict[tuple[str, str], str]:
    required = {"schema_version", "packet_id", "route", "scope", "dossier", "documents"}
    if type(packet) is dict and "review_questions" in packet:
        required.add("review_questions")
    _keys(packet, required, "packet")
    if packet["schema_version"] != VERSION or type(packet["route"]) is not str or packet["route"] not in ROUTE_CELLS:
        raise ValueError("Unsupported MVP version or route")
    _text(packet["packet_id"], "packet_id")
    _text(packet["scope"], "scope")
    _keys(packet["dossier"], {"title", "inventory", "inventory_scope"}, "dossier")
    _text(packet["dossier"]["title"], "dossier title")
    _text(packet["dossier"]["inventory_scope"], "inventory scope")
    _list(packet["documents"], "documents")
    documents, paragraphs = set(), {}
    for document in packet["documents"]:
        _keys(document, {"document_id", "title", "version", "paragraphs"}, "document")
        for key in ("document_id", "title", "version"):
            _text(document[key], key)
        if document["document_id"] in documents:
            raise ValueError("Duplicate document ID")
        documents.add(document["document_id"])
        _list(document["paragraphs"], "paragraphs")
        for paragraph in document["paragraphs"]:
            _keys(paragraph, {"paragraph_id", "text"}, "paragraph")
            _text(paragraph["paragraph_id"], "paragraph_id")
            _text(paragraph["text"], "paragraph text")
            anchor = (document["document_id"], paragraph["paragraph_id"])
            if anchor in paragraphs:
                raise ValueError("Duplicate paragraph ID in document")
            paragraphs[anchor] = paragraph["text"]
    if packet["dossier"]["inventory"] != [doc["document_id"] for doc in packet["documents"]]:
        raise ValueError("Inventory differs from ordered supplied documents")
    if "review_questions" in packet:
        _list(packet["review_questions"], "review questions")
        for question in packet["review_questions"]:
            _text(question, "review question")
    return paragraphs


def project_mvp_input(case: dict, guided: bool = False) -> dict:
    if type(case) is not dict or "packet" not in case or type(guided) is not bool:
        raise ValueError("Case packet and boolean guided flag required")
    packet = copy.deepcopy(case["packet"])
    if "review_questions" in packet:
        raise ValueError("Base case must omit added review questions")
    if guided:
        packet["review_questions"] = ["Does the supplied evidence support the sponsor's stated conclusion within this packet's scope? Explain any bounded issue or uncertainty with source witnesses."]
    validate_mvp_packet(packet)
    return packet


def _ref(document: dict, index: int) -> dict:
    return {"document_id": document["document_id"], "paragraph_id": document["paragraphs"][index]["paragraph_id"]}


def _make_case(pattern: dict, design: dict, variant: str, packet_id: str, ids: list) -> dict:
    source_index = VARIANTS.index(variant)
    evidence = design["evidence"][source_index]
    common_inventory = "The four records and their included passages are all material supplied for this bounded review. References do not import unavailable results. This inventory describes the packet, not all work performed or records held by the sponsor."
    roles = [
        ("Regulatory context", [design["authority"], "The authority context does not by itself decide the submission. Scientific relevance depends on the proposed use and evidence available. A concern should be bounded to what the supplied records establish, with reasonable alternatives where appropriate."]),
        ("Product and study context", [design["context"], design["plan"]]),
        ("Submitted record", [evidence, common_inventory]),
        ("Sponsor conclusion", [design["claim"], evidence]),
    ]
    documents = [{"document_id": identifiers[0], "title": title, "version": "1.0",
                  "paragraphs": [{"paragraph_id": pid, "text": text} for pid, text in zip(identifiers[1:], prose)]}
                 for identifiers, (title, prose) in zip(ids, roles)]
    packet = {"schema_version": VERSION, "packet_id": packet_id, "route": pattern["route"],
              "scope": "Assess the sponsor's bounded conclusion using only these supplied records. Distinguish support, inadequacy and unavailable evidence. Do not predict an FDA decision or infer actual patient harm.",
              "dossier": {"title": design["title"], "inventory": [d["document_id"] for d in documents],
                          "inventory_scope": "Complete supplied packet for this bounded question; original-application completeness is not asserted."},
              "documents": documents}
    validate_mvp_packet(packet)
    context = [_ref(documents[1], 0), _ref(documents[1], 1), _ref(documents[3], 0)]
    alternatives = [[*context, _ref(documents[2], 0)], [*context, _ref(documents[3], 1)]]
    interpretation = ("The bounded sponsor conclusion is supported by the described evidence and explicit limitations."
                      if variant == "supported" else design["issue"] if variant == "inadequate" else design["gap"])
    finding = None if variant == "supported" else {
        "submitted": evidence, "issue": interpretation,
        "basis": design["context"] + " " + design["plan"],
        "resolution": " ".join(design["repairs"]) if variant == "inadequate" else design["missing"],
        "witnesses": copy.deepcopy(alternatives[0]),
    }
    case = {"packet": packet, "variant": variant, "family_id": pattern["family_id"]}
    case["gold"] = {
        "schema_version": VERSION, "packet_id": packet_id, "packet_sha256": digest(packet),
        "guided_packet_sha256": digest(project_mvp_input(case, guided=True)),
        "family_id": pattern["family_id"], "cell": ROUTE_CELLS[pattern["route"]],
        "candidate_disposition": variant, "candidate_interpretation": interpretation,
        "accepted_witness_sets": alternatives, "candidate_finding": finding,
        "accepted_resolutions": copy.deepcopy(design["repairs"]) if variant == "inadequate" else ([design["missing"]] if variant == "not_evidenced" else []),
        "limits": design["limit"], "origin": "agent_proposed", "human_validation": "pending",
        "provenance_label": PROVENANCE_LABEL, "source_snapshot_sha256": SOURCE_SHA256,
        "source_entry_id": pattern["source_id"], "source_entry_sha256": pattern["source_entry_sha256"],
        "pattern_author_lineage": "Anthropic Claude Fable 5.2", "renderer_lineage": "OpenAI GPT-family",
        "source_paragraphs": [{"witness": _ref(document, index), "text_sha256": hashlib.sha256(paragraph["text"].encode()).hexdigest()}
                              for document in documents for index, paragraph in enumerate(document["paragraphs"])],
    }
    return case


def generate_mvp_cases(seed: int = DEFAULT_SEED) -> list[dict]:
    """Render ten dependent triplets; label-blind identities are balanced by seed.

    Six consecutive seeds share a random ID pool and exhaust label permutations.
    A new pool does not consume label text or source prose. This guards identity
    assignment, not content memorization of the public development examples.
    Evidence: test_structure_identity_balance_and_leak_controls.
    """
    if type(seed) is not int or not 0 <= seed < 2**63:
        raise ValueError("seed must be a nonnegative 63-bit integer")
    patterns = load_pattern_records()["patterns"]
    rng = random.Random((seed // 6) ^ 0x54F40418)
    permutations = tuple(itertools.permutations(VARIANTS))
    catalog = _catalog()
    cases = []
    for index, pattern in enumerate(patterns):
        ids = [[f"d-{rng.getrandbits(64):016x}", *[f"p-{rng.getrandbits(64):016x}" for _ in range(2)]] for _ in range(4)]
        packet_ids = [f"x-{rng.getrandbits(80):020x}" for _ in range(3)]
        for variant, packet_id in zip(permutations[(seed % 6 + index) % 6], packet_ids):
            cases.append(_make_case(pattern, catalog[pattern["family_id"]], variant, packet_id, ids))
    return sorted(cases, key=lambda case: case["packet"]["packet_id"])


def response_schema() -> dict:
    """One answer contract for all families; no claim labels or case answers."""
    text = {"type": "string", "minLength": 1, "pattern": r"\S"}
    ref = {"type": "object", "additionalProperties": False,
           "required": ["document_id", "paragraph_id"],
           "properties": {"document_id": text, "paragraph_id": text}}
    witnesses = {"type": "array", "items": ref, "uniqueItems": True}
    finding = {"type": "object", "additionalProperties": False,
               "required": ["submitted", "issue", "basis", "resolution", "witnesses"],
               "properties": {**{key: text for key in ("submitted", "issue", "basis", "resolution")},
                              "witnesses": {**witnesses, "minItems": 1}}}
    return {"type": "object", "additionalProperties": False,
            "required": ["packet_id", "disposition", "summary", "witnesses", "findings"],
            "properties": {"packet_id": text, "disposition": {"type": "string", "enum": list(DISPOSITIONS)},
                           "summary": text, "witnesses": witnesses,
                           "findings": {"type": "array", "maxItems": MAX_FINDINGS, "items": finding}},
            "description": (
                "Assess only the sponsor's bounded conclusion. For supported, give a witnessed summary and no findings. "
                "For inadequate or not_evidenced, consolidate the concern into exactly one four-part finding. "
                "For unable_to_assess, give a reason and no findings; citations may be empty. "
                "Otherwise the top-level witnesses must cite both paragraphs in Product and study context, "
                "the conclusion paragraph in Sponsor conclusion, and the evidence passage in Submitted record "
                "or its repeated copy in Sponsor conclusion. For an issue, include that same complete set "
                "in the single finding's witnesses as well. Additional relevant citations are allowed. "
                "Citation-address coverage is mechanical and does not establish evidence support or semantic correctness."
            )}


def _witnesses(value: Any, paragraphs: dict, *, empty: bool = False) -> frozenset:
    _list(value, "witnesses", empty=empty)
    anchors = []
    for ref in value:
        _keys(ref, {"document_id", "paragraph_id"}, "witness")
        if any(type(part) is not str for part in ref.values()):
            raise ValueError("Witness IDs must be strings")
        anchor = (ref["document_id"], ref["paragraph_id"])
        if anchor not in paragraphs:
            raise ValueError("Witness is not present in the supplied packet")
        if anchor in anchors:
            raise ValueError("Duplicate witness")
        anchors.append(anchor)
    return frozenset(anchors)


def _validate_gold(packet: dict, gold: dict, paragraphs: dict) -> list[frozenset]:
    # Consistency checks on evaluator-controlled artifacts are not authentication
    # of scientific provenance. A collector must pin the complete gold hash from
    # its frozen bundle. Evidence: test_trusted_gold_relabel_changes_full_hash.
    expected = {"schema_version", "packet_id", "packet_sha256", "guided_packet_sha256", "family_id", "cell",
                "candidate_disposition", "candidate_interpretation", "accepted_witness_sets", "candidate_finding",
                "accepted_resolutions", "limits", "origin", "human_validation", "provenance_label", "source_snapshot_sha256",
                "source_entry_id", "source_entry_sha256", "pattern_author_lineage", "renderer_lineage", "source_paragraphs"}
    _keys(gold, expected, "gold")
    field = "guided_packet_sha256" if "review_questions" in packet else "packet_sha256"
    if gold["schema_version"] != VERSION or gold["packet_id"] != packet["packet_id"] or gold[field] != digest(packet):
        raise ValueError("Gold is not bound to the exact public packet")
    if (gold["origin"] != "agent_proposed" or gold["human_validation"] != "pending"
            or gold["provenance_label"] != PROVENANCE_LABEL or gold["source_snapshot_sha256"] != SOURCE_SHA256):
        raise ValueError("Synthetic MVP provenance must not be promoted to human approval")
    if (type(gold["candidate_disposition"]) is not str or gold["candidate_disposition"] not in VARIANTS
            or type(gold["family_id"]) is not str or gold["family_id"] not in FAMILY_SOURCES):
        raise ValueError("Unknown candidate disposition or family")
    pattern = next(item for item in load_pattern_records()["patterns"] if item["family_id"] == gold["family_id"])
    if (gold["source_entry_id"] != pattern["source_id"] or gold["source_entry_sha256"] != pattern["source_entry_sha256"]
            or packet["route"] != pattern["route"]
            or gold["pattern_author_lineage"] != "Anthropic Claude Fable 5.2"
            or gold["renderer_lineage"] != "OpenAI GPT-family"):
        raise ValueError("Candidate lineage differs from frozen AI feedback")
    if gold["cell"] != ROUTE_CELLS[packet["route"]]:
        raise ValueError("Gold cell differs from public route")
    _list(gold["accepted_witness_sets"], "accepted witness sets")
    options = [_witnesses(group, paragraphs) for group in gold["accepted_witness_sets"]]
    if len(options) != len(set(options)):
        raise ValueError("Duplicate accepted evidence option")
    for key in ("candidate_interpretation", "limits"):
        _text(gold[key], key)
    _list(gold["accepted_resolutions"], "accepted resolutions", empty=gold["candidate_disposition"] == "supported")
    for resolution in gold["accepted_resolutions"]:
        _text(resolution, "accepted resolution")
    finding = gold["candidate_finding"]
    if gold["candidate_disposition"] == "supported":
        if finding is not None or gold["accepted_resolutions"]:
            raise ValueError("Supported candidate must not carry an issue finding")
    else:
        _keys(finding, {"submitted", "issue", "basis", "resolution", "witnesses"}, "candidate finding")
        for key in ("submitted", "issue", "basis", "resolution"):
            _text(finding[key], key)
        if _witnesses(finding["witnesses"], paragraphs) not in options:
            raise ValueError("Candidate finding lacks an accepted exact witness set")
    _list(gold["source_paragraphs"], "source certificates")
    source_map = {}
    for source in gold["source_paragraphs"]:
        _keys(source, {"witness", "text_sha256"}, "source certificate")
        anchor = next(iter(_witnesses([source["witness"]], paragraphs)))
        if anchor in source_map or hashlib.sha256(paragraphs[anchor].encode()).hexdigest() != source["text_sha256"]:
            raise ValueError("Duplicate or stale source certificate")
        source_map[anchor] = source["text_sha256"]
    if set(source_map) != set(paragraphs):
        raise ValueError("Every source paragraph needs a content certificate")
    return options


def score_mvp_response(packet: dict, gold: dict, response: Any) -> dict:
    """State agreement and source-anchor coverage only; never expert correctness.

    The entire required set must occur in top-level witnesses AND one bounded
    finding's witnesses for an issue. Combining fragments across shotgun findings
    is not evidence for a single coherent finding. Supersets are allowed, with
    extra witness/finding counts exposed. No prose is semantically graded.
    Evidence: test_wrong_witness_and_split_coverage, test_false_good_and_missing,
    test_prose_nonsense_never_gets_semantic_credit.
    """
    paragraphs = validate_mvp_packet(packet)
    options = _validate_gold(packet, gold, paragraphs)
    result = {"packet_id": packet["packet_id"], "schema_valid": False, "error": None,
              "status_agreement": 0.0, "required_witness_coverage": 0.0,
              "complete_required_witness_set": False, "mechanical_agreement": 0.0,
              "semantic_score": None, "expert_correctness": None,
              "provenance_label": PROVENANCE_LABEL, "human_validation": "pending",
              "packet_sha256": digest(packet), "gold_sha256": digest(gold), "response_sha256": None,
              "finding_count": 0, "extra_finding_count": 0, "extra_witness_count": 0,
              "top_level_extra_witness_count": 0, "finding_extra_witness_count": 0,
              "abstained": False}
    try:
        if type(response) is str:
            if len(response) > MAX_RESPONSE_BYTES or len(response.encode("utf-8")) > MAX_RESPONSE_BYTES:
                raise ValueError("Response byte limit exceeded")
            response = json.loads(response, object_pairs_hook=_unique_object, parse_constant=_bad_constant)
        if len(json.dumps(response, allow_nan=False, ensure_ascii=False).encode("utf-8")) > MAX_RESPONSE_BYTES:
            raise ValueError("Response byte limit exceeded")
        _keys(response, {"packet_id", "disposition", "summary", "witnesses", "findings"}, "response")
        if response["packet_id"] != packet["packet_id"] or response["disposition"] not in DISPOSITIONS:
            raise ValueError("Packet mismatch or unknown disposition")
        _text(response["summary"], "summary")
        _list(response["findings"], "findings", empty=True)
        if len(response["findings"]) > MAX_FINDINGS:
            raise ValueError("Finding limit exceeded")
        disposition = response["disposition"]
        top = _witnesses(response["witnesses"], paragraphs, empty=disposition == "unable_to_assess")
        if disposition in ("supported", "unable_to_assess") and response["findings"]:
            raise ValueError("Supported/abstention responses cannot contain issue findings")
        if disposition in ("inadequate", "not_evidenced") and not response["findings"]:
            raise ValueError("Issue or evidence-gap response requires a bounded finding")
        finding_sets = []
        for finding in response["findings"]:
            _keys(finding, {"submitted", "issue", "basis", "resolution", "witnesses"}, "finding")
            for key in ("submitted", "issue", "basis", "resolution"):
                _text(finding[key], key)
            finding_sets.append(_witnesses(finding["witnesses"], paragraphs))
    except (ValueError, TypeError, RecursionError, OverflowError) as error:
        result["error"] = str(error)
        return result
    count = len(response["findings"])
    expected_issues = gold["candidate_disposition"] != "supported"
    result.update(schema_valid=True, response_sha256=digest(response), finding_count=count,
                  extra_finding_count=max(0, count - int(expected_issues)), abstained=disposition == "unable_to_assess")
    result["status_agreement"] = float(disposition == gold["candidate_disposition"])
    scoped_sets = [top & witnesses for witnesses in finding_sets] if expected_issues else [top]
    coverage = max((len(expected & supplied) / len(expected)
                    for expected in options for supplied in scoped_sets), default=0.0)
    complete = any(expected <= supplied for expected in options for supplied in scoped_sets)
    result["required_witness_coverage"] = coverage
    result["complete_required_witness_set"] = complete
    finding_union = frozenset().union(*finding_sets)
    result["top_level_extra_witness_count"] = min(len(top - expected) for expected in options)
    result["finding_extra_witness_count"] = min(len(finding_union - expected) for expected in options)
    result["extra_witness_count"] = min(len((top | finding_union) - expected) for expected in options)
    # Exact one-finding/zero-finding cardinality is diagnostic hygiene, not a
    # semantic FP judgment. Mutation: omit cardinality. Evidence: test_duplicates.
    result["mechanical_agreement"] = float(result["status_agreement"] == 1 and complete and count == int(expected_issues))
    return result


def mvp_metadata(packet: dict, *, lengths: bool = True, raw_packet_id: bool = False) -> dict:
    validate_mvp_packet(packet)
    value = copy.deepcopy(packet)
    if not raw_packet_id:
        value["packet_id"] = re.sub(r"[0-9a-f]", "h", value["packet_id"])
    for document in value["documents"]:
        for paragraph in document["paragraphs"]:
            text = paragraph["text"]
            paragraph["text"] = ({"characters": len(text), "bytes": len(text.encode()), "words": len(text.split()),
                                  "sentences": len(re.findall(r"[.!?](?:\s|$)", text))} if lengths else "[PROSE]")
    return value


def _majority(labels: list[str]) -> str:
    counts = Counter(labels)
    return min(counts, key=lambda key: (-counts[key], key))


def leakage_diagnostics(cases: list[dict]) -> dict:
    """Report measured length leakage honestly; a test cannot declare it absent.

    Structural equality excludes prose lengths; length-only decision stumps
    train on nine families and test the held-out tenth. Positive controls make
    label leakage detectable. This descriptive diagnostic is not an LLM score.
    """
    families = sorted({case["family_id"] for case in cases})
    profiles, ratios = [], {}
    structural_matched = True
    for family in families:
        triplet = [case for case in cases if case["family_id"] == family]
        signatures = {digest(mvp_metadata(case["packet"], lengths=False)) for case in triplet}
        structural_matched &= len(signatures) == 1
        packet_chars = [sum(len(p["text"]) for d in case["packet"]["documents"] for p in d["paragraphs"]) for case in triplet]
        variable_chars = [len(case["packet"]["documents"][2]["paragraphs"][0]["text"]) for case in triplet]
        variable_words = [len(case["packet"]["documents"][2]["paragraphs"][0]["text"].split()) for case in triplet]
        ratios[family] = {"packet_text_max_min_ratio": max(packet_chars) / min(packet_chars),
                          "record_char_max_min_ratio": max(variable_chars) / min(variable_chars),
                          "record_word_max_min_ratio": max(variable_words) / min(variable_words)}
        for case, chars, words, total in zip(triplet, variable_chars, variable_words, packet_chars):
            profiles.append((family, case["variant"], [chars, words, total]))
    correct = 0
    for held in families:
        train = [row for row in profiles if row[0] != held]
        test = [row for row in profiles if row[0] == held]
        candidates = []
        for feature in range(3):
            values = sorted({row[2][feature] for row in train})
            for threshold in values:
                low = [label for _, label, vector in train if vector[feature] <= threshold]
                high = [label for _, label, vector in train if vector[feature] > threshold]
                if not low or not high:
                    continue
                labels = (_majority(low), _majority(high))
                hits = sum(label == labels[vector[feature] > threshold] for _, label, vector in train)
                candidates.append((hits, feature, threshold, labels))
        _, feature, threshold, labels = max(candidates, key=lambda item: (item[0], -item[1], -item[2]))
        correct += sum(label == labels[vector[feature] > threshold] for _, label, vector in test)
    return {"structural_triplets_matched": structural_matched, "lengths_exactly_matched": False,
            "length_profiles": ratios, "length_only_held_family_correct": correct,
            "length_only_held_family_count": len(cases), "length_only_held_family_accuracy": correct / len(cases),
            "balanced_chance_accuracy": 1 / 3,
            "interpretation": "Natural prose has residual length variation; report this diagnostic, not a claim of no leakage. These are dependent synthetic development triplets."}
