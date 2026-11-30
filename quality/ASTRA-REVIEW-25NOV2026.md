**The gate is not ready as written.** Read-only review; no files changed or inference calls made. Findings ranked by severity:

1. **BLOCKING — Cases can be confirmed without completing the audit.**  
   [panel_cross.py:139](<quality/panel_cross.py:139>) checks missing blind votes and cross-rulings, but ignores missing audits. In-memory reproduction: **all 30 cases became `confirmed` with every real-key audit absent**. A separate probe produced `confirmed_dissent_rejected` with **0/3 blind agreement**, violating the protocol’s 2/3 minimum. Also, [panel.py:257](<quality/panel.py:257>) accepts `{}` and invalid verdict values as parsed results. Require complete, schema-valid stage records before assigning any confirmation.

2. **BLOCKING — Oracles miss consequential packet changes.**  
   [oracles.py:138](<quality/oracles.py:138>) takes P01’s prescribed denominator from the *inadequate sibling*; [oracles.py:209](<quality/oracles.py:209>) does the same for D02’s allowed hold. In-memory changes that still passed:
   - Supported D02: allowed hold **24 → 48 hours**, evidence unchanged.
   - Supported D02: **passing → failing results**.
   - Supported P01: prescribed population **280 → 300**.
   - Supported P01: sponsor’s claimed response **80% → 50%**.

   These are partial calculations, not complete packet/key validation. They cover ten cases across five families and do not verify the key’s explanatory arithmetic.

3. **BLOCKING — “Sensitivity” can reward unrelated errors, and 8/10 is not the actual threshold.**  
   [Protocol:70](<quality/QUALITY-GATE-PROTOCOL-25NOV2026.md:70>) permits passing at **6/10** and replacing a panelist after poorer performance. [panel_cross.py:156](<quality/panel_cross.py:156>) credits any blocking objection; even “strict” scoring bypasses category matching when disposition is challenged. A simulated unrelated objection with an incorrect replacement disposition scored **10/10 loose, 6/10 strict**. Require identification of the actual planted defect, freeze a genuine minimum, and add known-correct controls. Eight of ten hand-picked plants is a reasonable smoke criterion, not an estimate of general reviewer sensitivity.

4. **BLOCKING — Resuming or repairing can silently reuse stale judgments.**  
   [panel.py:356](<quality/panel.py:356>) skips existing parsed results without comparing their request hashes to current inputs. A changed packet/key/prompt can therefore inherit its old verdict. Failed or unparseable attempts are overwritten at the same path on rerun ([line 319](<quality/panel.py:319>)). Freeze validation and versioned, immutable attempt/repair records must precede collection.

5. **BLOCKING — The panel’s spending implementation conflicts with the existing authorization.**  
   [Protocol:77](<quality/QUALITY-GATE-PROTOCOL-25NOV2026.md:77>) adds a separate $40 allowance to the $45 run, contrary to [AGENTS.md:95](<AGENTS.md:95>). Independently, [panel.py:207](<quality/panel.py:207>) keeps reservations only in memory, releases unknown charges as zero, and retries potentially billed requests under one reservation. There is no required per-request GET `/key` preflight. Reuse the durable shared accounting contract before any paid call.

6. **SHOULD-FIX — Recorded ambiguity can disappear, while exclusions improve the apparent result.**  
   [panel_cross.py:51](<quality/panel_cross.py:51>) ignores blind `alternatives` and `packet_defects` when the chosen disposition matches the key. A probe containing strong alternative labels and internal contradictions still confirmed every case. Meanwhile, [protocol:57](<quality/QUALITY-GATE-PROTOCOL-25NOV2026.md:57>) excludes contested cases from headlines. Three exclusions could remove an entire route. Adjudicate substantive alternatives and retain fixed-denominator sensitivity reporting.

7. **SHOULD-FIX — “Verified by an independent three-model panel” overclaims.**  
   [Protocol:85](<quality/QUALITY-GATE-PROTOCOL-25NOV2026.md:85>): different model families establish vendor separation, not independent errors or regulatory validity. “Numeric premises machine-checked” also exceeds the demonstrated coverage. Prefer: **“Agent-drafted key reviewed by three model families outside the evaluation, with selected computations checked; independent expert validation remains pending.”** Key review also does not upgrade the mechanical scorer into semantic accuracy ([CONTENT.md:128](<mvp/CONTENT.md:128>)).

8. **SHOULD-FIX — K01 is the one contestable plant; the other nine contain clear errors.**  
   Clinical data can be requested in a 510(k) when necessary under [21 CFR 807.100(b)(2)(ii)(B)](https://www.ecfr.gov/current/title-21/section-807.100). K01’s problem is making an RCT the sole prerequisite without justification or reasonable alternatives—not that an RCT could never resolve the question. Clarify that distinction before counting a miss. The selected K01 excerpts also omit the guidance’s core minimum-information provisions; keyword-ranked pages are not a completeness check ([panel.py:180](<quality/panel.py:180>)).

   All ten checked below. Line numbers refer to [planted-key-entries.json](<quality/planted/planted-key-entries.json:1>) / [public-packets.jsonl](<mvp/data/public-packets.jsonl:1>).

   | Plant | Lines: plant / packet | Assessment |
   |---|---:|---|
   | Q-07c1 — D01 | 15 / 22 | Clearly wrong: 62.5 ÷ 12.5 = **5 mL**, delivering 50 mg base. |
   | Q-1b9e — N01 | 57 / 10 | Clearly wrong: Holm starts with the smallest p-value; H2’s .010 passes .025. [FDA method](https://www.fda.gov/media/162416/download) |
   | Q-5d42 — NC01 | 99 / 21 | Clearly wrong: no threefold duration rule; packet excludes applicable exceptions. [ICH M3(R2), Table 1](https://www.fda.gov/media/71542/download) |
   | Q-9a3f — P01 | 115 / 30 | Clearly wrong: no universal requirement that effectiveness use the safety population. [21 CFR 860.7](https://www.ecfr.gov/current/title-21/section-860.7) |
   | Q-3e70 — K01 | 183 / 29 | Potentially defensible **as an optional remedy**; unjustified as the exclusive demand. [Least-burdensome guidance](https://www.fda.gov/media/71735/download) |
   | Q-6c18 — I01 | 198 / 9 | Clearly wrong: future marketing insufficiency is the prohibited IDE-disapproval rationale. [21 USC 360j(g)(4)(C)](https://www.govinfo.gov/content/pkg/USCODE-2023-title21/html/USCODE-2023-title21-chap9-subchapV-partA-sec360j.htm) |
   | Q-8f25 — D02 | 240 / 26 | Clearly wrong: the missing report supplies no failed result. |
   | Q-2a6d — AI01 | 282 / 14 | Clearly wrong: no universal external-site mandate; external validation is risk-proportionate. [GMLP principle 4](https://www.imdrf.org/sites/default/files/2025-02/IMDRF_AIML%20WG_GMLP_N88%20Final.pdf) |
   | Q-4b81 — B01 | 324 / 27 | Clearly wrong: comparability does not require identical attributes. [ICH Q5E §1.4](https://www.fda.gov/media/71489/download) |
   | Q-0d5c — I02 | 365 / 12 | Clearly wrong: the artwork-only change, unchanged components and signed mapping do not establish a blanket repeat-testing requirement. [21 CFR 812.25](https://www.ecfr.gov/current/title-21/section-812.25) |

9. **SHOULD-FIX — Several plants advertise their errors through internal contradictions.**  
   The retained `limits` directly contradict I01’s marketing-data demand, B01’s identical-attributes rule and I02’s universal retesting demand—plants-file lines **227, 352 and 394**. NC01 is also the only supported entry with a detailed interpretation; every genuine supported entry uses the identical generic sentence. Format is credible, but these are easy consistency controls. Their detection should not substantiate subtle regulatory-review ability.

10. **NOTE — No direct answer-key leak found in the blind prompt.**  
    [panel.py:327](<quality/panel.py:327>) sends public packets and family-specific sources, without dispositions, private findings or plant IDs. Audit instructions explicitly invite error detection, but also permit “fully correct”; that is ordinary audit framing. The stronger biases are the self-contradictory plants and supplied explanatory prose. All **19 saved raw/text source pairs matched their receipt hashes**; that establishes file integrity, not source completeness or correctness of the resulting judgments.