# Regulatory review of the synthetic MVP handoff

Reviewer: TV-4 source-verification agent. Date: 18 November 2026 ET / 19 November UTC. **Disposition: suitable for bounded synthetic engineering implementation with the corrections below; no qualified human approval or clinically validated gold.**

Reviewed the full ten-entry [Flame JSON](flame-synthetic-feedback-18NOV2026/synthetic-pattern-feedback-flame-18NOV2026.json), its README, and 16 primary-source records. The [research memo](../research/synthetic-mvp-sources.md) gives the authoritative URLs, exact locators, proposed constructions and retrieval caveats; the [JSON register](../research/synthetic-mvp-sources.json) supplies machine-readable provenance. No old registry, core code or approval records were changed. This is not a review of a final generated corpus, runner, result report, or deployment.

## Corrections required before freezing examples

1. **D01 must show the conversion direction.** A salt/base mismatch can cause an underdose or an overdose. Declare a fictional factor, stock basis, intended dose and dossier-supported interval. Keep that interval a synthetic premise; the FDA starting-dose guidance is not authority for a maximum trial dose. The research memo contains a self-consistent double-conversion example.
2. **D02 must not equate shorter accumulated stability with blanket support for longer use.** A rolling program is a defensible construction only when present use stays inside the documented support window and applicable container, storage and in-use conditions, with data-dependent extensions and enforceable controls. A twelve-month calendar is not necessarily twelve-month-old drug; a future commitment alone is not evidence for today's unsupported use.
3. **N01 must bind the claim to the prespecified procedure.** Use H1 = 0.06, H2 = 0.01, two hypotheses and familywise alpha 0.05. Fixed sequence H1→H2 does not permit a confirmatory H2 success after H1 fails. Prospectively specified Holm does permit H2 at 0.025. A post-result switch is not the near miss. Avoid alpha-sum tests and unconditional one-sided/two-sided equivalence.
4. **Nonclinical duration must concern actual dosing.** Limit this added family to conventional small molecules in adult healthy volunteers. Distinguish 84 days of dosing from 14 days of dosing plus 70 days of follow-up. Describe absent duration support as a scoped concern, not an automatic legal violation, certain injury or actual FDA hold. Do not generalize from this family to oncology or biotechnology products.
5. **AI independence must separate patient leakage, reuse of test data and site overlap.** The FDA lifecycle document remains a January 2025 draft at retrieval. Same-site evaluation alone is not proof of patient leakage. Patient-disjoint and sequestered local evaluation does not establish broad external generalization. A narrower indication cannot undo contaminated testing, and leakage does not prove a particular measured bias.
6. **Other families need bounded conclusions.** A verified configuration lockout can address a specific IDE mismatch; a promise cannot. Benign revision examples must preserve relevant packaging/performance attributes. Worst-case bridges need a stated mechanism. Prespecified missing-data handling is not automatically adequate. Q5E does not require observed clinical harm before significant quality differences can establish non-comparability.

These guardrails were sent directly to the renderer agent. They are changes to the proposed answer logic, not editorial preferences. If a rendered packet contradicts them, its expected answer should remain unfrozen until corrected.

## Provenance and unresolved limits

All ten patterns remain AI-proposed. The handoff's user-entered origin label on proposed additions does not establish human authorship. No identity verification, expert reading, independent gold approval, source-to-case clinical validation, or human approval gate was satisfied by this review.

The selected numerical limits, conversion factor, product characteristics, chronology, claims and evidence availability are engineering assumptions. They must be explicit within the relevant public packet; hidden private rationale cannot rescue an underspecified question. A passing response to a seeded issue does not imply that the source dossier is defect-free. Unadjudicated findings on an unknown baseline are not automatically false positives.

Source text was inspected through web extraction; no byte-level archive or PDF visual-layout verification is claimed. The 16 records are additions for this MVP task, not a replacement or a claimed new total for the older source inventory. No inference calls were made by this lane.

Before a publication claim about regulatory review capability, obtain independent qualified review of the generated wording, applicability, near misses and expected answers. Source verification and internal arithmetic checks cannot substitute for that review.

## Addendum — narrow review of generated cases

After the renderer landed, inspected its D01, D02, N01, NC01 and AI01 definitions and all **15 corresponding generated public packets with private dispositions**: five supported, five inadequate and five not-evidenced. No material source contradiction or answer-changing underspecification was identified within these bounded questions.

- D01 now distinguishes 5 mL delivering the stipulated 50 mg base from the erroneous 6.25 mL delivering 62.5 mg base. The fictional 55 mg support premise is public; the unavailable-strength-basis variant does not assert an overdose.
- D02 explicitly matches the intended dilution, bag, room-temperature condition and 24-hour duration in the supported variant. Its lot-age gate prevents the twelve-month calendar from becoming an unconditional shelf-life claim. The other variants distinguish inapplicable completed evidence from an unavailable result.
- N01 keeps the p-values fixed and binds the H2 conclusion to prospectively specified Holm versus H1-first fixed sequence. Its missing-appendix variant does not invent a procedure.
- NC01 distinguishes two weeks of dosing plus ten weeks of observation from twelve weeks of dosing, against stipulated four-week rat/dog support and an explicitly bounded small-molecule healthy-volunteer scope. The conclusion concerns duration support, not comprehensive nonclinical adequacy.
- AI01 distinguishes thirty shared patients from patient-disjoint, sequestered, later same-site testing of a frozen model. The claim is limited to the stated settings, and neither inflated metrics nor an FDA decision is inferred.

The generated records retain agent-proposed origin and pending human validation. This addendum does not expand the review to the other five rendered families, code security, scoring validity, or expert adjudication. No renderer or data files were edited by this reviewer. The read-only inspection also checked the 15 case-to-route assignments and the provenance fields; this was not a run of the unit-test suite.

Artifacts at inspection (SHA-256):

| File | SHA-256 |
|---|---|
| `src/fda_bench/synthetic_mvp.py` | `f26d0d5aff0733cf7e6c0e4e46de4d679684dcd6742bf228d9020a757eb28065` |
| `mvp/data/public-packets.jsonl` | `53ad0d1bd6d005bac7bf9bad2b9f04602b9b8b60d1587652dcff469a62ed7833` |
| `mvp/data/private-gold.jsonl` | `3f1fa0cbf5506cd075668d3756a2a4ff21bcb551e530ef73e0d1fde9244f1006` |

