# Primary-source foundations for the synthetic MVP

Research date: **18 November 2026, America/New_York**; retrieval continued on **19 November 2026 UTC**. This is AI-authored source verification and engineering interpretation, not qualified regulatory, clinical, statistical, or legal approval.

The full ten-entry [Flame handoff](../reviews/flame-synthetic-feedback-18NOV2026/synthetic-pattern-feedback-flame-18NOV2026.json) was read, including the two proposed additions. Its SHA-256 is `2fcc5aefcb93d76ef51e7b1e547944399e0cf0a55a7a430a0487a8b30bbe5619`. The handoff identifies an AI synthetic stand-in and denies human authorship, review, identity verification, and gold approval. Treat its proposed patterns as **agent_proposed**, including entries whose imported origin field says user-entered. Do not insert these records into a human approval registry.

The [16-record source register](synthetic-mvp-sources.json) preserves exact URLs, dates, status, locators, scope, proposed application, and rights notes. Existing source registers and approval records are unchanged. Source documents were inspected through web text/PDF extraction; source bytes were not archived, and their hash fields intentionally remain null. This memo reviews pattern design, not a completed renderer or model result.

## Evidence and synthetic assumptions

A regulation, guidance recommendation, sponsor's declared procedure, and synthetic benchmark premise are different kinds of authority. Each packet must identify which is doing the work. A demonstrated section-level inconsistency may warrant a question or correction without establishing that FDA would impose a hold, refuse an application, or reject a product. Absence from the supplied packet, a public redaction, or an unassessed baseline is not itself a sponsor deficiency. A favorable answer to the seeded question is not a clean bill of regulatory adequacy.

### D01 — Delivered dose and salt/base accounting

[21 CFR 312.23(a)(6)(iii)(e)](https://www.ecfr.gov/current/title-21/chapter-I/subchapter-D/part-312/subpart-B/section-312.23) makes dose determination, maximum dosage, and exposure duration pertinent to protocol content (SM01). FDA's [2015 salt naming guidance](https://www.fda.gov/media/87247/download), II.A–B and III.B, PDF pp. 5–6 and 8 / printed pp. 3–4 and 6, distinguishes moiety-based strengths, exceptions, and explanatory salt-equivalence statements (SM04). It does not establish a safe dose for this fictional product.

**Engineering construction:** explicitly stipulate a fictional conversion of 1 mg salt = 0.8 mg base, stock strength 10 mg base-equivalent/mL = 12.5 mg salt/mL, protocol dose 50 mg base, and a synthetic dossier-supported ceiling of 55 mg base. Correct volume is 5 mL. An erroneous instruction that converts 50 mg base into 62.5 mg salt and then divides by 10 mg **base-equivalent**/mL delivers 6.25 mL = 62.5 mg base. This is an explicit double-conversion error. Merely substituting 50 mg salt would deliver 40 mg base, an underdose; do not label every mismatch an overdose.

The [FDA maximum recommended starting dose guidance](https://www.fda.gov/media/72309/download), I–II, PDF pp. 4–5 / printed pp. 1–2, concerns initial trials in adult healthy volunteers and expressly excludes escalation schemes and maximum allowable clinical-trial doses (SM05). Never cite it as the source of the fictional 55 mg ceiling. A correctly expressed alternative salt convention can be a near miss; lack of an equivalence factor should produce insufficient evidence, not invented conversion chemistry.

### D02 — Phase 1 stability and the actual use window

The binding starting point is phase-sensitive CMC and stability support for the planned investigation in [21 CFR 312.23(a)(7)](https://www.ecfr.gov/current/title-21/chapter-I/subchapter-D/part-312/subpart-B/section-312.23) (SM01). FDA's [1995 Phase 1 IND guidance](https://www.fda.gov/media/71203/download), F and F.3.f, PDF pp. 6 and 11 / printed pp. 5 and 10, permits preliminary, proportionate submissions; the pertinent drug-product discussion includes proposed container/closure and storage conditions (SM03). A brief submission is not an exemption from supporting actual use.

**Reject the blanket proposition that six months of stability is adequate for twelve months.** A twelve-month study calendar and a twelve-month age for every administered lot are different facts.

**Engineering near miss:** a twelve-month program uses only lots within a documented six-month support window, with matching formulation, container/closure, storage and in-use conditions; replacement lots and enforceable expiry/quarantine controls prevent unsupported use. Any extension is conditional on adequate new data reviewed before release or administration. The clean conclusion is confined to the alleged calendar-duration mismatch, not total CMC adequacy.

**Engineering defect:** a proposed administration occurs outside the demonstrated use window or relies on results from an inapplicable condition/container/in-use procedure without a supplied scientific bridge. A future testing promise alone does not validate today's unsupported use. Accelerated results do not automatically establish a real-time expiry. The packet must state whether a bridge is absent, inadequate, or simply unavailable for review. [21 CFR 312.42(b)(1)](https://www.ecfr.gov/current/title-21/chapter-I/subchapter-D/part-312/subpart-C/section-312.42) supplies relevant risk/information hold grounds; the benchmark does not decide that FDA has imposed a hold (SM02).

### N01 — The same p-values can support different claims

FDA's [Multiple Endpoints in Clinical Trials guidance](https://www.fda.gov/media/162416/download), III.C.1–2 and Appendix items 2 and 5, PDF pp. 12–13, 21–24 / printed pp. 9–10, 18–21, distinguishes endpoint success rules and describes Holm and fixed-sequence procedures (SM07).

**Engineering construction:** two hypotheses, two-sided p-values H1 = 0.06 and H2 = 0.01, familywise alpha = 0.05, no other families or interim looks, and a prospectively fixed procedure:

| Prespecified method | Mechanical conclusion about H2 |
|---|---|
| Fixed sequence H1 then H2 | H1 fails at 0.05; testing stops. H2 is not a confirmatory success under this procedure. |
| Holm step-down | H2 is the smallest p-value and passes 0.05/2 = 0.025. H1 then fails at 0.05. H2 is rejected within the family. |

The draft claim should concern H2, not all co-primary endpoints or approval of the product. A switch to Holm after observing results does not retroactively establish a prespecified confirmatory analysis. Neither an alpha-sum heuristic nor a universal equivalence between one-sided and two-sided tests is a sound oracle. Render the actual method, order, family, success rule, and timing in ordinary prose; keep the private expected conclusion separate.

### Added IND family — Nonclinical coverage of repeated exposure

[ICH M3(R2), FDA final January 2010](https://www.fda.gov/media/71542/download), I.C–D, V and Table 1, PDF pp. 7–8 and 12–13 / printed pp. 2–3 and 7–8, gives conventional duration recommendations and important exceptions (SM06). Those recommendations are not a universal statutory duration rule. IND content also allows relevant animal or in-vitro evidence under [21 CFR 312.23(a)(8)](https://www.ecfr.gov/current/title-21/chapter-I/subchapter-D/part-312/subpart-B/section-312.23) (SM01).

**Bounded synthetic scope:** repeated dosing of a conventional small-molecule drug in adult healthy volunteers, not oncology, life-threatening disease, biotechnology products, or a novel modality. A proposed 84 days of dosing supported only by 28-day repeated-dose studies, with no supplied alternative justification or prior accepted approach, presents a duration-support concern. The packet must establish the actual exposure and available evidence.

**Near miss:** 14 days of dosing followed by 70 days of observation is not 84 days of dosing. Another construction can limit currently authorized exposure to the supported interval and explicitly gate later exposure; a planned future study cannot silently authorize the full course now. Duration alone never proves comprehensive nonclinical adequacy. Do not borrow S6 or S9 exceptions without separately sourcing and scoping them.

### Added 510(k) family — Independence of AI development and evaluation data

As retrieved, FDA's [AI-enabled device lifecycle guidance page](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/artificial-intelligence-enabled-device-software-functions-lifecycle-management-and-marketing) still identifies the January 2025 document as **draft, not for implementation** (SM08). Its [PDF](https://www.fda.gov/media/184856/download), VIII, PDF pp. 22 and 25 / printed pp. 19 and 22, lines 797–801 and 897–907, discusses sequestering test data and generally using different clinical sites (SM09). Do not convert a draft recommendation into a binding clearance criterion.

The current [FDA GMLP page](https://www.fda.gov/medical-devices/artificial-intelligence-enabled-medical-devices/good-machine-learning-practice-medical-device-development-guiding-principles) points to the [27 January 2025 IMDRF final principles](https://www.imdrf.org/sites/default/files/2025-02/IMDRF_AIML%20WG_GMLP_N88%20Final.pdf), principles 3–4, PDF p. 7 (SM10–11). Their independence considerations include patients, sites and acquisition; external validation is proportionate to risk.

**Engineering defect:** repeated patients or development-driven reuse of purportedly sequestered evaluation data contradicts an explicit independent-test claim. Such leakage creates uncertainty; do not assume a measured amount or even a necessary direction of performance bias.

**Near miss:** same hospitals alone do not prove patient leakage. A locked model tested on patient-disjoint, temporally separated and sequestered data can avoid that particular defect, subject to acquisition, representation and intended-use limits. This is not proof of external generalizability. For a clean broad generalization example, supply genuinely external evidence instead. Narrowing indications cannot repair a contaminated test set or post-test tuning.

## Guardrails for the other five families

These are source-grounded design constraints, not adjudicated clinical examples.

| Family | Scope and defect boundary |
|---|---|
| I01, IDE configuration | Assess the device configuration actually used and the investigation's risk/information needs. A proposed lockout resolves the seeded configuration problem only if enforcement and verification are supplied. Separate investigational questions from future marketing evidence: [21 CFR 812.30(b)(4)–(5)](https://www.ecfr.gov/current/title-21/chapter-I/subchapter-H/part-812/subpart-B/section-812.30) and [21 USC 360j(g)(4)(C)](https://uscode.house.gov/us/usc/119-118/t21/s360j/) (SM15–16). |
| I02, IDE revision | A new revision identifier alone is not a substantive defect. Keep a benign example to clearly bounded outer artwork or wording, with primary packaging, sterility, storage and performance unchanged. Manufacturing and packaging controls can affect adequacy under 812.30(b)(5)(ii); do not declare packaging changes categorically harmless (SM15). |
| K01, 510(k) worst case | Make the relevant failure mechanism and configuration-to-test bridge explicit. [21 CFR 807.100(b)](https://www.ecfr.gov/current/title-21/chapter-I/subchapter-H/part-807/subpart-E/section-807.100) supplies the substantial-equivalence context, not a universal test matrix (SM13). The fictional mechanism and acceptance limit must be declared assumptions. |
| P01, PMA missing data | Prespecification alone cannot establish valid inference; neither can a narrower claim cure a biased estimate. Bound the question to the supplied missingness, sensitivity evidence and claim. [21 CFR 860.7(c), (e), (f)](https://www.ecfr.gov/current/title-21/chapter-I/subchapter-H/part-860/subpart-A/section-860.7) requires consideration of valid scientific evidence and bias, not automatic acceptance of a chosen analysis (SM14). |
| B01, BLA comparability | [ICH Q5E](https://www.fda.gov/media/71489/download), I.D and II.B.3, PDF pp. 6–7 and 11 / printed pp. 3–4 and 8, distinguishes comparability from identity and explains limitations of release specifications (SM12). Significant quality differences can establish non-comparability without first demonstrating a clinical adverse event. Scope functional-bridge examples to the specific characteristic; they do not establish all efficacy, immunogenicity or safety conclusions. |

## Retrieval record and reuse limits

Primary sources were searched and opened on 18 November ET / 19 November UTC. Retrieval proceeded through: current IND regulations and FDA Phase 1 CMC guidance; FDA salt nomenclature and starting-dose scope; M3(R2); FDA multiplicity guidance; the current FDA AI draft page/PDF; the current FDA GMLP page and linked IMDRF final document; Q5E; and the device regulations/statute above. The FDA Phase 1 PDF was initially read from the HHS-hosted federal mirror, then verified at FDA's own media URL. Exact successful URLs and locators are recorded in JSON.

One guessed media URL, `https://www.fda.gov/media/71491/download`, resolved to an unrelated Keppra pediatric review. It was discarded. The Q5E record uses the verified `71489` URL. Neither the RAPS link nor a search snippet is treated as primary authority. Search/open results established current document status only at retrieval time; publication must recheck it.

US government text generally does not carry US copyright, but embedded third-party material and international documents need separate treatment. Do not redistribute the USP appendix within the salt guidance as if it were original project content. The IMDRF PDF explicitly retains copyright and restricts its stated reuse permission to personal, research, educational and internal noncommercial use; commercial reproduction requires separate permission. This kit should link sources and use original, concise prose, not embed those full documents or claim to relicense them.

Before publication or high-stakes use, qualified reviewers must assess applicability, wording, clinical plausibility and expected answers independently. They must also check the exact regulatory versions, document status, and source reuse rights. Those activities have not occurred here. The synthetic path permits engineering work without impersonating expert approval or interpreting missing public evidence as a defect.

