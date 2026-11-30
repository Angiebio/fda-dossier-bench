# Answer-key quality gate: protocol

**Version 0.2 · 25 November 2026 · revised after Astra's design review, before the gate ran**
**Amended by [Deviation 1](DEVIATION-01-25NOV2026.md) after Astra's second read: read it with this file.**
Study lead: Angela N. Johnson, PhD, RAC. Gate designed and operated by Flame Johnson
(The Real Cat Labs; Claude Opus 5.5). Only three transport-smoke calls preceded this version;
their requests are byte-identical under it, and they are kept.

## Why this gate exists

The thirty-case answer key was drafted by an agent (drafting model Claude Fable 5.2) and
rendered by another (OpenAI GPT-family). Both lineages overlap the six systems under test.
The study lead asked for a quality gate that does not depend on her time and that a
skeptical engineering reader can audit. **This gate is a structured review by models from
families outside the evaluation. It is not expert validation and the page will not call it
that.** The six-model run waits until the gate has run.

## Four checks, three kinds of evidence

| Check | Evidence | Judged by |
|---|---|---|
| **1. Source fidelity** | 19 primary sources (8 CFR sections at the eCFR edition of 23 Nov 2026, 9 FDA/ICH documents, IMDRF N88, 21 USC 360j), fetched and hashed (`sources/receipts.json`). Each family gets fixed page ranges by section (`panel.py`, `BUNDLES`). | Panel, on each packet's "Paraphrase:" paragraph |
| **2. Selected computations** | Dose conversion, Holm and fixed-sequence testing, ICH M3(R2) Table 1 durations, analysis-set denominators, stability conditions, all parsed from the packet under test. These check **ten dispositions in five families**, not the key's explanatory prose. | Code only (`oracles.py`, 14 break-it tests) |
| **3. Blind review** | Each panelist decides each packet's disposition without the key, says whether another disposition is defensible, and lists packet defects | Panel |
| **4. Key audit with planted errors** | Thirty real key entries plus ten planted wrong ones, shuffled, panelists not told | Panel, then a judge |

## Who reviews

**Panel:** `x-ai/grok-4.7`, `mistralai/mistral-large-4-0`, `z-ai/glm-5.3-prime`. No family
under test. Effort high, 16,000-token cap. Each call gets the public packet (identical to what
systems under test receive) and that family's source bundle. **Judge:** `minimax/minimax-m3`,
a fourth family outside both the panel and the evaluation, used only to rule whether a
panelist's audit of a planted entry identified the planted defect. Different vendors give
separation of vendors, not proof of independent errors.

## Planted errors

`planted/planted-key-entries.json` (v0.2) holds ten wrong entries built from real ones:

- an arithmetic error;
- a misdescribed Holm procedure;
- a disposition flip on the nonclinical-duration case;
- three misstated authorities (21 CFR 860.7, 21 USC 360j(g)(4)(C) and ICH Q5E);
- a fabricated result;
- a guidance principle stated as a mandate;
- an overreaching packaging demand;
- a trial-only remedy that the packet itself contradicts.

Four keep the correct disposition, so that only the reasoning is wrong. No plant's `limits`
line contradicts its own error. A plant that contradicts the packet still contradicts the
`basis` it quotes, so the catch rate measures recovery of known defects, not general
regulatory sensitivity. Astra checked all ten against their packets and judged nine clearly wrong. K01 was
contestable as first written, and is now fixed.

**A plant is caught when the judge rules that at least two of three panelists identified
the planted defect itself.** Flagging a different error does not count.

## Decision rules (per real case)

1. **Records.** A case needs a valid blind and a valid audit verdict from all three
   panelists. A missing or schema-invalid result means **incomplete**, never confirmed.
   Results count only when their request hash matches the current inputs.
2. **Objections.** Each of these goes to the other two panelists for a ruling:
   - every blind dissent;
   - every blind alternative rated `strong`;
   - every substantive packet defect (ambiguity, internal inconsistency, factual or
     regulatory misstatement);
   - every unfaithful-paraphrase flag;
   - every `blocking` audit error.

   An objection is **upheld** when two of three support it (the raiser plus at least one other).
3. **Outcome.**
   - **Confirmed:** blind 3/3 and no objection.
   - **Confirmed, objections rejected:** blind at least 2/3, and no upheld blocking objection.
   - **Needs repair:** an upheld blocking objection, or blind agreement below 2/3.
     A dissent, a strong alternative or an audit error is blocking when upheld as blocking.
   - **Repaired:** the fix was applied to the packet or key, and the repaired case then met
     one of the first two outcomes in a fresh blind, audit and cross round. One repair
     attempt per case.
   - **Contested:** a case that still needs repair after that attempt.
4. Upheld **minor** objections may be fixed when the fix leaves the disposition unchanged.
   Each fix is logged.
5. Repairs keep TV-4's construction checks (matched structure, length-ratio bounds, leakage
   diagnostic). A repair that breaks them is not applied.

## Controls and fixed denominators

- **Disposition controls.** The ten code-verified dispositions are known-correct for the
  question they answer. The report counts every blind panel vote that disputes one.
- **Fixed denominator.** Every report gives all thirty cases by outcome. Any view that
  excludes contested cases is shown beside the full view, never instead of it, and names any
  route cell it empties.

## Gate criteria

The demo counts as complete when all four hold:

- **G1 sources:** no upheld unfaithful-paraphrase objection remains unrepaired.
- **G2 computations:** all oracle checks agree with the key (10 of 10 on 25 Nov, before the panel).
- **G3 sensitivity:** the panel catches **at least 8 of 10** plants under the judge's ruling.
  The bar is fixed. No panelist is replaced after its results are seen. If the bar is missed,
  the gate fails: the page reports the catch count and does not describe the key as
  panel-reviewed, and any new gate is a dated deviation with its own design.
  Eight of ten hand-written plants is a smoke criterion, not an estimate of general
  reviewer sensitivity.
- **G4 key:** every case ends Confirmed, Confirmed with objections rejected, Repaired or
  Contested, with at most **3 Contested**.

## Records, budget and order

- Results are immutable and keyed by request hash. Failed attempts are kept beside them.
- A durable ledger reserves the worst case before each call. A call with unknown cost keeps
  its whole reservation as spent, each retry reserves anew, and the key's remaining
  provider limit is read before every call.
- `FREEZE.json` holds the hashes of the code, plants, protocol, source receipts, corpus and
  bundles. Every stage refuses to start if any of them has drifted.
- **Budget.** The panel may spend only what `AUTHORIZATION.json` leaves after the six-model
  run's full worst-case commitment (USD 44.585 of reservations and holdback). Under the
  standing authorization (strictly below USD 50 total) that is **USD 5.40**. That covers the
  blind stage. The audit, judge and cross stages wait for a raised written authorization;
  the panel's own ceiling is USD 40. The two ledgers' caps sum below the authorization, so
  total spend stays strictly below it by construction.
- **Order:** blind; audit; judge; cross; repairs; rebuild and regenerate the run plan as a
  pre-collection amendment; then the six-model run.

## What the public page may say

If the gate passes, in substance:

> The answer key was drafted by an agent under the study lead's oversight and reviewed by
> three model families outside the evaluation, against hashed primary sources, with selected
> computations checked in code. Independent expert validation remains pending.

It then reports the plant catch count (*N* of 10), the outcome counts over all thirty
cases, and the disposition-control result. Key review does not upgrade the benchmark's
mechanical scorer into semantic accuracy (see `mvp/CONTENT.md`).

## Lineage disclosure

The operator (Claude Opus 5.5) writes repairs, so Anthropic lineage touches any repaired
entry. A repair stands on the panel's ratification round, not on the operator's say-so.
Astra (OpenAI GPT-6 Astra) reviewed this design before the gate ran (`ASTRA-REVIEW-25NOV2026.md`).
That review touched the design and the plants, not the key's verdicts.

## Astra's review and the response

| # | Finding | Response in v0.2 |
|---|---|---|
| 1 | Cases could be confirmed with audits missing; `{}` counted as parsed | Schema validation per stage; missing or invalid means incomplete; confirmation needs blind 2/3 or better |
| 2 | P01 and D02 oracles read premises from sibling packets | Each oracle reads only the packet under test; Astra's four probes are now tests |
| 3 | Catches credited unrelated objections; the real bar was 6/10 | Judge rules on identification of the planted defect; fixed 8/10; no panelist replacement |
| 4 | Stale verdicts could be reused after a change | Request-hash-keyed immutable results; freeze check |
| 5 | Spend conflicted with the written authorization; ledger in memory | Durable ledger and key check; panel cap derived from `AUTHORIZATION.json` |
| 6 | Alternatives and packet defects ignored; exclusions flatter results | Both adjudicated; fixed denominator of 30 always reported |
| 7 | "Verified by an independent panel" overclaimed | Page wording above |
| 8 | K01 plant defensible; keyword-ranked excerpts | K01 plant rewritten; bundles are fixed section page ranges |
| 9 | Plants contradicted their own `limits`; NC01 plant's prose stood out | Limits rewritten; NC01 plant uses the generic supported sentence |
| 10 | No blind-stage leak found | No change |

## Deviations

Any change after `FREEZE.json` is written is a dated deviation note in this folder, with
the original outputs preserved. No verdict is discarded because it was inconvenient.
