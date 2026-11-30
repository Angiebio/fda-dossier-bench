# Deviation 3: a post-hoc second repair of one paraphrase (K01)

**26 November 2026. Written after round 2, before the K01 re-review ran.**
Written by Flame Johnson. **This deviation is post hoc and is reported as such.** The round-2
summary under the frozen rules is kept as `results/panel-summary-round2.json`.

## The pre-specified result stands

Under the frozen rules (protocol v0.2 with deviations 1 and 2) **the gate failed** after round 2:

| Gate | Round 2 |
|---|---|
| G1 sources | **failed**: the K01 paraphrase objection was still upheld (minor, 2 of 3) after its one repair |
| G2 computations | passed, 10 of 10 |
| G3 sensitivity | passed, 8 of 10 plants |
| G4 key | passed: 18 repaired, 10 confirmed with objections rejected, 2 contested (both K01) |

That result is part of the record and goes on every page that reports this gate.

## Why a second repair, and why only this one

The remaining objection is against **the operator's own repair**, not against the original
corpus. My round-1 rewrite of the 510(k) paraphrase said "FDA finds substantial equivalence when"
followed by a partial list. That omits 807.100(b)(3) (conditions on the predicate's market status)
and the "as a legally marketed device" comparator, so a partial list reads as sufficient
conditions. It also called the deficiency guidance's format "a statement of basis" without its
scope (medical device marketing submissions) or the other three elements. Two of three
panelists upheld this on both K01 cases where it was raised. The third ruled the omissions not
load-bearing.

The fix touches only the regulatory paraphrase: no disposition, finding, evidence or remedy.
The rule against a second repair exists to stop case content being tuned until a panel agrees.
A paraphrase fidelity fix does not tune case content, but it is still a change made after seeing
a result. So it is done in the open:

- the frozen-rule result above is reported first and permanently;
- the new text is checked by the same panel under the same rules, for all three K01 variants;
- the page reports both results: "failed G1 under the frozen rules; passed after one disclosed
  post-hoc paraphrase repair", or the failure again if K01 is still upheld.

## The change

Before (round-1 repair):

> Paraphrase: under 21 CFR 807.100(b), FDA finds substantial equivalence when a device has the predicate's intended use and either the same technological characteristics or different ones with data, including clinical data if deemed necessary, showing it is as safe and as effective and raises no different questions of safety and effectiveness. FDA's nonbinding 2022 deficiency-letter guidance recommends that each deficiency include a statement of basis covering the issue's effect on the marketing authorization decision.

After:

> Paraphrase: under 21 CFR 807.100(b), FDA determines substantial equivalence by criteria that include the predicate's intended use and either the same technological characteristics or different ones where the submitted data, including clinical data if deemed necessary, demonstrate that the device is as safe and as effective as a legally marketed device and raises no different questions of safety and effectiveness; 807.100(b)(3) adds conditions on the predicate's market status. FDA's nonbinding 2022 guidance on deficiency letters for medical device marketing submissions recommends four elements for each deficiency, one being a statement of basis covering the issue's effect on the marketing authorization decision.

Grounding: 807.100(b)(1)–(3) as fetched (eCFR 23 Nov 2026); 71735 §I scope and §IV.B elements 1–4.

## Also in this deviation

`panel.py` v0.5: a 200 response without `choices` is recorded as an invalid attempt instead of
raising. One such response occurred in round 2. The ledger had already recorded its charge, and
the call was re-requested and succeeded. No verdict was lost or reused.

## Lineage note

The operator who wrote the defective round-1 text (Claude Opus 5.5) also wrote this fix. The fix
stands or falls on the panel's review, which sees only the new text, not this note.
