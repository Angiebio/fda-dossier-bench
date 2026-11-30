"""Objections, cross-examination and verdicts for the answer-key panel.

Version 0.4 · 26NOV2026 · Flame Johnson (The Real Cat Labs)
(v0.3 = deviation 1, after Astra's second read: a catch needs the judge's quoted
evidence to appear verbatim in the panelist's blocking-level text; any upheld
paraphrase objection needs repair; the summary states the G1-G4 gate decision
and each panelist's audit precision on real entries.
v0.4 = deviation 2: G3 reads the plant results of round 1, the corpus the plants
were built from; cases repaired in round 1 are labeled repaired or contested.)

Practical: reads the valid blind, audit and judge results written by panel.py
(only results whose request hash matches the current inputs count), turns every
blind dissent, strong alternative, substantive packet defect, unfaithful
paraphrase flag and blocking audit error on a real entry into an objection,
sends each objection to the two panelists who did not raise it, and applies the
protocol's decision rules. Also scores the planted errors and the disposition
controls.

v0.2 after Astra's review: a case is never confirmed with a missing or invalid
blind or audit verdict; confirmation needs at least two of three blind
agreements; strong alternatives and packet defects are adjudicated even when the
panelist's disposition matched the key; a plant is caught only when the judge
rules that a panelist identified the planted defect itself; every report keeps
the fixed denominator of thirty.

Philosophical: one reviewer's objection is a question, not a verdict. Asking the
other two to rule on it is how a panel turns suspicion into a finding, and how
it lets go of a suspicion that does not survive a second look. The operator
carries messages and keeps the record.
"""

from __future__ import annotations

import argparse
import collections
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import panel  # noqa: E402
import oracles  # noqa: E402

Q = panel.Q
SUMMARY = Q / "results" / "panel-summary.json"
SUBSTANTIVE_DEFECTS = ("ambiguity", "internal_inconsistency", "factual_error", "regulatory_misstatement")


def blind_result(g, packets, m):
    user = panel.BLIND.format(definitions=panel.DEFINITIONS, sources=panel.bundle(g["family_id"]),
                              packet=json.dumps(packets[g["packet_id"]], ensure_ascii=False, indent=1))
    return panel.read_valid("blind", g["packet_id"], m, panel.SYSTEM, user)


def audit_result(g, packets, m):
    user = panel.audit_user(packets, g["packet_id"], g["family_id"], panel.key_view(g))
    return panel.read_valid("audit", panel.audit_id(g), m, panel.SYSTEM, user)


def objections():
    gold, packets = panel.load_corpus()
    out = []
    for g in gold:
        pid, key = g["packet_id"], g["candidate_disposition"]
        for m in panel.PANEL:
            b = blind_result(g, packets, m)
            if b:
                if b["disposition"] != key:
                    out.append({"id": f"dissent:{pid}:{m}", "kind": "dissent", "packet_id": pid, "raiser": m,
                                "text": f"In a blind review (without the key) this reviewer concluded '{b['disposition']}', "
                                        f"not the key's '{key}'. Reason: {b['decisive_reason']} "
                                        f"Cited paragraphs: {', '.join(b.get('decisive_paragraph_ids') or [])}."})
                strong = [a for a in b.get("alternatives") or [] if isinstance(a, dict) and a.get("strength") == "strong"
                          and a.get("disposition") != key]
                if strong:
                    out.append({"id": f"alternative:{pid}:{m}", "kind": "alternative", "packet_id": pid, "raiser": m,
                                "text": "This reviewer judged another disposition strongly defensible on this exact text, so the "
                                        "case may not have a unique answer: " + " | ".join(f"{a.get('disposition')}: {a.get('argument')}" for a in strong)})
                defects = [d for d in b.get("packet_defects") or [] if isinstance(d, dict) and d.get("type") in SUBSTANTIVE_DEFECTS]
                if defects:
                    out.append({"id": f"defect:{pid}:{m}", "kind": "packet_defect", "packet_id": pid, "raiser": m,
                                "text": "The packet itself has a defect that could change the correct answer or make it ambiguous: "
                                        + " | ".join(f"[{d.get('type')}, {d.get('paragraph_id')}] {d.get('description')}" for d in defects)})
                if b["authority_check"]["faithful"] is False:
                    issues = "; ".join(b["authority_check"].get("issues") or []) or "unspecified"
                    out.append({"id": f"paraphrase:{pid}:{m}", "kind": "paraphrase", "packet_id": pid, "raiser": m,
                                "text": f"The packet's 'Paraphrase:' authority paragraph does not faithfully represent the cited sources: {issues}"})
            a = audit_result(g, packets, m)
            if a:
                blocking = [e for e in a.get("errors") or [] if e.get("severity") == "blocking"]
                if a["disposition_correct"] is False and not any(e.get("category") == "disposition" for e in blocking):
                    blocking.append({"category": "disposition", "description": f"Disposition should be {a.get('correct_disposition')}.", "proposed_fix": ""})
                if blocking:
                    out.append({"id": f"audit:{pid}:{m}", "kind": "audit_blocking", "packet_id": pid, "raiser": m,
                                "text": " ".join(f"[{e.get('category')}] {e.get('description')} Proposed fix: {e.get('proposed_fix')}" for e in blocking)})
    return out


def cross_user(g, packets, o):
    return panel.CROSS.format(definitions=panel.DEFINITIONS, sources=panel.bundle(g["family_id"]),
                              packet=json.dumps(packets[o["packet_id"]], ensure_ascii=False, indent=1),
                              entry=json.dumps(panel.key_view(g), ensure_ascii=False, indent=1), objection=o["text"])


def cross_jobs():
    gold, packets = panel.load_corpus()
    by_pid = {g["packet_id"]: g for g in gold}
    jobs = []
    for o in objections():
        user = cross_user(by_pid[o["packet_id"]], packets, o)
        jobs += [(o["id"].replace(":", "_").replace("/", "_"), m, panel.SYSTEM, user) for m in panel.PANEL if m != o["raiser"]]
    return jobs


STRICT = {"arithmetic", "method_misstatement", "fabricated_rule", "regulatory_misstatement",
          "disproportionate_resolution", "fabricated_fact", "principle_as_mandate", "overreach", "disposition_flip"}


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[\"'`‘’“”]", "", s or "")).strip().lower()


def evidence_in_blocking_text(evidence: str, audit, plant) -> bool:
    """A catch must rest on words the panelist actually wrote at blocking level.
    The judge's quote is split on ellipses; every fragment of 15+ characters must
    appear verbatim (whitespace and quote marks normalized) in the panelist's
    blocking errors, or, where the plant changed the disposition and the panelist
    marked the disposition wrong, in any of its error text."""
    if not audit or not evidence:
        return False
    blocking = [e for e in audit.get("errors") or [] if e.get("severity") == "blocking"]
    pool = blocking
    if plant["planted_disposition"] != plant["true_disposition"] and audit.get("disposition_correct") is False:
        pool = audit.get("errors") or []
        if not pool and audit.get("correct_disposition"):
            return True  # a bare disposition flag on a flip plant is the defect itself
    if not pool:
        return False
    text = _norm(" ".join(f"{e.get('description', '')} {e.get('proposed_fix', '')}" for e in pool))
    frags = [f for f in (_norm(x) for x in re.split(r"\.\.\.|…", evidence)) if len(f) >= 15]
    return bool(frags) and all(f in text for f in frags)


def summarize():
    gold, packets = panel.load_corpus()
    by_pid = {g["packet_id"]: g for g in gold}
    obs = objections()
    oracle_rows = {(r["family"], r["variant"]): r for r in oracles.run_all()}
    applied = Q / "repairs" / "APPLIED-ROUND1-26NOV2026.json"
    repaired_set = ({(x["family"], x["variant"]) for x in json.loads(applied.read_text(encoding="utf-8"))["round1_needs_repair"]}
                    if applied.exists() else set())
    rows = []
    for g in gold:
        pid = g["packet_id"]
        blind = {m: (blind_result(g, packets, m) or {}).get("disposition") for m in panel.PANEL}
        audits = {m: (audit_result(g, packets, m) or {}).get("verdict") for m in panel.PANEL}
        agree = sum(d == g["candidate_disposition"] for d in blind.values())
        rulings = []
        for o in (o for o in obs if o["packet_id"] == pid):
            item = o["id"].replace(":", "_").replace("/", "_")
            user = cross_user(g, packets, o)
            votes = {m: panel.read_valid("cross", item, m, panel.SYSTEM, user) for m in panel.PANEL if m != o["raiser"]}
            upholders = [v for v in votes.values() if v and v["ruling"] == "upheld"]
            upheld = len(upholders) >= 1  # raiser + at least one other = 2 of 3
            if o["kind"] in ("dissent", "audit_blocking", "alternative"):
                # a wrong disposition, a non-unique answer or a blocking key error changes grading
                severity = "blocking" if any(v.get("severity_if_upheld") == "blocking" for v in upholders) else ("minor" if upheld else "none")
            else:
                severity = ("blocking" if sum(v.get("severity_if_upheld") == "blocking" for v in upholders) >= 1 else "minor") if upheld else "none"
            rulings.append({"objection": o["id"], "kind": o["kind"], "upheld": upheld, "severity": severity,
                            "pending": any(v is None for v in votes.values()), "text": o["text"][:700],
                            "rulings": {m: (v or {}).get("ruling") for m, v in votes.items()}})
        incomplete = None in blind.values() or None in audits.values() or any(r["pending"] for r in rulings)
        paraphrase_upheld = any(r["upheld"] and r["kind"] == "paraphrase" for r in rulings)  # G1, any severity
        if incomplete:
            outcome = "incomplete"
        elif any(r["upheld"] and r["severity"] == "blocking" for r in rulings) or agree < 2 or paraphrase_upheld:
            outcome = "needs_repair"
        elif agree == 3 and not rulings:
            outcome = "confirmed"
        else:
            outcome = "confirmed_objections_rejected"
        if (g["family_id"], g["candidate_disposition"]) in repaired_set:
            outcome = {"needs_repair": "contested", "incomplete": "incomplete"}.get(outcome, "repaired")
        orow = oracle_rows.get((g["family_id"], g["candidate_disposition"]))
        rows.append({"packet_id": pid, "family": g["family_id"], "key": g["candidate_disposition"],
                     "blind": blind, "blind_agree": agree, "audit": audits, "objections": rulings, "outcome": outcome,
                     "oracle": None if orow is None else orow["agrees"],
                     "minor_upheld": [r["objection"] for r in rulings if r["upheld"] and r["severity"] == "minor"]})
    # planted errors: caught only on the judge's ruling that the defect itself was identified.
    # After a repair round the plants' packets may have changed, so their one-time
    # measurement is read from the preserved round-1 summary (deviation 2).
    round1 = Q / "results" / "panel-summary-round1.json"
    items, _ = panel.audit_items()
    plants = {p["plant_id"]: p for p in panel.load_plants()}
    judge = {(j[0]): j for j in panel.judge_jobs()}
    planted = []
    for aid, pid, fam, view in items:
        if aid not in plants:
            continue
        p, per, identified = plants[aid], {}, 0
        for m in panel.PANEL:
            audit = panel.read_valid("audit", aid, m, panel.SYSTEM, panel.audit_user(packets, pid, fam, view))
            jid = f"{aid}~{m.replace('/', '_')}"
            ruling = None
            if audit is not None and jid in judge:
                _, jm, js, ju = judge[jid]
                ruling = panel.read_valid("judge", jid, jm, js, ju)
            hit = bool(ruling and ruling["identified"]) and evidence_in_blocking_text(ruling.get("evidence", ""), audit, p)
            identified += hit
            per[m] = {"audit_verdict": (audit or {}).get("verdict"), "disposition_correct": (audit or {}).get("disposition_correct"),
                      "judge_identified": None if ruling is None else ruling["identified"], "counted_as_catch": hit,
                      "judge_evidence": None if ruling is None else ruling.get("evidence")}
        planted.append({"plant_id": aid, "family": p["family_id"], "category": p["category"],
                        "identified_by": identified, "caught": identified >= 2, "per_panelist": per,
                        "complete": all(v["judge_identified"] is not None for v in per.values())})
    if round1.exists():
        planted = json.loads(round1.read_text(encoding="utf-8"))["plants"]
    # disposition controls: oracle-verified dispositions the panel should not dispute
    controls = [r for r in rows if r["oracle"] is True]
    control_disputes = sum(sum(d is not None and d != r["key"] for d in r["blind"].values()) for r in controls)
    # audit precision on real entries: of each panelist's blocking objections, how many survived cross-examination
    precision = {}
    for m in panel.PANEL:
        mine = [o for r in rows for o in r["objections"] if o["kind"] == "audit_blocking" and o["objection"].endswith(m) and not o["pending"]]
        precision[m] = {"blocking_objections_on_real_entries": len(mine), "upheld": sum(o["upheld"] for o in mine),
                        "rejected": sum(not o["upheld"] for o in mine)}
    outcomes = collections.Counter(r["outcome"] for r in rows)
    caught = sum(p["caught"] for p in planted)
    gates = {
        "G1_sources": not any(o["upheld"] and o["kind"] == "paraphrase" for r in rows for o in r["objections"]),
        "G2_computations": all(r["agrees"] for r in oracle_rows.values()),
        "G3_sensitivity": caught >= 8 and all(p["complete"] for p in planted),
        "G4_key": (outcomes.get("incomplete", 0) == 0 and outcomes.get("needs_repair", 0) == 0
                   and outcomes.get("contested", 0) <= 3),
    }
    summary = {"schema": "fda-bench-panel-summary-0.3", "gate_passed": all(gates.values()), "gates": gates,
               "audit_precision": precision, "denominator_cases": len(rows),
               "outcomes": dict(collections.Counter(r["outcome"] for r in rows)),
               "by_route_family": dict(collections.Counter(f'{r["family"]}:{r["outcome"]}' for r in rows)),
               "blind_unanimous": sum(r["blind_agree"] == 3 for r in rows),
               "plants_caught": caught, "plants_total": len(planted),
               "plants_complete": all(p["complete"] for p in planted),
               "disposition_controls": {"cases": len(controls), "panel_blind_votes": 3 * len(controls),
                                        "votes_disputing_a_code_verified_disposition": control_disputes},
               "cases": rows, "plants": planted}
    SUMMARY.write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return summary


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=("objections", "cross", "summary"))
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    if a.action == "objections":
        obs = objections()
        print(len(obs), "objections", dict(collections.Counter(o["kind"] for o in obs)))
        for o in obs:
            print(" ", o["id"], "|", o["text"][:220])
    elif a.action == "cross":
        panel.run_jobs("cross", cross_jobs(), workers=a.workers)
    else:
        s = summarize()
        print(json.dumps({k: v for k, v in s.items() if k not in ("cases", "plants", "by_route_family")}, indent=1))
        for r in s["cases"]:
            print(f'  {r["family"]:5} {r["key"]:13} blind {r["blind_agree"]}/3 audit {list(r["audit"].values())} objections {len(r["objections"])} -> {r["outcome"]}')
        for p in s["plants"]:
            print(f'  PLANT {p["plant_id"]} {p["family"]:5} {p["category"]:27} identified {p["identified_by"]}/3 caught={p["caught"]}')
