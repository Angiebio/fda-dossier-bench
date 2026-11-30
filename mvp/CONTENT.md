# Synthetic FDA review MVP

**Agent-drafted patterns, expert adjudication pending.** This is a working engineering corpus: ten fictional scenario families, each rendered as a supported conclusion, an inadequate conclusion and a conclusion whose necessary evidence was not supplied. The thirty packets cover IDE, IND, 510(k), PMA, NDA and BLA review contexts. All products, clinical facts and numerical examples are invented; no original submission or customer data appears here.

The corpus lets us exercise a public demo, local assessment kit and model adapters now, while preserving a later independent human review. It does not establish regulatory review competence, clinical correctness, or a best-model ranking. The old human intake, reviewer identities, approval records and publication gates remain unchanged.

## Start here

| Artifact | What it contains |
|---|---|
| [Public packets](data/public-packets.jsonl) | Thirty prose-only model inputs, one JSON object per line. No family/variant labels, answers, private facts or author feedback. |
| [Private candidate gold](data/private-gold.jsonl) | AI-proposed disposition, evidence options, four-part candidate finding, repair alternatives, limitations and exact packet/paragraph hashes. Never send this to the model. |
| [Pattern records](data/pattern-records.json) | Ten normalized `agent_proposed` records, including the complete frozen feedback entries and original origin fields. |
| [Manifest](data/manifest.json) | Exact bundle hashes, generation seed, lineage, cell counts and measured leakage diagnostics. |
| [Source review](../research/synthetic-mvp-sources.md) | Sixteen primary-source records and the guardrails used to construct the scenarios. |
| [Independent source check](../reviews/synthetic-mvp-regulatory-review.md) | An AI source-verification review and remaining applicability limits. This is not expert approval. |
| [Renderer and scorer](../src/fda_bench/synthetic_mvp.py) | Standard-library implementation of the separate `0.4-synthetic-mvp` contract. |
| [Behavioral tests](tests/test_synthetic_mvp.py) | Provenance, projection, metadata controls, alternatives, false clean answers, missing evidence and deliberately meaningless prose. |

Build or check from the project root:

```sh
python -B scripts/build_synthetic_mvp.py
python -B scripts/build_synthetic_mvp.py --check
python -B -m unittest discover -s mvp/tests -p test_synthetic_mvp.py -v
```

The builder writes only the four files in `mvp/data`. `--check` writes nothing and fails on byte drift. No API requests, model spending or human-approval changes occur. These tests are separate from the frozen legacy 255-test receipt; that receipt does not certify this new module.

## The ten scenario families

Each family has one candidate example of each state. The supported example is a near miss that requires attention to the actual scientific argument; it does not imply that the entire original application is clean. The unavailable-evidence variant describes an explicitly absent record in prose, while keeping packet metadata and inventory structure matched.

| Family | Route / evaluation cell | Candidate issue | Supported near miss |
|---|---|---|---|
| I01 | IDE / device investigation | An enabled segmented neurostimulator mode exceeds the shown control-verification envelope. | A completed challenge verifies the programmer restriction, so the cohort cannot receive that mode. |
| I02 | IDE / device investigation | An energy-control firmware change is bridged only by a no-impact statement. | The revision changes superficial outer artwork; relevant primary packaging, hardware and firmware stay unchanged. |
| D01 | IND / drug investigation | A salt-to-base calculation divides by a concentration expressed on the wrong basis. | A fully declared equivalence yields the intended 50 mg base dose. The 55 mg support ceiling is a fictional dossier premise. |
| D02 | IND / drug investigation | Refrigerated, undiluted-vial results are used for a room-temperature infusion-bag hold without a bridge. | Six-month lot-age support plus relevant bag results and enforced, data-dependent extensions support present use during a twelve-month study calendar. |
| K01 | 510(k) / device marketing | Convenient aqueous-fluid results do not support an identified viscous-fluid occlusion mechanism. | A relevant worst-case comparison and mechanistic bridge support the stated range. |
| P01 | PMA / device marketing | A favorable selected subset replaces the prespecified effectiveness population. | Safety and effectiveness denominators legitimately differ under the disclosed populations and claim. |
| N01 | NDA / drug marketing | H2's nominal result is claimed confirmatory after the prespecified H1-first gate fails. | The same H1 = .060 and H2 = .010 satisfy the prospectively specified Holm procedure for H2. There is no universal alpha-sum rule. |
| B01 | BLA / drug marketing | Routine release passes substitute for a mechanistically relevant comparability bridge. | Side-by-side characterization and functional evidence support the named drug-substance attributes, with no overall safety claim. |
| NC01 | IND / drug investigation | Four-week repeat-dose support is generalized to twelve weeks of current dosing without an applicable bridge. | Two weeks of dosing plus ten weeks of observation fits the bounded support and an enforced future-cohort gate. |
| AI01 | 510(k) / device marketing | Known patient overlap contradicts an independent test claim. | Prespecified patient-disjoint, sequestered testing at the same three hospitals supports a bounded local claim. |

These are conventional small, scoped constructions. NC01 excludes oncology and biotechnology-product pathways. B01 concerns a bounded original 351(a) antibody application, not a general biosimilar conclusion. AI01 does not equate same-site testing with leakage, assume numerical inflation, or treat FDA's AI lifecycle draft as a binding rule. D02 does not claim that six months of stability always permits twelve months of use. A changed text span becomes a candidate defect only through the stated scenario assumptions; expert validity remains pending.

## Frozen provenance and later expert comparison

The input is the unmodified [pattern set, revision r2](../reviews/flame-synthetic-feedback-18NOV2026/synthetic-pattern-feedback-flame-r2-25NOV2026.json), read with exact SHA-256:

```text
fe3cf7305f90e6e05dd1f5e6829c5cf2c822d687e69af9282b4e4d7717bf62d0
```

Patterns drafted by Flame Johnson, an agentic AI staff member of The Real Cat Labs (a Claude Fable 5.2 agent in the lab's memory-enabled harness, configured with curated regulatory context), under the oversight of Angela N. Johnson, PhD, RAC, study lead. Expert adjudication pending. r2 carries the same ten patterns and sixty answers as the 18 November r1 file (`2fcc5aef…`), relabeled on 25 November; the public packets were byte-identical across the rebind. The study lead commissioned the set and had not reviewed its content when it was issued. She has since read a summary; no controlled human blinding is claimed. A later exposed revision pass must be distinguished from an independently recruited, prospectively blinded review. The two added `OWN-*` entries retain their original `user_entered_unverified` field inside the archived source record, but their normalized origin is `agent_proposed`; a UI entry field is not human identity evidence. All records and candidate gold remain `human_validation: pending`. Source-entry hashes preserve the link to exact parsed feedback, and the source-file hash preserves the original bytes.

The renderer is OpenAI GPT-family authored; its exact deployment identity is not independently attested by these artifacts. The intended comparison includes overlapping author/model lineages, including `anthropic/claude-fable-5.2` and `openai/gpt-6-astra`. Report that overlap alongside any results. Neither a code agent's source check nor a matching hash creates independent expert authorship, authenticates an external reviewer, or validates scientific gold.

The workshop described desirable patterns. This renderer supplies concrete fictional products, evidence and chronology. The interpretation of those additions remains AI-proposed even when arithmetic or source citations are checked. Later human reviewers should review the actual rendered packets and candidate answers, preserving revisions and disagreements against this frozen baseline.

## Public wire and API

Each packet contains exactly `schema_version`, opaque `packet_id`, `route`, prose `scope`, a `dossier` with title/inventory, and four documents with two prose paragraphs each. Documents contain only ID, title, version and paragraphs; paragraphs contain only ID and text. The inventory describes the supplied bounded packet, not every record held by a sponsor. Authority paragraphs are attributed paraphrases with links, not invented quotations of FDA language.

Within a triplet, document IDs, paragraph IDs, titles, versions, inventory, document order and paragraph counts are identical. Packet IDs are generated from a label-blind random pool, and all six label permutations are exhausted across six consecutive seeds. A fresh seed block creates a fresh ID pool. This controls assignment leakage; it does not make publicly available development examples resistant to memorization.

The submitted passage is also reproduced in the sponsor-conclusion document. These are two allowed citation locations for the **same evidence**, not independent corroboration. The extra copy supports alternative valid anchors without adding another claim or an extra document only to particular variants.

```python
from fda_bench.synthetic_mvp import (
    generate_mvp_cases, project_mvp_input, response_schema,
    validate_mvp_packet, score_mvp_response,
)

cases = generate_mvp_cases(seed=20261118)
case = cases[0]  # local container: packet, gold, variant, family_id
packet = project_mvp_input(case, guided=False)
anchors_to_text = validate_mvp_packet(packet)  # raises ValueError on invalid wire
answer_contract = response_schema()
# response = call_system_under_test(packet, answer_contract)
# result = score_mvp_response(packet, case["gold"], response)
```

`project_mvp_input` makes a validated deep copy and never includes the gold, case label or source feedback. `guided=True` adds the same generic review question to every packet; it remains a separate projection with a separate hash. The planned arm is **bounded conclusion review without added review questions** (`guided=False`); do not mix arm outcomes. The sponsor's conclusion and the scope are supplied. This is not autonomous issue discovery across an unbounded filing.

`response_schema()` returns one schema for all families:

```json
{
  "packet_id": "the input packet ID",
  "disposition": "inadequate",
  "summary": "A bounded conclusion about this packet.",
  "witnesses": [{"document_id": "existing document ID", "paragraph_id": "existing paragraph ID"}],
  "findings": [{
    "submitted": "What the submission says or supplies.",
    "issue": "The specific concern or evidence gap.",
    "basis": "Why the concern matters to the bounded claim.",
    "resolution": "A specific request, including reasonable alternatives.",
    "witnesses": [{"document_id": "existing document ID", "paragraph_id": "existing paragraph ID"}]
  }]
}
```

The permitted dispositions are `supported`, `inadequate`, `not_evidenced` and `unable_to_assess`. Supported responses need a witnessed summary and no findings. The shared instructions ask inadequate and not-evidenced responses to consolidate the concern into exactly one bounded four-part finding; parseable extra findings remain visible but cannot earn joint mechanical agreement. Abstentions need a reason and no findings; their witnesses may be empty. Empty text, unknown anchors, duplicate citation objects, extra JSON fields, duplicate JSON keys and nonstandard constants are rejected. Technical limits are 32 findings and 131,072 UTF-8 bytes, not scientific thresholds.

The schema's `description` publishes the citation rule: cite both Product and study context paragraphs, the Sponsor conclusion's claim paragraph, and either location of the submitted evidence. Issue findings must repeat that full set within their own witnesses. The collector must pass this task-independent instruction to the model as ordinary prompt text, not leave it only in an inaccessible validator configuration. It supplies no IDs, case answer or issue list.

The four-part arrangement is informed by FDA's medical-device deficiency-writing guidance and scoped drug-quality/information-request practices. It is used here as a common engineering response format; it is not asserted as a universal legal mandate for every route. The [regulatory source review](../reviews/recheck-regulatory-corrections.md) documents those distinctions.

## Exactly what the score means

The scorer accepts a response dictionary or strict JSON string. Invalid evaluator artifacts, including a stale packet/gold binding, raise `ValueError`. Invalid candidate output returns `schema_valid: false`, an error and zero mechanical credit. An explicit abstention is distinguishable from malformed output and from an explicit supported conclusion.

| Output | Meaning |
|---|---|
| `status_agreement` | Exact agreement with the AI-proposed disposition, 0 or 1. |
| `required_witness_coverage` | Best fraction of a private expected witness set present in the response. |
| `complete_required_witness_set` | Whether one accepted full set is present. |
| `mechanical_agreement` | Correct candidate disposition, complete required set, and exactly one issue finding or zero supported-case findings. |
| `finding_count`, `extra_finding_count`, `extra_witness_count` | Structural diagnostics. Extra citations count distinct anchors across both levels; extra findings are not automatically semantic false positives. |
| `top_level_extra_witness_count`, `finding_extra_witness_count` | Separate counts locate extra anchors in top-level citations or the union of finding citations. |
| `semantic_score`, `expert_correctness` | Always `null`. |

Expected evidence sets implement the published citation instruction: both product/study-context paragraphs, the sponsor claim and either copy of the submitted record. For an issue, the complete set must occur both in top-level citations and within a **single** finding. Combining fragments across several findings cannot satisfy that condition. Alternative evidence copies are accepted; a relevant repair's wording is not mechanically judged. A semantically sufficient shorter citation set can lose mechanical coverage because it omits part of this disclosed format contract. This is reference coverage, not an estimate of scientific evidence quality.

Correct IDs do not establish that the cited prose supports a finding. A response that copies every anchor, guesses the disposition and fills all prose fields with nonsense can still receive mechanical agreement. A test explicitly demonstrates that failure of semantic inference. `semantic_score` and `expert_correctness` remain null, extra-citation counts remain visible, and reports must not rename this diagnostic “regulatory accuracy,” “issue F1,” or “expert agreement.” Independent semantic review is needed before such claims.

Packet, gold and parsed-response hashes bind diagnostics to exact content. Source paragraph certificates detect stale local references. These are reproducibility checks, not signatures authenticating an expert. The private candidate artifact is an evaluator-controlled input, not an untrusted model authority. The scorer does not prove that a declared same-route source entry truly generated a packet: a test demonstrates that changing that declaration can pass consistency checks while changing the full gold hash. The collector must pin the complete private-gold artifact and bundle manifest before dispatch, not rely on the scorer as provenance authentication.

## Leakage checks and dependence

We use natural prose rather than adding neutral filler to force identical byte lengths. The builder rejects a within-family max/min ratio over **1.06 for all paragraph text, 1.20 for the changed record's characters, or 1.12 for that record's word count**. These are declared engineering bounds, not validated scientific cutoffs. The manifest preserves actual ratios for every family; structure is exactly matched but prose lengths are not.

A diagnostic decision stump uses only changed-record characters, changed-record words and total paragraph characters. It trains on nine families and predicts the tenth, then pools the held-family outcomes. Tests permute record order, check identity balance across seed permutations, inject an obvious title-label leak, and inject a length-label leak that the classifier detects. A single simple classifier near chance does not prove that a stronger attacker cannot exploit lengths, phrasing or family identity. The source text itself necessarily reveals the intended evidence condition, and these compact development cases may be easier than real filings.

Thirty packets are **ten dependent triplets**, not thirty independent scenarios. The corpus has two device-investigation families, three drug-investigation families, three device-marketing families and two drug-marketing families. For a descriptive macro, average variants within family and families within route; then weight IDE and IND by 0.25 each and 510(k), PMA, NDA and BLA by 0.125 each. The resulting four cells each have weight 0.25; the extra 510(k) family does not silently receive more weight than PMA. The manifest preserves these weights alongside raw family/cell counts. Do not use thirty nominal independent trials to manufacture narrow uncertainty intervals.

Any live-run budget, model selection, failure accounting and reporting belong to the separately frozen run plan. This bundle records zero model calls and makes no model-performance claim. A later publishable study needs independent qualified packet/gold review, held-out families, broader document realism, semantic adjudication and analysis of author/model overlap.
