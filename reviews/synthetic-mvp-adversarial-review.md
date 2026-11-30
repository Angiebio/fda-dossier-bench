# Synthetic MVP adversarial design review

18 November 2026. AI review by the delegated adversarial reviewer; not human
domain validation, independent qualified gold review, or an observed model run.
This checkpoint reviews the supplied Flame export and the intended development
path. A new collector and synthetic packet implementation were not yet available
at this checkpoint; acceptance below is conditional on their actual behavior.

## Disposition

Proceed with a bounded **synthetic development run** under the user's explicit
authorization to use Flame's stand-in now and obtain human input later. That
authorization changes the development workflow; it does not supply human
authorship, identity verification, gold approval, or scientific validity.
Keep the existing human-approved release gate and its empty approval records.
Use a separate manifest/output type for this run so a successful collector cannot
accidentally produce an approved benchmark release.

The defensible result is a reproducible engineering observation: whether each
configured system produced parseable, evidence-addressed responses and agreed
with a disclosed provisional synthetic key on these packets. It is not a
regulatory competence ranking, a prediction of FDA action, or a publication-ready
validated benchmark. Do not describe citation existence as evidence support.

## Freeze and provenance

The reviewed input is [Flame's workshop export](flame-synthetic-feedback-18NOV2026/synthetic-pattern-feedback-flame-18NOV2026.json),
SHA-256 `2fcc5aefcb93d76ef51e7b1e547944399e0cf0a55a7a430a0487a8b30bbe5619`.
Its ten entries are agent proposals. The two `OWN-` entries retain the workshop's
literal `user_entered_unverified` origin; a separate normalization/lineage record
must identify their actual AI authorship. Preserve the original export unchanged.
`ready_for_drafting` expresses drafting intent only.

Record source export hash, exact source entry ID, transformations, renderer/model
lineage, packet/gold hashes, assumptions, and source-review dispositions for each
family. Separate source-backed statements from synthetic engineering assumptions
and invented numbers. Source links and matching hashes do not establish that the
proposed interpretation is true. Do not promote an AI review disposition to
qualified expert approval.

Flame identifies its authoring lineage as Claude Fable 5.2. GPT-family rendering
adds another authoring lineage. Both overlap candidates. This is correlated
authoring/evaluation, even when separate sessions or agents are used. All result
rows should disclose author overlap and provisional gold; removing the authoring
models from a comparison would not retrospectively validate the remaining key.
Do not tune prompts, keys, or families after seeing candidate outcomes and then
present the repeated run as held-out evaluation. Freeze a new version and retain
the original failures when a repair is necessary.

The handoff's statements that Angela had not read its answers describe the
handoff's asserted history. The user has since read a summary. Record that known
exposure. A fresh workshop page does not restore blinding. Later human work can
be an explicitly exposed revision pass; a separately recruited, unexposed expert
could provide a prospectively blinded pass if exposure is actually controlled.

## Recommended limited run and claims

Start with one frozen, uncued evidence-review arm: ten families, three variants
per family, six systems = 180 evaluation requests. Reserve up to two separately
labeled smoke requests per system = 12 additional requests, 192 total maximum
for this initial plan. This is a recommendation, not an assertion of an executed
or already priced plan. Do not silently add the historical guided arm, attack
arm, repeats, judges, or authoring calls. If additional arms are selected, price
them and freeze the revised count identity before submission.

Two smoke calls per system are compatibility checks, not repeatability estimates.
Use them to verify response parsing and the observed provider/model, resource
caps, accounting, and uncertainty path before committing the evaluation arm.
An unverified provider/parameter contract blocks that system's paid evaluation;
failure does not authorize a fallback provider or a different reasoning budget.

The actual proposed route counts are IDE 2, IND 3, 510(k) 2, PMA 1, NDA 1, BLA 1.
There are ten family clusters and thirty dependent variants, not thirty
independent scenarios. Additional rows or numeric substitutions do not increase
the independent author/source count. Show family and route results first. If a
single descriptive aggregate is needed, average families within each route and
apply route weights .25, .25, .125, .125, .125, .125; this preserves the intended
four equally weighted investigation/marketing by device/drug cells. A raw
microaverage or equal six-route average changes the estimand. Single-family
marketing routes do not support useful route-level uncertainty estimates.
Avoid significance tests, rank declarations, and synthetic-to-real inference.

All figures must identify the actual resource settings, including **low effort,
4,096-token generation cap** if those are the frozen and observed settings.
Identical labels across providers do not imply identical computation. Report
unsupported or ignored settings as incompatibilities, not resource parity.

## Public wire and mechanical scoring acceptance

1. Construct the model-facing request by a strict allowlisted projection.
   Permit synthetic dossier prose and task-independent response instructions;
   exclude gold, expected state, private facts, mutation receipts, source feedback,
   author notes, source entry IDs, revealing family titles, and approval metadata.
   Assert the exact serialized body, not merely an intermediate Python object.
2. Allocate opaque packet identifiers independently of state and family. Preserve
   comparable document inventories, titles, ordering, and length profiles within
   triplets. Run label-blind metadata checks with positive controls. This detects
   specified channels, not all lexical or semantic shortcuts. Near-miss language
   must not become a stable synonym for the answer label.
3. Treat input prose as data. No model-triggered tools, URLs, file reads, code
   execution, or additional calls. Credentials belong only in the transport
   header and never in packet text, log records, exception dumps, or response
   artifacts. A prompt instruction alone is not a network isolation boundary.
4. Reject duplicate JSON keys, nonfinite numbers, bool-as-number confusions,
   duplicate finding identifiers, excessive findings, unknown states, malformed
   citations, and oversized responses. Empty/abstaining/truncated responses must
   remain observable outcomes and cannot receive a clean-case success by default.
5. Define mechanical metrics literally: schema compliance, citation-address
   existence, provisional state agreement, and any exact private anchor match.
   Report them separately. A real paragraph ID can cite irrelevant prose; a
   copied quote can fail to justify the finding; a correct state can be guessed.
   No semantic correctness, calibrated severity, justified resolution, legal
   action, recall/F1 against exhaustive truth, or grounded reasoning score may
   be inferred from these checks.
6. Do not reward multiple contradictory guesses or duplicate findings. Matching
   must be one-to-one. Unknown/unmatched findings remain unadjudicated where gold
   covers only seeded issues. Keep semantic metrics null rather than substituting
   mechanical values. Preserve raw candidate output alongside parser outcomes.

The original packets are already public examples. These synthetic development
cases should not later be relabeled a sealed test set. Future expert-derived
evaluation needs separate source/template families and recorded exposure.

## Collector and spending acceptance

The shared operational cap is USD 45; authorization is strictly below USD 50.
Prior project inference spend is declared zero. All new smoke, evaluation,
authoring, judging, repair, and uncertainty exposures count against the same
durable local ledger. No fresh ledger may reset the project allowance. The old
348-call budget is a different design and is not an estimate for this run.

Before paid dispatch, refresh public metadata, retain quote timestamp/source
hashes, verify exact model and provider pins, and calculate the complete chosen
request manifest. Use conservative billed input and total generated-token bounds
including reasoning; do not assume visible response tokens bound paid generation.
Account for request fees and applicable price tiers. Reject unsupported pricing
dimensions rather than interpreting them as zero. Cached or batch discounts are
not available by assumption. Retain a positive contingency within the USD 45 cap.

Bind the exact request bytes, model/provider, quote hash, caps, and synthetic data
classification before reserving. Commit `begin_submission` before the one POST.
Disable automatic POST retries, redirects, streaming recovery, and fallback
routing. A timeout, disconnect, malformed response, partial body, or post-dispatch
crash leaves its reservation unresolved across restart. A response rejection is
not evidence that no charge occurred. Stop on a transport/accounting ambiguity
until the unresolved state is recorded; never conceal it with a successful retry.

The response's provider/model identity and billing record must come from the
trusted transport/accounting channel, not the model's generated JSON. Validate
that the HTTP body's generation ID and any subsequent billing lookup identify
the same request. Bound response bytes and JSON parsing, reject ambiguous receipt
fields, and preserve receipt hashes. Release unused reservation only after
verified terminal accounting. Higher observed charges must remain recorded even
when inconsistent with item totals and must halt new allocation.

The ledger cannot prevent a provider from overbilling a reservation or another
process from spending the key elsewhere. Therefore describe this as a local
dispatch/exposure guard, not an absolute remote-spend guarantee. Do not change
account-wide key limits or disclose credentials. Keep the database on a stable
local non-synced path and preserve its identity for the project lifetime.

Required mocked failure tests include: failure before dispatch versus after it;
timeout after remote acceptance; restart with unresolved reservation; changed
serialized body/price/provider; duplicate response IDs; mismatched generation
lookup; missing/false/NaN/negative cost or token counts; over-cap plan; and a
larger observed charge followed by a lower conflicting receipt. Real smoke calls
then verify only the actual supported transport behavior, not scientific truth.

## Review status and next checkpoint

No inference calls, API credentials, network collector execution, or new mutation
replay were used in this review. Domain-source corrections are assigned to a
separate AI reviewer; their findings must be incorporated with source locators
and unresolved assumptions, without calling that human validation.

Before execution, review the actual new packet/scorer and collector interfaces,
their independently selected failure tests, refreshed cost manifest, and exact
public wire. Keep historical 107-mutant receipts as historical evidence of their
frozen source versions. New code requires its own dated tests and review; it
does not inherit the earlier mutation result.

## Implemented corpus checkpoint

Reviewed `src/fda_bench/synthetic_mvp.py`, its builder, `mvp/CONTENT.md`, and the
initial MVP tests after implementation. Independently ran the focused suite:
**27 tests passed**. No historical mutation tests were rerun. The scorer does
keep semantic/expert metrics null; exact packet hashes, full paragraph
certificates, strict public fields, explicit abstention and duplicate-citation
rejection protect their stated mechanical contracts. Deliberately meaningless
prose can receive mechanical agreement, and the implementation tests disclose
this rather than presenting it as semantic success.

Concrete findings sent to the implementation owner before freezing:

| Finding | Acceptance criterion / disposition at this checkpoint |
|---|---|
| Four-anchor requirement is private, while the initial response schema only requests witnesses. A semantically sufficient shorter citation set loses mechanical agreement for an undisclosed representation requirement. | Publish the task-independent requirement for both product/study-context paragraphs, sponsor conclusion and either submitted-record copy, at top level and within the single issue finding. Pending owner update. |
| `guided=False` still scopes a single named sponsor conclusion and the key expects zero or one finding. | Describe this as bounded conclusion review without the added generic question; do not equate it to autonomous uncued issue discovery. Pending wording update. |
| `CONTENT.md` repeats that Angela did not read the feedback as a current assertion. | Attribute the original handoff assertion and record known subsequent summary exposure. Pending wording update. |
| `extra_witness_count` ignores finding-only extras. An independent probe added four extra anchors only inside the finding and returned count zero with mechanical agreement one. | Name the metric as top-level-only or separately expose finding extras; do not claim semantic false positives. Pending owner update. |
| New manifest specifies equal cell weights but not within-cell route weighting. Averaging the three device-marketing families gives different route weights from the historical protocol. | Freeze an explicit hierarchy; recommended equal marketing-route weights, then average families within routes. Parent notified. |

A second independent probe changed an I01 gold record's family/source-entry
identity and source-entry hash to the real I02 metadata, leaving the I01 packet
unchanged. The scorer accepted it. This is a **trusted evaluator input boundary**,
not a candidate response bypass: the validator checks consistent metadata and
packet certificates, not authorship of the prose. The live collector must pin
the complete frozen private-gold artifact and bundle hashes before scoring.
The response cannot supply or replace its own gold. Parent and owner notified;
do not market the local metadata checks as full lineage authentication.

### Narrow recheck: corpus findings closed

Independently reran the repaired focused suite: **28 tests passed**; the builder's
read-only `--check` verified all four bundle artifacts. All five corpus findings
above are addressed: the public schema description now states citation roles and
zero/one-finding cardinality, the arm and exposure wording are corrected, extra
citations are counted across both levels with separate diagnostics, and the
manifest specifies averaging variants within families, families within routes,
then the explicit historical route weights.

The new regression demonstrates the trusted-gold relabel boundary and the changed
complete gold hash. Public packet SHA-256 remains
`53ad0d1bd6d005bac7bf9bad2b9f04602b9b8b60d1587652dcff469a62ed7833`;
private gold SHA-256 is
`3f1fa0cbf5506cd075668d3756a2a4ff21bcb551e530ef73e0d1fde9244f1006`.
The updated manifest SHA-256 is
`367668ab451eeb932d89e323ece62e3e06b7bd9dc587b8a9c058fe44502fb8d1`.

Closure is limited to this corpus/scorer checkpoint. The live collector must
still demonstrate that it actually sends the published instructions as prompt
text, pins the complete bundle/gold, and satisfies the reservation, transport,
and accounting conditions above. This recheck does not authorize new semantic
claims or substitute for the separate collector review. No paid calls occurred.

## Prospective collector resource review

Checked primary OpenRouter documentation on 18 November 2026 before reviewing
the proposed 180 evaluation plus 12 smoke request plan. The current reasoning
documentation treats reasoning as billed output and describes a shared reasoning
plus visible-output budget for most providers. It also specifies an Anthropic
reasoning minimum of 1,024 tokens and requires a larger total generation cap.
Consequently, a universal 1,024-token smoke with reasoning enabled can be invalid
or leave no visible answer. Use a compatible, separately priced smoke envelope;
2,048 total tokens is a reasonable proposed envelope to verify against the actual
endpoint. See [OpenRouter reasoning-token documentation](https://openrouter.ai/docs/guides/best-practices/reasoning-tokens).

A smoke can falsify assumptions or expose incompatible parameters; two successes
cannot prove future cap enforcement. Prefer a documented combined-generation
contract, conservative positive reserve margin, and sequential smoke checks. A
two-times output reserve is an accounting contingency, not evidence that unknown
reasoning is bounded by that multiplier. If no defensible total billed-generation
bound exists for a pinned endpoint, do not use an arbitrary multiplier to claim
the planned cap is assured. Resolve that endpoint or revise scope before its
evaluation calls. Keep the actual requested cap distinct from its larger dollar
reservation. All commitments and held allowances must fit the same USD 45 cap.

The proposed serialized UTF-8 request byte count plus 2,048 overhead is a
conservative planning allowance for these text-only inputs, not a universal
tokenizer/server-template theorem. Compare observed billed native input against
the allowance and halt on a breach. Include the full prompt/schema text in the
serialized identity and price calculation; forbid server-side tools, media,
retrieval plugins, and hidden context expansion in this run.

Synchronous routing supports `provider.only`, `allow_fallbacks`, and
`require_parameters`; explicitly set them rather than relying on defaults.
Base-provider matching can include endpoint variants, so freeze an exact slug
where that distinction affects pricing or configuration. A returned display name
does not independently attest the specific endpoint variant. See [provider
routing](https://openrouter.ai/docs/guides/routing/provider-selection).

The generation lookup provides generation ID, model, provider name, native token
counts and total cost. Match the lookup's ID to the actual POST response; validate
its other identities and preserve the larger observed cost when records disagree.
An unavailable lookup leaves the reservation unresolved. A separately specified,
finite retry of this read-only lookup can reconcile accounting without repeating
the inference POST. See [generation metadata](https://openrouter.ai/docs/api/api-reference/generations/get-request-&-usage-metadata-for-a-generation).

This is prospective design advice. The HTTP collector implementation and actual
endpoint behavior remain unreviewed at this checkpoint; no inference was sent.

## Independent mocked collector checkpoint

Added `mvp/tests/test_mvp_runner.py`, using fake HTTP, invented credentials and
real isolated SQLite files in system temporary directories. These are separately
dated MVP tests; they do not replace the historical mutation receipt. Reviewed
the new `mvp_runner.py` and its `CollectionLedger` subclass. The legacy budget
module was not edited by this reviewer.

The tests exercise actual wire bytes/hash and committed state from a second
connection before POST; mandatory data classification; changed request rejection;
single dispatch and restart after timeout; retained transport evidence after GET
failure; provider/generation identity; exact Decimal billing; malformed numbers;
oversized and redirected HTTP bodies; duplicate-key JSON; credential-bearing
responses; observed overcharges; repeated reconciliation after acknowledgement
and after stored result receipt; lower replacement bills; and complete plan counts
with an actual recost exceeding the operating limit.

Defects identified during review, with status at this intermediate checkpoint:

| Defect | Disposition |
|---|---|
| Comparing costs or token counts before saving known charges discarded a larger bill when validation failed. | Owner added conservative observed-bill retention and persistent incident halt; independent conflict, agreeing-overrun, and invalid-token/known-bill tests now pass. |
| A metadata GET failure discarded the completion's already observed charge. | Owner moved observation before GET; independent USD 46 completion-charge/GET-timeout test passes. |
| Reconciliation repeated acknowledgement or result insertion after a crash. | Owner made the steps idempotent; independent acknowledgement and stored-receipt recovery tests pass without another POST. |
| Raw-byte credential scanning missed JSON-escaped credentials, which would decode into artifacts. | Owner added decoded recursive checks; independent escaped invented-key test passes. |
| Reconciliation with both receipts available aborts on a malformed first amount before retaining a valid USD 46 second amount. | Pending. Examine all available credible amounts before returning a validation error. This does not require fetching a bill after an earlier failure. |
| Applicable pricing overrides ignore a higher per-request fee. | Pending. Independent fixture with base USD .01 and applicable override USD .50 must reserve at least .50; reasoning-rate tier handling is repaired. |
| Five models or six duplicate roster entries can generate a plan still claiming 180 evaluation and 12 smoke calls. | Pending. Validate the frozen six distinct models and actual phase counts/request-ID uniqueness. |

Current focused outcome: **25 test methods, four assertion failures in three
properties** (the roster test has missing/duplicate subcases); no tool errors or
paid requests. This is not a release acceptance receipt. Recheck the remaining
properties after repairs and distinguish mocked guarantees from unverified live
provider behavior, credentials, and reasoning-cap contracts.

### Collector repairs and CLI audit

Independently confirmed **all 25 collector tests pass** after the owner repaired
the remaining three properties. The current prospective plan reserves
USD 38.585172590 plus USD 6 holdback = **USD 44.585172590**. This is a reservation
estimate, not incurred spending. Live collection remains prohibited by frozen
blockers, including unresolved exact OpenRouter/Gemini generation-cap mapping;
credentials are also pending. Prepared offline mechanics are not live validation.

Extended the independent suite to **31 tests** for the CLI. The frozen live
blocker stops before credentials, transport or ledger creation. Changed dependency
hashes stop before runtime access. Offline `check` never reads credentials or
opens a transport. Reporting initially trusted edited result files; the owner
added durable result-hash and request identity checks, and the independent
post-settlement result-tampering test passes.

Two CLI properties remain pending at this intermediate checkpoint:

* Invalid collection limits are rejected only after reading credentials and
  constructing runtime/ledger/transport objects. Move argument validation before
  those side effects. No POST is currently sent for an invalid limit.
* A process can stop after a smoke's bill is settled but before compatibility is
  checked. Resume skips existing batches and can reach evaluation without a
  validated smoke. Malformed echo JSON also raises before recording the failed
  compatibility halt. Recompute or durably verify every required prior smoke
  before evaluation, using its ledger-bound result. Require an actual boolean
  `true` for the echo; Python dictionary equality otherwise accepts numeric `1`.

Both smoke-resume counterexamples use fake HTTP, real isolated SQLite, and a
mocked evaluation dispatch that cannot reach the network. Current CLI-expanded
outcome is five assertion failures across those two properties (three invalid
limits and two smoke contents), with the original 25 tests still passing.

### Final narrow collector/CLI closure

Independently reran the final focused suite: **31 tests passed**. Inspected the
changed CLI boundary: collection limits are validated before side effects;
settled smoke results are rechecked against their durable result hashes on every
resume before transport construction or another POST; malformed echo JSON fails
compatibility; and numeric `1` cannot substitute for boolean `true`. Failed
compatibility persistently halts collection. Required smoke ordering remains in
the frozen plan, so newly executed smoke failures also stop before evaluation.

All concrete collector and CLI findings recorded above are closed for this
offline checkpoint. No additional material defect was found in the revised
boundary during this narrow review. Acceptance is **tested offline synthetic MVP
and prepared collector**, not permission to bypass the frozen live blockers.
Exact remote cap behavior, credentials and paid smoke observations remain
pending. Project inference calls and inference spend remain **zero**. The
qualified-human scientific release gate remains unchanged.
