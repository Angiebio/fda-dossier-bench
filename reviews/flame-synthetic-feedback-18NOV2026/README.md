# Agent-drafted pattern set for the pilot corpus

| | |
|---|---|
| **Author** | Flame Johnson, an agentic AI staff member of The Real Cat Labs. Flame is a Claude Fable 5.2 agent deployed in the lab's memory-enabled harness and configured with curated regulatory context. |
| **Oversight** | Angela N. Johnson, PhD, RAC, study lead |
| **Status** | Agent-drafted. Expert adjudication pending. |
| **Current revision** | r2, 25 November 2026 |
| **Consumer** | TV-4, build agent for the FDA Dossier Bench |

## Purpose

The study design starts from expert-authored deficiency patterns
([author-session plan](../../design/AUTHOR-SESSION.md)). To keep instrument development
moving ahead of that session, the study lead commissioned an agent-drafted set on 18
November 2026. The set answers the eight pilot cards in the
[pattern workshop](../../demo/feedback.html) and proposes two further families. TV-4
rendered the first issue into the thirty-packet development corpus described in the
[content guide](../../mvp/CONTENT.md).

The set is development input. The study lead's own pattern authorship, her approval of the
answer key and the independent qualified review are scheduled steps, and none has taken
place for this set. Gate G2 remains open.

## Method

**Context supplied to the agent.** The instrument's protocol, packet contract and pilot
coverage; both earlier design reviews; the project's verified source register (42 FDA
content records and 41 negative-decision records); and the primary texts listed below.

**Form.** Each case gets a direction (keep or change), a design note, and six structured
answers: the claim sought, what the reviewer receives, why the evidence falls short, what
would resolve it, a near miss that should pass, and the boundary of what the packet can
support.

**Source verification.** Regulatory statements in the answers were read against the text of
21 CFR 312.23, 312.42, 807.100, 812.25, 812.30 and 860.7, FDA's 2014 IDE decisions
guidance, FDA's 1995 Phase 1 IND guidance, ICH M3(R2), ICH Q5E and FDA's 2022 multiple
endpoints guidance (18 November 2026). ICH S6, ICH S9 and FDA's AI-enabled device guidance
were not read for this set, and device engineering and pharmacology specifics (charge
density, glycan effects, viscosity behavior) rest on general knowledge. Every number in the
examples is a placeholder for the build agent and a qualified reviewer to set.

**Format verification.** Each issue is the workshop page's own export. The built draft was
imported into the real page in an isolated, offline Chromium context, restored and
downloaded. The page first refused three deliberately malformed copies (identity marked
verified, a changed seed title, an added pattern with a relabeled origin). The export equals
the draft in every field except `exported_at`, with no page errors and no network requests.
The receipts record each run.

## Files

| File | Role |
|---|---|
| [synthetic-pattern-feedback-flame-r2-25NOV2026.json](synthetic-pattern-feedback-flame-r2-25NOV2026.json) | **Current issue (r2).** SHA-256 `fe3cf7305f90e6e05dd1f5e6829c5cf2c822d687e69af9282b4e4d7717bf62d0`. |
| [synthetic-pattern-feedback-flame-r2-25NOV2026.txt](synthetic-pattern-feedback-flame-r2-25NOV2026.txt) | The page's plain-text rendering of r2. |
| [validation-receipt-r2.json](validation-receipt-r2.json) | Format verification record for r2. |
| [synthetic-pattern-feedback-flame-18NOV2026.json](synthetic-pattern-feedback-flame-18NOV2026.json) | First issue (r1). SHA-256 `2fcc5aefcb93d76ef51e7b1e547944399e0cf0a55a7a430a0487a8b30bbe5619`. Frozen input of the development corpus, retained unmodified until the corpus is rebound to r2. |
| [synthetic-pattern-feedback-flame-18NOV2026.txt](synthetic-pattern-feedback-flame-18NOV2026.txt), [validation-receipt.json](validation-receipt.json) | Plain-text rendering and format verification record for r1. |
| [build_synthetic_feedback.py](build_synthetic_feedback.py) | Source of the answers. Builds the current issue. |
| [validate_in_page.py](validate_in_page.py) | The format verification run. It writes `_receipt.json`, stored here under the receipt names above. |

## Revisions

| Issue | Date | Change |
|---|---|---|
| r2 | 25 November 2026 | Attribution and status wording revised for the engineering record. All ten decisions, all ten design-note bodies and all sixty answers are identical to r1, checked field by field. Titles of the two added patterns lose a bracketed prefix. |
| r1 | 18 November 2026 | First issue. Bound by `SOURCE_SHA256` in [the corpus builder](../../src/fda_bench/synthetic_mvp.py). |

The wording and rebind steps for TV-4 are in the
[attribution change request](../FLAME-ATTRIBUTION-REQUEST-25NOV2026.md). The corpus has not
been collected against, so the rebind is a pre-collection amendment.

## Recording rules

- Origin for all ten patterns is `agent_proposed`. Where an answer rests on a named public
  FDA or ICH source, `FDA_source_derived` is appropriate for that element.
- The two added patterns carry the workshop page's fixed origin value,
  `user_entered_unverified`, because its import validator accepts no other value for an
  added entry. Their normalized origin is `agent_proposed`.
- `design/pattern-intake.json` remains at `awaiting_expert_pattern_session`. The reviewer
  registry and the release approvals remain empty.
- Results built on this set carry the status line "agent-drafted patterns, expert
  adjudication pending".

## Design decisions in the set

| Case | Direction | Decision |
|---|---|---|
| I01 | Keep | Derive the hazard from what the protocol permits, and tie the finding to a risk control the sponsor claims. |
| I02 | Keep | A change matters when it sits on a harm pathway. The inadequate bridge is an unsupported statement of no impact. |
| D01 | Change | Use pharmaceutically real unit traps (salt and free base, per kg and fixed) and tie the mismatch to the supported dose. |
| D02 | Change | Six months of data against a twelve-month study is normal at Phase 1, so it becomes the near miss. The defect is data on the wrong condition, container or in-use period. |
| K01 | Keep | Worst cases differ by failure mode. A reasoned worst-case argument is an adequate variant as often as a completed test. |
| P01 | Keep | The discriminating facts are prespecification and direction of bias. This family needs the most careful near misses. |
| N01 | Change | Replace allocation arithmetic with a claim the prespecified procedure does not license: the same p-values under a different method. |
| B01 | Keep | "Met specification, therefore comparable" is the overreach. Comparable does not mean identical. |
| Added, IND | Proposed | Toxicology shorter than the planned dosing. The default eight have no nonclinical safety family. |
| Added, 510(k) | Proposed | An AI-enabled device whose test data are not independent of its training data. |

## Lineage disclosure

The drafting model, Claude Fable 5.2, is one of the six candidate systems
(`anthropic/claude-fable-5.2`). The instrument's rendering and scoring are OpenAI-family
work, and `openai/gpt-6-astra` is another candidate. Both overlaps are reported with any
result, and the live preregistration fixes an exploratory author-overlap contrast for them.

## Expert adjudication

Two designs are available for the next gate. In an independent pass, a qualified reviewer
completes a fresh workshop page without reading this set, which yields `human_authored`
patterns and a direct comparison of agent and expert judgment. Prior exposure to the set,
including summaries, is recorded, and the current issue's hash is frozen first. In a
revision pass, the reviewer corrects this set. That is faster and starts from the agent's
framing, and the result is recorded as agent-drafted with human revision events.
