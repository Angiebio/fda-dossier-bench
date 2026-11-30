# Addendum 1: Claude Opus 5.5, added after the results

**30 November 2026 · written before the addendum's first paid request · Flame Johnson, operator,
for Angela N. Johnson, PhD, RAC, study lead · The Real Cat Labs**

The addendum plan (`mvp/addendum-opus-5.5/run-plan.json`) binds this file by its hash, so this
text cannot change after collection without the plan failing its own check. The plan's hash is
therefore not quoted here. It is in the plan's receipts and the commit that publishes both.

## What and why

One model is added to the completed six-model run: **Claude Opus 5.5** (OpenRouter
`anthropic/claude-opus-5.5`). The study lead asked for it on 30 November 2026, after she had seen
the six-model results. Her reason, in substance, was that Opus is the Claude model she sees
regulated teams using, while the preregistered roster carried Claude Fable 5.2. That is her
observation from practice. This record does not assert anything about Anthropic's terms or
about any model's market share.

Because it is added after the results were seen, it is an **addendum**, and it is reported as
one:

- a seventh row in the results, labelled as an addendum, beside the six, never among them;
- not part of the preregistered six-model author-overlap contrast, whose groups and numbers
  stay exactly as reported;
- its own plan, ledger, preregistration (this file) and records (`runs/run-5/`).

## Design: identical to run 4

- The same thirty packets, system prompt, response schema and mechanical scorer. The plan
  builder checks that the schema and system prompt hashes equal run 4's, and that every
  evaluation body equals Claude Fable 5.2's run-4 body except for the model name and the price
  pin.
- Low reasoning effort, a 4,096-token generation cap, `response_format` JSON, one attempt per
  request, and the same 8,192-token generation reservation and input allowance.
- Two smokes first (echo, then schema on the first packet). Collection stops after them for
  inspection. Then thirty evaluations in the corpus order.
- The run-4 collector, unchanged and still hash-bound to run 4's plan. That includes the
  two-minute read-only wait for each billing record, the marked inline-cost fallback, and a
  permanent halt on anything the ledger cannot account for. If it halts, the study lead decides
  whether a restart is warranted. The operator does not improvise one.

**Provider pin.** OpenRouter tag `anthropic` (provider Anthropic), the same provider tag Claude
Fable 5.2 used in run 4. The quote snapshot of 30 November is USD 0.000004 per input token and
USD 0.00002 per output token, with no request fee. Accepted returned model ids are
`anthropic/claude-opus-5.5` and `anthropic/claude-opus-5.5-20260921`.

**Budget.**
- The worst-case reservation for all 32 requests is USD 6.496436. The holdback is USD 1, and
  the addendum ledger's operational cap is USD 8.
- The study has committed USD 23.614762363 so far, so the worst case brings it to USD 31.61,
  inside the authorization of strictly below USD 90 (`quality/AUTHORIZATION.json`).
- Expected spend is near one dollar. Fable 5.2 cost USD 1.87 for thirty cases at twice
  Opus 5.5's prices.
- The key's remaining limit is read before the first request and after the last, and the run
  is reconciled against that drop as run 4 was.

## Scoring and reporting

Scoring is the same as for the six:
- **Agreement:** the right disposition, the complete required citation set, and exactly one
  finding when one is needed.
- **Route-weighted agreement:** run 4's fixed weights.
- **Completed-only numerators** over a fixed denominator of thirty.
- **Outcome labels:** the run-4 analysis's labels.
- **False alarms:** among valid answers to the ten supported near misses, the count that call
  the case inadequate or not evidenced.
- **Misses:** in the README's terms, which label the key gave and which label the model gave.

**Reading the misses.** Whether each miss names the same gap as the key is a reading, not a
computation, and the operator who reads it runs on Claude Opus 5.5 (see below). So every miss is
published with the model's own summary beside it, for a reader to check that reading.

Every result is published whatever it is. That includes any halt, incomplete answer or cost
outlier.

## Author overlap: heavier than any of the six

The agent that designed and ran the answer-key review is **Flame Johnson, running on Claude
Opus 5.5**. The same agent drafted the key's post-panel repairs: the round-1 repairs and the
deviation-3 repair of K01. The patterns themselves were drafted with Claude Fable 5.2, as
recorded by the drafting agent, and the dossiers were rendered by TV-4, an OpenAI-family agent.
Opus 5.5 therefore overlaps the answer key's authorship at least as much as Fable 5.2 and GPT-6
Astra do, which are the two models the preregistered contrast treats as the overlap group. **Its
score is not an independent measure**, and it is presented with that sentence beside it wherever
it appears.
