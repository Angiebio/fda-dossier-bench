# Synthetic MVP live-run preregistration

**22 November 2026 ET · prospective engineering study · agent-proposed answers.**
This records the authorized experiment before any paid collection. It is a
repository preregistration, not an external registry entry or qualified-human
approval. The exact finalized run plan, source hashes and dated dispatch receipts
establish what was frozen and when.

## Authorization and unchanged scientific boundary

Angela's 22 November instruction approves live collection using a smoke-first
rule, replacing the earlier requirement to prove Gemini's exact gateway mapping
before any request. That explicit instruction supersedes the older local
`live_blockers` policy for this development run. It does not approve a different
budget, confidential data, a credential without a finite provider-enforced
applicable budget, automatic retries or a human scientific release. No further discretionary approval is required for the
authorized, budgeted run once the credential and execution checks succeed.

The task remains bounded sponsor-conclusion review. All thirty packets and their
answers remain agent-proposed. The human intake, verified reviewer identities,
independence records and qualified-release gate are unchanged. Semantic and expert
correctness remain unscored; observed agreement with the provisional key is not
FDA competence or a prediction of agency action.

The existing corpus and scorer are held fixed:

| Artifact | SHA-256 |
|---|---|
| Public packets | `53ad0d1bd6d005bac7bf9bad2b9f04602b9b8b60d1587652dcff469a62ed7833` |
| Private candidate gold | `3f1fa0cbf5506cd075668d3756a2a4ff21bcb551e530ef73e0d1fde9244f1006` |
| Corpus manifest | `367668ab451eeb932d89e323ece62e3e06b7bd9dc587b8a9c058fe44502fb8d1` |
| Corpus/scorer module | `3f25490bb868e513b878eca4690559f9a8df5f7ee043755cb2360ff32528ce20` |

The frozen schema and ordinary-language review prompt also remain unchanged.
Refreshing quotes, changing job order, adding prospective cap classifications and
recording an author-overlap contrast are the execution amendments. Archive the
19 November plan and its source context before replacing it; do not rewrite its
history as if collection occurred under the old blocked plan.

## Allocation and sequence

The fixed roster is GPT-6 Astra, Claude Fable 5.2, Gemini 4 Carbon, DeepSeek V4 Pro
0813, Qwen4 Max and Kimi K3.1 Pro, using the exact model/provider pins in the new
run plan. Thirty packets comprise ten dependent family triplets: one supported,
one inadequate and one unavailable-evidence variant per family.

1. Run Gemini's echo and schema smoke first, then the two smoke checks for each
   other model in the frozen order. This is twelve smoke calls total.
2. End the smoke phase and persist a checkpoint showing compatibility, usage,
   accounting and configuration classification. An oversized CLI request-count
   limit must not silently cross this checkpoint into evaluation.
3. Revalidate settled smoke results on every resume. Only then collect the
   180 planned evaluation calls: all thirty packets for each of six models.
4. Reconcile identified receipts through billing GETs where necessary, preserve
   unresolved holds, and generate the report from ledger-bound saved results.

The schema smoke repeats the first public packet; its answer is excluded from
evaluation metrics. It supplies no additional independent scenario. Every
request uses the same **low effort, 4,096-token generation cap** request setting,
one candidate and one attempt. No prompt tuning, fallback provider, additional
judge, automatic continuation or paid retry is selected after seeing outcomes.
Smokes check transport and output compatibility; they do not validate scientific
answers or prove future cap enforcement.

## Token accounting and cap classification

Preserve the API's raw usage fields alongside normalized diagnostics. The selected
OpenRouter Chat usage contract reports `usage.completion_tokens` as total output,
including reasoning. When `completion_tokens_details.reasoning_tokens` is valid,
the visible-answer estimate is `completion_tokens - reasoning_tokens`. Do **not**
add reasoning to a completion count that already contains it. Native generation
counters are recorded separately; their possibly different accounting conventions
must not silently replace the documented Chat total or create a double count.
The [transport-source note](../research/LIVE-TRANSPORT-22NOV2026.md) records the
primary-source basis and its limits.

There are two prospective diagnostics:

- **Nominal exceedance:** combined generated tokens exceed 4,096.
- **Analytical-tolerance exceedance:** combined generated tokens exceed 4,106.

The ten-token allowance is a **common, prespecified analytical tolerance**. It is
informed by a documented Alibaba tolerance and applied uniformly for this pilot;
it is not a verified Gemini tolerance or a universal provider guarantee. Results
between 4,097 and 4,106 still visibly exceed the nominal requested cap. There is no
rounding, truncation or reinterpretation to erase that flag.

Each observed call is classified as within the analytical threshold, over it, or
unknown. A missing combined count, a negative/nonintegral/bool count, a reasoning
breakdown larger than total, or contradictory accounting cannot establish
within-threshold status. A missing optional reasoning breakdown may leave the
visible/reasoning split unknown while the documented combined count remains usable;
the implementation must state this distinction explicitly.

A model configuration is placed outside the bounded comparison if **any** of its
smoke or evaluation calls exceeds 4,106 or has unknown combined accounting.
Gemini receives that separate label when triggered; the same rule applies to
other models. A later evaluation breach updates the classification of the whole
configuration and is retained as a per-call flag. Do not remove only its difficult
or costly rows and score the remainder as if it were a comparable complete run.
A configuration is provisionally within threshold after successful smokes, and
only has a complete observed classification after all planned evaluations finish.
“Observed within threshold” does not mean a future hard cap is proven.

Keep two presentations: an all-model development table retaining every attempted
evaluation, and an explicitly labeled bounded-comparison view. A separately labeled
configuration may continue under the same requested settings while financial and
transport controls permit it. Scientific comparability and financial exposure are
different checks: a cap flag must not release an uncertain charge, and a known
bill must not disappear because its output is outside the comparison.

## Spending and collection failures

All project inference shares the original allowance: operational stop USD 45,
strictly below the user's USD 50 authorization. The earlier declared spend is
zero; verify the existing fixed ledger before starting, and never create a fresh
ledger to recover allowance. Refresh stale public endpoint quotes and recost all
192 requests plus the retained contingency before dispatch. The exact current
numbers belong in the final run plan, not in this prospective methods note.

Use only the credential path Angela supplies or an explicitly available session
credential. Before paid collection, inspect a finite direct key limit or a finite
applicable budget that the API defines as enforced for that key, including its
remaining amount and reset semantics. This initial read-only check precedes
creation of a new ledger; each subsequent paid request also checks available
headroom against its own reservation. Do not alter the shared
Kin key's limit or assume its unrelated usage is this project's spending. A local
ledger reservation does not make an unlimited shared key remotely capped.

Reserve before the sole inference POST. Unknown charges remain reserved; conflicting
or larger observed bills remain evidence and stop further dispatch. A metadata GET
may reconcile a previously identified generation without resubmitting it. If
identity, billing or financial-reservation limits fail, retain the result/incident
and stop rather than relabeling it as a harmless token-cap exception. A timeout is
not a zero-cost result. Reconciliation does not automatically clear a halt.

Malformed, abstaining, empty, truncated and failed responses remain visible. An
attempted operational failure can earn no mechanical success, but must not be
described as a demonstrated scientific wrong answer. Unattempted planned requests
are shown as missing, not fabricated failures or successes. No complete-run
aggregate is reported until the corresponding planned calls have been attempted;
partial tables show their coverage explicitly.

## Metrics and weighting

Preserve the existing scorer's separate diagnostics: schema validity, agreement
with the candidate disposition, required citation-address coverage, and joint
mechanical agreement. The joint measure is primary for this engineering pilot;
the components explain its failures. Semantic correctness and expert correctness
remain null. A guessed disposition plus meaningless prose with matching anchors
can pass the mechanical measure; existing tests explicitly demonstrate this.

For a complete model configuration, average the three variants within each
family, then average families within each route. Apply route weights:
IDE 0.25, IND 0.25, and 510(k), PMA, NDA and BLA 0.125 each. This preserves four
equally weighted product/stage cells despite unequal family counts. Show raw
counts and family/route rows alongside the weighted descriptive value. Ten
dependent families are not thirty independent samples. No significance tests,
capability ranks or narrow independent-packet confidence intervals are planned.

## Prespecified author-overlap sensitivity analysis

The fixed overlap group is **Claude Fable 5.2 and GPT-6 Astra**. Flame reports the
former as its pattern-author model. TV-4's rendering/scoring lineage is OpenAI
GPT-family; exact Astra authorship is not independently attested. The fixed
comparison group is **Gemini 4 Carbon, DeepSeek V4 Pro 0813, Qwen4 Max and Kimi K3.1
Pro**. This grouping is prospective and cannot change to favor the observed result.

For each packet, calculate the mean joint mechanical success of the two overlap
models minus the mean success of the other four. Average these paired differences
within family and route using the same weights above. Equivalently, subtract the
mean of the four route-weighted model values from the mean of the two overlap
values. Report both group means, the signed difference, all individual model
values and the ten family-level differences. Also report the scorer components
descriptively, without selecting the largest contrast as the headline.

The fixed two-versus-four contrast is available only for complete six-model
coverage of the planned evaluation set. If a model is missing, leave that full
contrast pending; do not silently turn it into two versus three. The all-model
requested-setting contrast remains visible if a configuration is separately
labeled for cap/accounting reasons, with that limitation attached. A bounded
two-versus-four contrast is reported only if all six configurations meet that
view's eligibility rule. Otherwise mark it unavailable and retain the individual
eligible configuration summaries.

This is an **exploratory author-overlap sensitivity analysis**. A positive
difference is compatible with possible self-preference or shared authoring
conventions, but also with model ability, instruction fit, output-format behavior,
training overlap, resource differences and the provisional answer key. The design
cannot separate those mechanisms. It is neither evidence of superior regulatory
capability nor a causal self-preference estimate. A null or negative difference
does not establish that author overlap is harmless. Independent expert-derived
patterns and a separately designed author-by-evaluator experiment are later work.

## Reporting and deviations

The final artifact must identify exact model/provider versions, prompt and plan
hashes, requested settings, observed token status, costs, coverage and author
overlap. Preserve visible candidate responses and their evidence addresses next
to the proposed answer. Illustrative failures are labeled mechanical failures,
not clinical severity judgments. All results remain available so examples do not
replace the complete table.

Any necessary repair after paid outcomes creates a dated deviation record with
the original evidence preserved. Do not revise the answer key, replace a provider,
change a resource setting, drop a failed case or tune a prompt and then present
the replacement as the same frozen experiment. No training or public deployment
is authorized or claimed by this run.

## 25 November 2026 pre-collection amendment: source rebind

Recorded before any request was sent (no runtime directory or ledger existed). The
pattern source moved from r1 (`2fcc5aefcb93d76ef51e7b1e547944399e0cf0a55a7a430a0487a8b30bbe5619`)
to r2 (`fe3cf7305f90e6e05dd1f5e6829c5cf2c822d687e69af9282b4e4d7717bf62d0`). r2 changes
attribution wording only: the reviewer name, the first line of each entry's notes, two
pattern titles and timestamps. Every pattern id, route, origin, decision and answer is
identical.

Effects, each checked: `mvp/data/public-packets.jsonl` is byte-identical
(`53ad0d1bd6d005bac7bf9bad2b9f04602b9b8b60d1587652dcff469a62ed7833`); private gold changed
only in `provenance_label`, `source_snapshot_sha256` and `source_entry_sha256`; all 192
planned jobs, the system prompt and the response schema are unchanged. The new private
gold is `9e992d78e5a3d440aa6465f09c4d33708c46c21b497abad246d8d155151b15e5` The plan is regenerated after this
amendment is written, because the plan binds this document's own hash; its hash is
recorded in STATUS.md. The superseded plan is preserved at
`archives/run-plan-22NOV2026.json`.

Wording in this document is read through the phrase map in
`reviews/FLAME-ATTRIBUTION-REQUEST-25NOV2026.md`: where it says "Flame reports" the former
as its pattern-author model, read "drafting model: Claude Fable 5.2, as recorded by the
drafting agent". The fixed overlap group (Claude Fable 5.2 and GPT-6 Astra), the
comparison group, the analysis and every threshold are unchanged.

## 26 November 2026 pre-collection amendment: answer-key quality gate and corpus repairs

Recorded before any request was sent; no collection ledger existed. At the study lead's
request, the agent-drafted answer key went through a quality gate that does not depend on
her time (`quality/QUALITY-GATE-PROTOCOL-25NOV2026.md`, deviations 1 to 3). The gate:

- fetched and hashed 19 primary sources;
- checked ten dispositions with code;
- had three model families outside the evaluation (xAI, Mistral, Z.ai) review every case
  blind, then audit the key with ten planted errors, which a MiniMax judge scored for
  identification;
- cross-examined every objection.

**Outcome.** Under the frozen rules the gate failed G1 after round 2 (one paraphrase, K01,
still upheld). After one disclosed post-hoc paraphrase repair (deviation 3) it passed all
four gates.

- 20 cases repaired and 10 confirmed with objections rejected, none contested.
- 29 of 30 cases unanimous in blind review.
- 8 of 10 planted errors caught.
- 0 of 30 panel votes disputed a code-verified disposition.

Summary: `quality/results/panel-summary-final.json` (`298ede92c9118f730403b23f19a688d40fe27bfa359f39e491f870a6831c2003`).

**What changed in the corpus:**
- 22 public packets: seven regulatory paraphrases rewritten to keep each source's own
  modality, and three packet clarifications (B01, I01, P01).
- The answer key changed for those packets, plus B01's shared `limits` line (which
  contradicted the supported entry) and one AI01 accepted remedy.
- Packet ids, dispositions, triplet structure, the system prompt and the response schema are
  unchanged.

The new public packets are `7cd3bfc4819912f13805186c6b80cd3bf7ba0c0094279f3c9be44912ea7acad4` and the new private gold is `f5f5980a1f4a907c5de4e182a034a3733f7dd8b3b6acb72479934a75e058a938`.

**Quotes.** The endpoint quotes were refreshed on 26 Nov (`mvp/catalog/receipt.json`,
`3882a793cf1ef168c931d4f5347870652cc6f09482e5478ce01e23d520fa7874`). The 22 Nov catalog is preserved in `archives/catalog-22NOV2026/`. Reservations are
now USD 38.747079125 plus the USD 6 holdback, under the unchanged USD 45 stop. The superseded
plan of 25 Nov is `archives/run-plan-25NOV2026.json`.

**Authorization.** The study lead raised the project authorization to strictly below USD 90
total on 25 Nov 2026. This run's USD 45 stop and every threshold, group and analysis rule
above are unchanged. The plan is regenerated after this amendment because it binds this
document's hash.

**Lineage.** The repairs were written by the operator (Claude Opus 5.5) and ratified by the
panel. Anthropic lineage therefore touches the repaired entries, as well as the original
drafting (Claude Fable 5.2). The fixed overlap group already contains the Anthropic
candidate, so the preregistered author-overlap contrast covers it.

## 30 November 2026 pre-collection amendment: run 2 after incident 1

**What happened in run 1.** Run 1 (plan `7d169ccc2858ed5e6470e62da6332ef9bf5ea2bebe41a1d7f03e760472b283e5`,
preserved as `archives/run-plan-26NOV2026-run1.json`) halted at its first request. The Gemini
echo smoke got HTTP 404 and no response was received, so no outcome of any kind was observed.
The collector retained the request's USD 0.087 reservation and halted the ledger permanently,
as designed. Diagnostics showed a transient refusal; the provider-side key counter attributes
at most USD 0.000324 to it. Full record: `mvp/RUN-INCIDENT-01-26NOV2026.md`.

**Decision.** The study lead authorized a restart on 30 November 2026.

**What run 2 keeps and changes.** Run 2 uses the same run id, roster, pins, request
settings, smoke order, analysis rules and thresholds. Its ledger is a fresh one in a separate
local directory. Run 1's halted ledger is preserved untouched, and its hold counts toward
project spend. This departs from the plan's "same persistent project ledger, no reset"
wording, and it is recorded here as that departure.

**Quotes.** The 26 November quotes are past their 24-hour window, so the endpoint quotes are
refreshed (the 26 November catalog is kept in `archives/catalog-26NOV2026/`) and the plan is
regenerated. Every model-facing request body must be byte-identical to run 1's plan. If any is
not, run 2 does not start.

**Exposure.** Run 2 stop USD 45 + run 1 hold USD 0.087 + panel cap USD 40 = USD 85.09, which
is below the authorization of strictly below USD 90.

Every report shows run 1's halt beside run 2's results.

## 30 November 2026 pre-collection amendment: run 3 after a collector fix

Run 2 (plan `a00978c146ace93b2c44f04f69be7df37bbd6db447d77799049fce50dd1f3475`, preserved as
`archives/run-plan-30NOV2026-run2.json`) halted exactly as run 1 had. The root cause is in the
collector, not the model or the provider: the billing lookup after a successful POST allowed
only about four seconds for OpenRouter's generation record. Both runs' Gemini echo smokes in
fact succeeded and passed (USD 0.000324 each). The 25 November reading of incident 1 as a
transient refusal was wrong and is corrected in `mvp/RUN-INCIDENT-01-26NOV2026.md`.

**The fix.** The billing lookup gets about two minutes of GET-only retries. That is the only
change; the collector still halts on a bill that never arrives. Run 3 uses a fresh ledger. Its
request ids, order and bodies must be byte-identical to runs 1 and 2, its quotes are the
30 November snapshot, and every analysis rule is unchanged.

**Smokes from runs 1 and 2.** They returned before any evaluation request was sent, and their
outputs are kept in their own ledgers, not in run 3's.

**Exposure.** Run 3 stop USD 45 + earlier holds (run 1 USD 0.087, run 2 settled USD 0.000324) +
panel cap USD 40 = USD 85.09, which is below the authorization of strictly below USD 90.

## 30 November 2026 pre-collection amendment: run 4 after a second collector fix

Run 3 (plan `4a7db75412b3364c1904be5ef3db7417311823f0f348c600289f4179cb9e80a5`, preserved as
`archives/run-plan-30NOV2026-run3.json`) halted after 12 smokes and 11 evaluations because
OpenRouter kept no `/generation` record for one successful call. The collector now falls back
to that response's own usage cost, marked as such, when the record is missing after the full
window. It is otherwise unchanged. Details: `mvp/RUN-INCIDENT-01-26NOV2026.md`.

**What run 4 uses.** A fresh ledger and the same 30 November quotes, with request ids, order
and bodies byte-identical to runs 1 to 3. Run 3's 23 completed calls stay in its own record;
no observation from runs 1 to 3 enters run 4's results.

**What the report adds.** It states how many run 4 bills came from the inline fallback, and it
compares run 4's settled total with the key's provider-side usage over the same window.

**Exposure.** Run 4 stop USD 45 + runs 1 to 3 (USD 0.087 held, USD 0.000324 and USD 0.513 committed)
+ panel cap USD 40 = USD 85.6, which is below the authorization of strictly below USD 90.

