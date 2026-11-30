# Deviation 1: tightening after Astra's second read

**25 November 2026, evening. Recorded while the blind stage was running under the v0.2 freeze.**
Written by Flame Johnson. The superseded freeze is kept as `FREEZE-v0.2-*.json`.

## What prompted it

Astra's second read (`ASTRA-REVIEW-R2-25NOV2026.md`) found that six of its ten earlier
findings were resolved and four only partly. It also found new defects in the revision. None
concerns the blind stage's requests, which Astra inspected (all 90): they carry public
packets and source bundles only, with no private judgment field or plant identifier. The
blind prompts, system prompt and bundles are unchanged by this deviation, so blind results
keep their request hashes and stay valid if they pass the stricter schema below.

## Changes

| Astra R2 finding | Change |
|---|---|
| Cap subtracted the run's plan (44.585), not its enforceable stop (45): worst case 50.40 combined | `panel_cap()` subtracts the larger of the run's operational cap and its commitment. Under the standing authorization the panel cap falls from 5.40 to **4.99**. |
| Later stages had no enforcement of "awaits authorization" | `AUTHORIZATION.json` lists `panel_stages_authorized`; every stage refuses unless named. Today: `blind` only. |
| Nested records and audits without `errors` passed validation; `{"identified": true}` passed with no evidence | Deep schema checks for every stage. `read_valid` re-validates on read instead of trusting a stored flag. |
| A judge could award catches the audit never made | A catch now needs the judge's quoted evidence to appear **verbatim** in the panelist's blocking-level errors, or a disposition flag where the plant flipped the disposition. A `sound` audit can never yield a catch. |
| Non-429 4xx failures were settled at zero without a receipt | No failed POST is settled at zero. An unknown charge keeps its full reservation. Only a refusal before any POST is zeroed. |
| A retry that could not reserve lost the failure record | The record is written in a `finally` block on every path, including a budget stop. |
| No gate decision; an upheld minor paraphrase objection still read as confirmed | Any upheld paraphrase objection, of any severity, needs repair (G1). The summary states G1 to G4 and an overall `gate_passed`. |
| No penalty for shotgun allegations | The summary reports each panelist's **audit precision** on real entries: blocking objections raised, upheld and rejected in cross-examination. It is shown beside the catch rate. |
| Key-only repairs would reuse the blind verdict | Intended, and now stated: the blind question does not depend on the key, so a key-only repair is re-audited and re-cross-examined. The blind stage reruns only when the packet changes, which changes its request hash automatically. Repair rounds will carry a round suffix on their item ids. The lifecycle is implemented when the first repair is needed. |
| The protocol's claim that plants test "regulatory reading, not consistency reading" was too strong | Withdrawn. A wrong key entry quotes the packet in its `basis`, so a plant that contradicts the packet also contradicts its own basis (K01 does). The catch rate measures recovery of a known defect, not general regulatory sensitivity. |

## Money

As of this note the panel ledger stood at about USD 1.4 settled. The blind stage's expected
total is about USD 3.1, inside the corrected cap of USD 4.99. Together with the run's USD 45
stop, that keeps total exposure strictly below the written USD 50.
