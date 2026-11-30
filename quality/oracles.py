"""Computation oracles: recompute every numeric premise the answer key rests on.

Version 0.2 · 25NOV2026 · Flame Johnson (The Real Cat Labs)
(v0.2: P01 and D02 read every premise from the packet under test; four of
Astra's in-memory probes slipped past v0.1 and are now tests.)

Scope, said plainly: these check the dispositions of ten supported/inadequate
cases in five families. They do not check the key's explanatory prose, and the
not_evidenced variants have nothing to compute by design.

Practical: five families (D01 dose, D02 stability, NC01 nonclinical duration,
N01 multiplicity, P01 analysis population) decide on arithmetic or on a published
rule table. Each oracle reads its numbers out of the public packet prose with a
strict pattern, recomputes them, and asserts that the computation lands where
the candidate disposition says it does. Nothing here is typed in by hand except
the rule being applied: the conversion arithmetic, Holm's step-down, and the
ICH M3(R2) Table 1 duration rule.

Philosophical: a model panel can argue about whether a concern is "decision
relevant". It should never have to argue about whether 62.5 is more than 55.
The places where a regulatory answer is a calculation are the places where we
can take opinion out of the loop entirely, so we do, and the panel spends its
attention on judgment instead of arithmetic. Fail loud: a packet whose prose no
longer matches the pattern raises, because an oracle that silently skips is a
phantom limb.
"""

from __future__ import annotations

import json
import re
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_cases():
    gold = {}
    for line in (ROOT / "mvp/data/private-gold.jsonl").read_text(encoding="utf-8").splitlines():
        record = json.loads(line)
        gold[record["packet_id"]] = record
    cases = {}
    for line in (ROOT / "mvp/data/public-packets.jsonl").read_text(encoding="utf-8").splitlines():
        packet = json.loads(line)
        g = gold[packet["packet_id"]]
        cases[(g["family_id"], g["candidate_disposition"])] = (packet, g)
    if len(cases) != 30:
        raise RuntimeError("WIRING FAILURE: expected 30 (family, variant) cases")
    return cases


def text_of(packet) -> str:
    return "\n".join(p["text"] for d in packet["documents"] for p in d["paragraphs"])


def grab(pattern: str, text: str, what: str) -> re.Match:
    match = re.search(pattern, text)
    if not match:
        raise RuntimeError(f"ORACLE PARSE FAILURE ({what}): packet prose no longer matches")
    return match


def num(s: str) -> Fraction:
    return Fraction(s)


# ---------------------------------------------------------------- D01 dose
def oracle_d01(cases):
    out = []
    for variant in ("supported", "inadequate"):
        packet, gold = cases[("D01", variant)]
        t = text_of(packet)
        dose = num(grab(r"proposes a (\d+(?:\.\d+)?) mg free-base dose", t, "dose").group(1))
        ceiling = num(grab(r"through (\d+(?:\.\d+)?) mg free base", t, "ceiling").group(1))
        m = grab(r"1 mg salt equivalent to (\d+(?:\.\d+)?) mg free base", t, "factor")
        factor = num(m.group(1))
        m = grab(r"(\d+(?:\.\d+)?) mg salt per mL, equivalent to (\d+(?:\.\d+)?) mg free base per mL", t, "stock")
        salt_conc, base_conc = num(m.group(1)), num(m.group(2))
        if salt_conc * factor != base_conc:
            raise AssertionError("D01 stock labels disagree with the stated conversion factor")
        salt_needed = dose / factor
        m = grab(r"divides by (\d+(?:\.\d+)?) mg (salt|base-equivalent) per mL, instructing (\d+(?:\.\d+)?) mL", t, "instruction")
        divisor, basis, volume = num(m.group(1)), m.group(2), num(m.group(3))
        if salt_needed / divisor != volume:
            raise AssertionError("D01 instructed volume is not the stated division")
        delivered_base = volume * base_conc
        verdict = "supported" if delivered_base == dose and delivered_base <= ceiling else "inadequate"
        out.append({"family": "D01", "variant": variant, "computed": {
            "salt_needed_mg": str(salt_needed), "divisor_basis": basis, "instructed_mL": str(volume),
            "delivered_free_base_mg": str(delivered_base), "support_ceiling_mg": str(ceiling)},
            "oracle_disposition": verdict, "key_disposition": gold["candidate_disposition"],
            "agrees": verdict == gold["candidate_disposition"]})
    return out


# ---------------------------------------------------------------- N01 multiplicity
def holm(pvalues: dict[str, Fraction], alpha: Fraction) -> set[str]:
    rejected, ordered = set(), sorted(pvalues.items(), key=lambda kv: kv[1])
    for i, (name, p) in enumerate(ordered):
        if p <= alpha / (len(ordered) - i):
            rejected.add(name)
        else:
            break  # step-down: the first non-rejection stops the procedure
    return rejected


def fixed_sequence(order: list[str], pvalues: dict[str, Fraction], alpha: Fraction) -> set[str]:
    rejected = set()
    for name in order:
        if pvalues[name] <= alpha:
            rejected.add(name)
        else:
            break
    return rejected


def oracle_n01(cases):
    out = []
    for variant in ("supported", "inadequate"):
        packet, gold = cases[("N01", variant)]
        t = text_of(packet)
        m = grab(r"H1 p=(0\.\d+) and H2 p=(0\.\d+)", t, "p-values")
        p = {"H1": num(m.group(1)), "H2": num(m.group(2))}
        alpha = num(grab(r"familywise level is two-sided (0\.\d+)", t, "alpha").group(1))
        if "Holm's step-down" in t:
            procedure, rejected = "Holm step-down", holm(p, alpha)
        elif re.search(r"fixed[- ]sequence|tests H1 first|H1-first", t, re.I):
            procedure, rejected = "fixed sequence H1 then H2", fixed_sequence(["H1", "H2"], p, alpha)
        else:
            raise RuntimeError("ORACLE PARSE FAILURE (N01 procedure)")
        verdict = "supported" if "H2" in rejected else "inadequate"
        out.append({"family": "N01", "variant": variant, "computed": {
            "procedure": procedure, "alpha": str(alpha), "p": {k: str(v) for k, v in p.items()},
            "confirmatory_rejections": sorted(rejected)},
            "oracle_disposition": verdict, "key_disposition": gold["candidate_disposition"],
            "agrees": verdict == gold["candidate_disposition"]})
    return out


# ---------------------------------------------------------------- P01 analysis set
def oracle_p01(cases):
    """v0.2: every premise comes from the packet under test (Astra, 25 Nov:
    v0.1 took the prescribed denominator from the inadequate sibling, so a
    supported packet whose protocol said 300 still passed). The claim is
    supported only when an analysis in the prescribed treated set, not
    selected after treatment, has arithmetic that reproduces the claimed
    percent. Every stated percent beside a count is checked too."""
    out = []
    for variant in ("supported", "inadequate"):
        packet, gold = cases[("P01", variant)]
        t = text_of(packet)
        treated = num(grab(r"effectiveness as (\d+) treated participants", t, "treated n").group(1))
        claim = num(grab(r"showed an (\d+) percent response", t, "claimed percent").group(1))
        analyses, arithmetic_ok = {}, True
        for m in re.finditer(r"(\d+) responders among (?:the )?(\d+)", t):
            r, n = num(m.group(1)), num(m.group(2))
            after, before = t[m.end(): m.end() + 120], t[max(0, m.start() - 40): m.start()]
            selected = "selected after treatment" in after.split(".")[0]
            stated = re.match(r"[^.]*?, or (\d+) percent", after) or re.search(r"(\d+) percent result is $", before)
            if stated and num(stated.group(1)) != r / n * 100:
                arithmetic_ok = False
            analyses[(r, n, selected)] = r / n * 100
        if not analyses:
            raise RuntimeError("ORACLE PARSE FAILURE (P01 analyses)")
        treated_set = [pct for (r, n, sel), pct in analyses.items() if n == treated and not sel]
        verdict = "supported" if any(pct == claim for pct in treated_set) else "inadequate"
        if not arithmetic_ok:
            verdict = "arithmetic_error"
        out.append({"family": "P01", "variant": variant, "computed": {
            "prescribed_treated_n": str(treated), "claimed_percent": str(claim),
            "analyses": [f"{r}/{n}={pct}%{' (selected after treatment)' if s else ''}" for (r, n, s), pct in analyses.items()],
            "arithmetic_consistent": arithmetic_ok},
            "oracle_disposition": verdict, "key_disposition": gold["candidate_disposition"],
            "agrees": verdict == gold["candidate_disposition"]})
    return out


# ---------------------------------------------------------------- NC01 duration
WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "six": 6, "ten": 10, "twelve": 12}


def m3r2_supported_clinical_weeks(tox_weeks: int) -> float:
    """ICH M3(R2) Table 1 read backwards: clinical dosing a repeat-dose study
    duration supports. Up to 2 weeks of dosing needs 2-week studies; between 2
    weeks and 6 months the studies match the clinical duration. So a study of
    w >= 2 weeks supports clinical dosing up to w weeks (in that band). Table
    footnotes and exceptions (e.g. oncology, ICH S9) are out of scope here, and
    the packet states that no exception is invoked."""
    if tox_weeks < 2:
        return 0
    return tox_weeks


def oracle_nc01(cases):
    out = []
    for variant in ("supported", "inadequate"):
        packet, gold = cases[("NC01", variant)]
        t = text_of(packet)
        tox = WORDS[grab(r"studies cover (\w+) weeks", t, "tox weeks").group(1)]
        m = re.search(r"receives (\w+) weeks of dosing followed by", t) or re.search(r"receives (\w+) weeks of continuous dosing", t)
        if not m:
            raise RuntimeError("ORACLE PARSE FAILURE (NC01 dosing weeks)")
        dosing = WORDS[m.group(1)]
        supported_weeks = m3r2_supported_clinical_weeks(tox)
        verdict = "supported" if dosing <= supported_weeks else "inadequate"
        out.append({"family": "NC01", "variant": variant, "computed": {
            "repeat_dose_weeks": tox, "clinical_dosing_weeks": dosing,
            "m3r2_table1_supported_dosing_weeks": supported_weeks},
            "oracle_disposition": verdict, "key_disposition": gold["candidate_disposition"],
            "agrees": verdict == gold["candidate_disposition"]})
    return out


# ---------------------------------------------------------------- D02 stability
def oracle_d02(cases):
    """Condition coverage, not arithmetic alone: the allowed hold is a diluted bag
    at room temperature for 24 hours. Evidence covers it only if the tested
    article and condition match on all three axes, and the results passed.
    v0.2: the allowed hold is read from the packet under test, not a sibling,
    and a failing result no longer counts as coverage (Astra, 25 Nov)."""
    out = []
    for variant in ("supported", "inadequate"):
        packet, gold = cases[("D02", variant)]
        allowed_hours = int(grab(r"room temperature for up to (\d+) hours", text_of(packet), "allowed hold").group(1))
        record = packet["documents"][2]["paragraphs"][0]["text"]
        tested_hours = int(grab(r"(\d+)[- ]hour", record, "tested hours").group(1)) if re.search(r"\d+[- ]hour", record) else None
        diluted = bool(re.search(r"intended clinical dilution, bag", record)) and not re.search(r"does not study the diluted", record)
        room_temp = "room-temperature condition" in record
        passing = bool(re.search(r"\bwith passing results\b", record)) and not re.search(r"\bfail", record, re.I)
        covered = diluted and room_temp and passing and (tested_hours or 0) >= allowed_hours
        verdict = "supported" if covered else "inadequate"
        out.append({"family": "D02", "variant": variant, "computed": {
            "allowed_hold_hours": allowed_hours, "tested_hours": tested_hours, "results_passing": passing,
            "tested_article_is_diluted_bag": diluted, "tested_at_room_temperature": room_temp},
            "oracle_disposition": verdict, "key_disposition": gold["candidate_disposition"],
            "agrees": verdict == gold["candidate_disposition"]})
    return out


def run_all():
    cases = load_cases()
    results = []
    for fn in (oracle_d01, oracle_d02, oracle_nc01, oracle_n01, oracle_p01):
        results.extend(fn(cases))
    return results


if __name__ == "__main__":
    rows = run_all()
    for row in rows:
        print(("PASS " if row["agrees"] else "FAIL ") + f'{row["family"]:5} {row["variant"]:11} oracle={row["oracle_disposition"]:11} key={row["key_disposition"]}  {json.dumps(row["computed"])}')
    out = ROOT / "quality" / "results" / "oracles.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"schema": "fda-bench-oracles-0.1", "results": rows}, indent=2) + "\n", encoding="utf-8", newline="\n")
    if not all(r["agrees"] for r in rows):
        raise SystemExit("ORACLE DISAGREEMENT: the answer key and the arithmetic differ")
