# Run the synthetic development MVP

**22 November 2026: smoke-first live collection is authorized; the private
credential path is pending. Inference calls 0; inference spend $0.00.** The
[live preregistration](LIVE-PREREGISTRATION-22NOV2026.md) replaces the historical
unconditional Gemini mapping blocker. The AI-proposed corpus and qualified-human
release requirements remain unchanged.

Start with [the local explorer](../demo/mvp.html) and [the content contract](CONTENT.md).
The page works directly from disk and contains all thirty public packets plus
deliberately inspectable candidate answers. Its packet-download button exports
only the public projection; the whole HTML file is not a model input.

## Verify the offline bundle

From the project root, using Python 3.10+:

```console
python -B scripts/build_synthetic_mvp.py --check
python -B -m unittest discover -s mvp/tests -v
python -B scripts/build_mvp_report.py --check
python -B scripts/run_synthetic_mvp.py check
```

The implementation uses the standard library. Browser checks additionally use
Playwright/Chromium and report explicit skips when unavailable. Current outcomes
and hashes are recorded in [the live-readiness receipt](../evidence/live-readiness-checks.json).
The [earlier MVP verification receipt](../evidence/synthetic-mvp-checks.json) remains
evidence for its recorded version.
The legacy 255-test and 107-mutation receipts certify only their historical artifacts.
The older [package-checks receipt](../evidence/package-checks.json) uses an “all
offline” `suite_scope` for the legacy `tests` directory, not the new `mvp/tests`
suite. Do not transfer that scope or its mutation outcomes to this collector.

`build_synthetic_mvp.py` without `--check` writes the four files in `mvp/data`.
`build_mvp_report.py` without `--check` writes `demo/mvp.html`, with pending cards
unless a saved observation DTO is explicitly supplied. Neither command calls a model.
The report and corpus are deliberately separate from the old human-release builder.

## Read the prospective allocation

The authoritative prospective artifact is [run-plan.json](run-plan.json). It binds
the public packets, complete private-gold artifact, pattern records, relevant code,
catalog receipts, response schema, ordinary-language system instructions and exact
serialized request bodies. `run_synthetic_mvp.py check` verifies those bindings and
the allocation without reading a key or dispatching a request. A successful check
establishes local artifact consistency; key preflight and live smokes are separate.

| Component | Requests |
|---|---:|
| Ten families × three variants × six systems | 180 evaluation requests |
| One echo and one response-schema smoke per system | 12 smoke requests |
| Total initial allocation | 192 |

The arm is **bounded conclusion review without added review questions**. It is not
autonomous open-ended discovery. No historical guided arm, attack arm, repeats,
judges or authoring calls are silently added. Smoke observations are excluded from
evaluation metrics but remain part of the shared spending account.

The schema smoke uses the first public packet, which appears again in the
evaluation allocation. That disclosed compatibility repeat creates no additional
independent scenario; its response is excluded from evaluation scores.

Every request, including each smoke, requests **low effort, 4,096-token generation cap**.
The six candidates are OpenAI GPT-6 Astra, Anthropic Claude Fable 5.2, Google Gemini
4 Carbon, DeepSeek V4 Pro, Qwen4 Max and Moonshot Kimi K3.1 Pro. Exact provider pins,
returned identity allowances and prices belong to the plan and
[catalog receipt](catalog/receipt.json), not a model-family name alone.

All candidates receive generic JSON-object mode and the same response schema as
ordinary prompt instructions. The published citation/cardinality requirement is
therefore available to the model; it is not only a hidden validator rule. No tools,
uploads, automatic continuations or alternative providers are enabled by the collector.

## Cost model and remote budget checks

Refreshed 22 November request reservations total **$38.585172590**. Adding the **$6 holdback**
gives **$44.585172590**, below the **$45 operational cap** and the existing user
authorization of **strictly less than $50 total**. All relevant project inference
spending shares that allowance; a new output folder does not create a new budget.

The reservation model uses:

- Serialized UTF-8 request-body bytes plus 2,048 as an input-token allowance.
- 8,192 generated tokens as a contingency allowance against the requested 4,096 cap.
- The pinned quote's applicable input, completion/reasoning and request-fee dimensions,
  without requiring a cache hit or batch discount to fit the budget.

These are planning assumptions, not a tokenizer theorem or proof of a provider's
hard combined ceiling. Reconciled bills must fit the financial reservation.
Token-cap diagnostics follow the separate rule below. The local ledger cannot
prevent unrelated key use or remote overbilling. See the
[current transport research](../research/LIVE-TRANSPORT-22NOV2026.md).

The remaining external prerequisite is the private environment-file path. Neither
supported process variable is set, and the suggested
`AppData\Local\TV4FDABench\.env` is absent. The loader accepts
`OPENROUTER_API_KEY` or `SYSTEM_OPENROUTER_API_KEY`; an explicit `--env-file` wins
over ambient credentials. The key remains in memory for authentication. Keep its
value out of reports, command arguments, packets, source files and chat.

`preflight` performs a read-only `GET /key` and saves a sanitized receipt. It must
find a finite applicable hard budget with sufficient remaining credit: a direct
key limit or an enforced guardrail/workspace budget. A null direct key limit alone
does not establish an uncapped key if an enforced budget applies. The receipt
retains limit, remainder, reset semantics and checked time without key labels,
credential fragments or account identifiers. No account limits are changed.
Every paid request repeats the budget check for its reservation; the private
runtime also binds credential continuity. A finite remote cap greater than $45
does not waive the local $45 project stop. Kin's account usage was not inspected.

## Observed token policy

Use `usage.completion_tokens` as the combined reasoning-plus-answer total.
Reasoning details are a subset: subtract them to derive visible tokens when valid;
never add them to the total. Preserve native generation counters separately rather
than inventing an additive interpretation. Missing reasoning details leave the
split unknown but can still allow a valid combined total.

- Flag every combined total above the requested 4,096-token cap.
- Classify a combined total above 4,106 as outside the analytical threshold.
- Treat missing, malformed or contradictory combined accounting as unknown.
- If any smoke or evaluation has over-threshold or unknown usage, put the whole
  model configuration outside the bounded comparison, retaining all its attempts.

The ten tokens are a common, preregistered analytical tolerance informed by
Alibaba documentation; they are not a documented Gemini allowance. Values from
4,097 through 4,106 still carry the nominal cap flag. A passed smoke describes
that observation and does not prove future enforcement. Later calls receive the
same checks and can change the whole configuration's label.

The all-model development table retains every attempted evaluation. A separately
labeled configuration can continue under the same requested settings while
billing, reservation and transport checks pass. Identity or billing conflicts
still halt collection. Keep scientific comparability and dollar exposure separate.

## Dispatch and recovery contract

The CLI actions are `plan`, `check`, `preflight`, `status`, `collect`, `reconcile` and `report`.
`plan` creates the deterministic prospective artifact and refuses to overwrite a
different existing plan. The [pre-live archive](../archives/pre-live-22NOV2026.zip)
and its [manifest](../archives/pre-live-22NOV2026.json) preserve the 182-file package;
the [19 November plan](../archives/run-plan-19NOV2026.json) is preserved separately.
Do not delete a live plan or ledger to defeat a mismatch. Collection checks the
24-hour quote window; refresh and archive stale prospective plans before dispatch.

The fixed runtime is outside OneDrive:

```text
%LOCALAPPDATA%\TV4FDABench\synthetic-development-18NOV2026\
  spending.sqlite3
  results\
```

Every smoke and evaluation shares this ledger. The CLI rejects a runtime path in
OneDrive or a linked destination. A model output directory is not a fresh spending
identity. `status` reports `not_started` with zero spend when no ledger exists.

With the credential privately available, the authorized sequence starts with:

```console
python -B scripts/run_synthetic_mvp.py check
python -B scripts/run_synthetic_mvp.py preflight --env-file "C:\path\to\private.env"
python -B scripts/run_synthetic_mvp.py collect --env-file "C:\path\to\private.env" --limit 12
python -B scripts/run_synthetic_mvp.py status
```

Gemini's echo and schema smoke run first, then each of the other model pairs, for
twelve smoke calls total. The collector always ends this phase at the saved
`mvp/smoke-checkpoint.json`; even `--limit 192` cannot cross directly into evaluation.
Inspect the checkpoint's compatibility, settled billing, reported total and
configuration label, including Gemini's two token counts. A new invocation
revalidates the saved smoke receipts before collecting the remaining evaluations:

```console
python -B scripts/run_synthetic_mvp.py collect --env-file "C:\path\to\private.env" --limit 180
python -B scripts/run_synthetic_mvp.py status
```

The command's limit is a request count, not a spend override. There is no prompt
tuning, fallback provider or paid retry. Smoke compatibility must pass even if a
token-based separate-configuration label permits continued evaluation.

The collector commits the request identity and reservation before its single POST.
Redirects and automatic POST retries are disabled. A timeout, interrupted process,
missing response or ambiguous bill leaves durable exposure; it is not treated as a
refund. Higher conflicting bills are retained and halt new allocation. A later
lower receipt cannot erase a larger observed charge.

If an identified response has a saved transport receipt, an explicit reconciliation
can query billing without repeating generation:

```console
python -B scripts/run_synthetic_mvp.py reconcile --request-id EXACT_FROZEN_REQUEST_ID --env-file "C:\path\to\private.env"
```

Reconciliation uses the saved response and billing **GET only**. Metadata retrieval
allows at most three bounded read attempts; it never repeats the inference POST
or automatically clears a prior halt. A request with no recoverable remote
identity remains unresolved. Preserve actual receipts and unresolved holds;
mocked failure-path checks do not establish live-provider compatibility.

## Inspect saved observations

After actual collection has records, derive the local observations and the
self-contained observed-results report:

```console
python -B scripts/run_synthetic_mvp.py report
python -B scripts/build_live_report.py
```

The [results builder](../scripts/build_live_report.py) writes `mvp/live-analysis.json`
and `demo/live-results.html`. Partial real records are shown with explicit coverage;
no page is fabricated before records exist. The original offline explorer can
optionally load the mechanical aggregates using
`python -B scripts/build_mvp_report.py --results mvp/observations.json`; use the
dedicated observed-results report for token labels and the bounded comparison.

Before collection, `report` returns `not_started`; no observation file or score is
invented. A saved report contains evaluation attempts, completed evaluations,
schema-valid responses, candidate-state agreement, complete citation sets and
joint mechanical agreement. Incomplete or failed attempts remain in the denominator.
Smoke cost remains in the shared ledger; model-card evaluation denominators exclude
smokes. Unreconciled/unavailable cost remains null, never zero.

`semantic_score` and `expert_correctness` remain null. Existing IDs do not prove
supportive evidence; even a guessed state with nonsense prose can pass some
mechanical checks. Additional findings are not automatically false positives.
The HTML renderer accepts collector-supplied aggregates and receipt hashes; it does
not independently authenticate providers, invoices, scientific answers or reviewers.

For any descriptive macro, average variants within family, then families within
route. Weight IDE and IND at 0.25 each and 510(k), PMA, NDA and BLA at 0.125 each.
This gives four equal product/stage cells. Do not treat thirty dependent packets as
thirty independent families, or present the raw model-card counts as a weighted rank.

The fixed author-overlap contrast compares Fable 5.2 and GPT-6 Astra with Gemini,
DeepSeek, Qwen and Kimi. It requires all six models' complete planned evaluation
coverage; an incomplete group is not silently redefined. Report route-weighted
group means, their signed difference and the family-level differences. The
all-model contrast retains separately labeled configurations with their resource
limitations; its bounded counterpart is available only when all six qualify.
This exploratory analysis can indicate possible self-preference or shared authoring
conventions, but it cannot isolate their cause or establish regulatory capability.
The [preregistration](LIVE-PREREGISTRATION-22NOV2026.md) fixes the full analysis.

## Preserve the expert study

Drafting model: Claude Fable 5.2, as recorded by the drafting agent; TV-4 contributes
OpenAI-family construction and scoring. Both lineages overlap comparison candidates. The original source file
and its hash remain preserved. The user has seen a summary, so later human review
must record that exposure rather than claiming a fresh form restores blinding.

Synthetic development authorization leaves the existing human intake, verified
reviewer registry and release-approval requirements unchanged. The qualified
`build_release.py --check` gate remains blocked. Future independent expert review,
held-out families, semantic adjudication and real-document transfer are scientific
work that this runnable prototype does not claim to have completed.
