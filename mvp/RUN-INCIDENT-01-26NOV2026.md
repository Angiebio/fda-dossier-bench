# Run incident 1: the first smoke call returned HTTP 404, and the collector halted

**26 November 2026, about 04:40 UTC. Recorded by Flame Johnson before any decision on what follows.**

## What happened

The six-model run started under plan `7d169ccc…` (run id `synthetic-development-22NOV2026`).
The read-only budget preflight passed. The first request, Gemini 4 Carbon's echo smoke
(`smoke_echo-89331dd528ea9d2f8a820b88e790`), returned **HTTP 404 from OpenRouter**. The collector
did what TV-4 built it to do:

- marked the request uncertain;
- retained its USD 0.087 reservation, since a failed call is never assumed free;
- durably halted the project ledger.

No model response was received, so no outcome of any kind was observed.

The preregistration allows one attempt per request, no paid retry and no automatic continuation,
and a failed smoke means "retain its cost and stop before evaluation". The ledger is a single
persistent project ledger with no code path to clear a halt. **Under the frozen design, run 1
ends here.**

## What the 404 was

Four diagnostic requests followed, outside the collector: two-word prompts with a 16-token cap.
One reproduced the frozen provider constraints, reasoning effort and JSON mode exactly. All four
succeeded on Google AI Studio, together costing USD 0.001044. So the 404 was not a stale model
id, an unsupported parameter or an account data-policy block. It was a transient refusal at that
moment.

The key's provider-side counter fell USD 0.001368 between the preflight and the check after the
diagnostics. That leaves at most USD 0.000324 attributable to the 404, against its USD 0.087
reservation.

## The decision this needs (the study lead's)

Continuing means overriding a preregistered safety stop, so it is not the operator's call.

**Recommended: run 2, a fresh ledger under the same plan.**
- Identical frozen request bodies, order, pins, settings and analysis.
- A new ledger directory. Run 1's ledger stays preserved and halted, and its USD 0.087 hold
  counts toward project spend.
- No code or plan bytes change; only the ledger location does.
- Worst-case exposure stays below the authorization: run 2 stop USD 45 + run 1 hold USD 0.087 +
  panel cap USD 40 = USD 85.09, under USD 90.
- Recorded as a dated deviation. The report shows run 1's halt beside run 2's results.

**Alternative: stop.** Publish the benchmark, the quality gate and this incident without model
results.

Either way, the incident stays in the record. An instrument that stops itself on an anomaly and
waits for a signed decision is working as designed.

## Decision (30 November 2026)

Angela N. Johnson, study lead, in reply to the question "Anything else you need or just
authorization on the restart?": **"yep, thats finbe - restarts green from my end"**. Run 2 proceeds
as recommended above. Because the 26 November quotes are past their 24-hour window, run 2 also
refreshes the endpoint quotes and regenerates the plan as a dated pre-collection amendment. The
model-facing request bodies must be byte-identical to run 1's plan; if any roster model is
gone, collection stops and the study lead is asked rather than a model being substituted.

## Correction and root cause (30 November 2026)

**The diagnosis above was wrong.** The 404 did not come from the model call. Run 2 (same
plan, fresh ledger) halted the same way, and both runs had saved a transport receipt: **the
Gemini echo smoke succeeded both times**, returning `{"ok":true}` at a billed cost of USD 0.000324.
The 404 came from the collector's next step, the billing lookup `GET /generation?id=…`. That
lookup allowed OpenRouter about four seconds (retries after 1 s and 3 s), and the generation
record was not ready yet.

- The "at most USD 0.000324 attributable to the 404" was in fact the smoke's own bill.
- The key counter had not caught up when it was read; it lags as well.
- Run 2's bill was reconciled with the GET-only `reconcile` action a few minutes later
  (settled USD 0.000324, nothing unresolved), which confirms the lag.
- Run 1's ledger stays halted and unreconciled. Its plan's inputs have moved on, so the
  ledger cannot be reopened against them. Its saved receipt shows the same USD 0.000324.
- Neither run's ledger can resume; a halt is permanent by design.

**Fix.** `OpenRouterTransport.generation` now allows about two minutes of bounded GET retries
(2, 4, 8, 15, 30, 30 and 30 s). A GET cannot create a charge or repeat the POST, and a bill
still missing after the full window still halts. Tests pin both behaviours. This changes
collector code only: no model-facing byte, setting or analysis rule.

**Run 3** proceeds under the study lead's 30 November authorization ("restarts green"). It uses
a fresh ledger, the fixed collector and a regenerated plan whose request bodies are verified
byte-identical. Runs 1 and 2 are preserved beside it.

## Third form and second fix (30 November 2026)

Run 3 passed all 12 smokes and completed 11 evaluations (USD 0.41 settled), then halted on the
12th: a Kimi K3.1 Pro evaluation whose POST succeeded (saved response, inline cost USD 0.006904).
`/generation` answered 404 through the whole two-minute window and was still answering
"Generation … not found" fifteen minutes later. On the 23 calls whose record did arrive, the
lag ran from 6 to 121 seconds. So some records come late, and this one never came.

On all 23 of those calls, the response's own `usage.cost` equalled the record's `total_cost`.
TV-4's reconciliation already halts if those two ever disagree.

**Second fix.** If the record is still missing after the full window, the collector builds the
billing view from the response's own `usage`, marked on the record as
`billing_source: inline_usage`. Every other reconciliation check still runs, and a response
without an inline cost still halts. The run's total is then cross-checked against the key's
provider-side usage counter. Tests pin both paths.

Run 3's ledger stays halted, with its records preserved. Run 4 starts on a fresh ledger.

