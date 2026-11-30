# Live transport evidence — 22 November 2026

Reviewed on **22 November 2026, America/New_York**, for the user-authorized
smoke-first synthetic development run. This note documents public API contracts;
it does not report an account inspection, smoke result, token-cap guarantee or
paid request. The user's current instruction replaces the previous requirement
to prove Gemini's exact gateway mapping before any call. Observed usage and
financial controls remain separate questions.

## The field that controls the observed-cap decision

**Use Chat Completions `usage.completion_tokens` as the reported combined total.**
OpenRouter explicitly obtains visible tokens by subtracting
`completion_tokens_details.reasoning_tokens` from that total. Its example has
302 completion tokens and 301 reasoning tokens, leaving one visible token.
Adding those two counters would count reasoning twice. The guide says the
requested limit applies to the combined output on most providers, leaving the
all-provider enforcement question qualified. [OpenRouter reasoning guide,
“Reasoning tokens and max_output_tokens”](https://openrouter.ai/docs/guides/best-practices/reasoning-tokens#reasoning-tokens-and-max_output_tokens).

For a valid reported total `C` and a valid breakdown `R` with `0 <= R <= C`,
record combined `C`, reasoning `R`, and derived visible `C - R`. If `R` is absent,
keep the breakdown unknown; do not replace it with zero. A missing or malformed
total cannot establish observed compliance. This is an operational interpretation
of the documented response contract, not independent tokenization of the text.

OpenRouter's usage-accounting page says usage is returned automatically on both
APIs and is based on native tokenizers. `usage.cost` is the amount charged to the
account; upstream inference cost is a different field. No deprecated usage-enable
parameter is needed. [Usage Accounting, “Usage Information,” “Chat Completions,”
and “Cost Breakdown”](https://openrouter.ai/docs/cookbook/administration/usage-accounting).

## Preserve native metadata without inventing its arithmetic

The generation endpoint exposes `native_tokens_prompt`,
`native_tokens_completion`, and `native_tokens_reasoning`, together with
`provider_name`, `model`, `is_byok`, and `total_cost`. The inspected endpoint
reference provides examples but no explicit universal inclusion/exclusion formula
for its two output fields. Do not infer an additive formula from separate field
names. [Get generation metadata](https://openrouter.ai/docs/api/api-reference/generations/get-request-&-usage-metadata-for-a-generation).

**Recommended implementation rule:** preserve the three native counters and
their receipt unchanged. Use the documented response total for cap classification.
If the response and generation counters disagree, expose the disagreement. Do
not silently repair the response, sum unrelated totals, or promote a native-only
fallback to confirmed combined usage. A pre-registered conservative classification
may call inconsistent metadata “unknown” and keep that configuration outside the
bounded comparison. Reconciled dollars still count regardless of classification.

## Requested limit and tolerance

Alibaba's current Chat documentation says Qwen4-Max's `max_tokens` is equivalent
to combined `max_completion_tokens`; it documents output variation of **“up to
10 tokens”** for the listed supported combined-limit models. Its qualification
does not cover every third-party direct-supply model. This is direct support for
the selected Alibaba/Qwen route, not documentation of Google's behavior.
[Alibaba Chat API, `max_tokens` and `max_completion_tokens`](https://www.alibabacloud.com/help/en/model-studio/qwen-api-via-openai-chat-completions).

The following is a **study policy recommendation**, not a vendor guarantee:

- Preserve `requested_cap = 4096` and a strict `reported_total > 4096` flag.
- If a common tolerance is desired, pre-register `tolerance = 10` and a second
  `reported_total > 4106` flag. Name it a common study tolerance informed by
  Alibaba's documented variation; do not call it Gemini's documented tolerance.
- For the accepted smoke-first rule, label Gemini separately when either smoke
  exceeds the chosen comparison threshold. Flag every later evaluation breach.
  Preserve all outcomes, including over-cap, truncated and malformed responses.
- Unknown usage is not a passed cap check. A passed smoke establishes the observed
  behavior of that call, not a universal cap guarantee for later calls.

The current OpenRouter reasoning guide still contains no Gemini 4-specific
forwarded-limit guarantee. That uncertainty is disclosed; it is no longer used
here as an unconditional blocker after the user's revised instruction.

## Read-only verification of a spending cap

`GET /api/v1/key` exposes the authenticated key's metadata. Its current response
also includes `budgets` and `effective_budget`; a direct-key `limit` of null alone
does not establish that no other budget applies. The endpoint's `label` can
include a key fragment, so keep it out of the public receipt. [Current API-key
metadata](https://openrouter.ai/docs/api/api-reference/api-keys/get-current-api-key).

OpenRouter defines `limit` as the direct key's USD cap and `limit_remaining` as
its remainder; null denotes unlimited for those fields. `limit_reset = null`
never resets. `usage` is lifetime use; daily, weekly and monthly use have their
own counters. The `budgets` array lists enforced budgets, while `effective_budget`
identifies the one that would block first. Its remainder can be lower than the
direct-key remainder. UTC windows roll over daily, on Monday weekly, or on the
first day of a month. [Credit and rate limits, “Checking your limits” and “Checking
your budgets”](https://openrouter.ai/docs/api_reference/limits).

Shared workspace-owned keys are not covered by member guardrails merely because
humans in the workspace are capped. A key credit limit, direct key guardrail,
default workspace guardrail or pooled workspace budget can apply. BYOK inclusion
is separately configured. [Capping Shared Agent Keys, “Why a Shared Key Looks
Uncapped” and “Step 3”](https://openrouter.ai/docs/guides/best-practices/capping-shared-agent-keys).

**Recommended preflight receipt:** fetch metadata with the already-authorized
credential; retain only cap, remaining amount, reset policy, expiry, BYOK policy,
and sanitized applicable budget scopes/remainders. Record the check time and
the run-plan hash. Exclude key text, label, creator identity, organization and
workspace IDs. Read-only inspection does not authorize modifying shared account
limits. Recheck the available amount before a paid tranche; concurrent key use
can change it. The project's durable $45 ledger remains necessary across windows
and collection resumes.

## Budget enforcement is not token classification

OpenRouter's in-flight reserve uses an estimate; completion settles actual cost.
It is not an exclusive project reservation. Keep the local ledger and the
project's no-automatic-POST-retry rule. [OpenRouter limits, “In-flight spending
budget” and “Budget limits”](https://openrouter.ai/docs/api_reference/limits).

## Retrieval and scope notes

Only official OpenRouter and Alibaba pages support the conclusions above. Search
surfaced third-party examples and old issue reports; they are not authority for
the run's accounting formula. Two guessed official-SDK documentation paths could
not be fetched, and no native-counter inference was made from them. No account
was accessed, no credential was read, no provider configuration was changed, and
no inference request was made by this research pass. Final collector behavior
must be checked against these notes and its own tests before collection.
