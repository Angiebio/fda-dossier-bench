# Deviation 2: repair round 1

**26 November 2026. Written after round 1 completed and before round 2 ran.**
Written by Flame Johnson. The superseded freeze is kept as `FREEZE-v0.3-*.json`, and the round-1
summary as `results/panel-summary-round1.json`.

## Round 1 result (frozen rules, all 30 cases)

| Gate | Result |
|---|---|
| G1 sources | **failed**: paraphrase objections upheld in seven families |
| G2 computations | passed, 10 of 10 |
| G3 sensitivity | **passed, 8 of 10 plants caught** (missed: AI01 principle-as-mandate, I02 overreach, each identified by one panelist) |
| G4 key | **failed**: 20 cases need repair, 10 confirmed with objections rejected, none contested yet |

- **Blind review:** 28 of 30 cases unanimous with the key; both dissents rejected in cross-examination.
- **Disposition controls:** 0 of 30 panel votes disputed a code-verified disposition.
- **Audit precision:** every blocking flag a panelist raised on a real entry was upheld (Grok 2 of 2, GLM 1 of 1; Mistral raised none).
- **Rejected objections:** 76 of the 85 packet-defect objections, 5 paraphrase objections and both dissents.

## What was repaired

`repairs/APPLIED-ROUND1-26NOV2026.json` lists every change and its objection. In short:

- **Seven paraphrases rewritten** (AI01, D01, I01, K01, N01, NC01, P01). Sentences after
  "Paraphrase:" now keep the source's own modality and scope. Interpretive framing the scenario
  needs is labeled "Scenario premise, not source text".
- **B01 answer key:** the family's shared `limits` line said "the candidate conclusion is that
  the supplied bridge is not established", which contradicted the supported entry. All three
  panelists upheld it as blocking. It is now variant-neutral. This was a real answer-key defect.
- **AI01 answer key:** the second accepted remedy named a claim the sponsor never made.
- **Packet clarifications (blocking, 2 of 3):**
  - B01-supported identifies its lots as representative and ties the result to prespecified ranges.
  - I01 says the verified controller build is the one the released programmer runs.
  - P01 says what the 80 percent result is offered to support.
- **One upheld minor objection was not applied** (D02-supported, age of the bag-study material).
  The text would break TV-4's word-ratio bound, which guards against length leakage, and the
  raiser judged it non-decisive.

Every repair kept TV-4's construction checks: packet ids, matched structure, length bounds and
the leakage diagnostic. 22 packets changed and 8 did not. 127 tests and 10 oracle checks pass.

## Code changes

- `panel.py` v0.4: `audit --exclude-plants`. The planted entries were a one-time sensitivity
  measurement on the round-1 corpus. Re-auditing them after their packets changed would measure
  something else. The runtime path no longer requires `LOCALAPPDATA`.
- `panel_cross.py` v0.4: G3 reads the plants from the round-1 summary. Cases that needed repair
  in round 1 end as **repaired** (they pass a fresh round) or **contested** (they do not).

## Round 2

A changed packet changes every request that contains it, so the fresh round is automatic.
Blind reruns for the 22 changed packets. Audit reruns for every real entry whose packet or key
view changed. Cross-examination covers every new objection. The 8 unchanged cases keep their
round-1 results, which are still bound to identical requests. No case gets a second repair
attempt: anything still failing after round 2 is contested.
