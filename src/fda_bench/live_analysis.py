"""Observed synthetic-run analysis, with fixed denominators and visible limits.

Purpose: compare recorded responses against the AI-proposed development key while
keeping failures, resource exceptions, billing uncertainty and author overlap in
view. Contract: read only the supplied plan/detail/corpus values; no transport,
filesystem, browser storage or inference is invoked here. Every request must map
to one frozen job, and the complete plan hash must match the collector detail.

Invariant: unattempted jobs are missing, not invented failures. Attempted failures
receive zero mechanical success, never disappear from the fixed thirty-case
denominator. A late cap exception classifies the entire configuration separately;
the all-model record remains intact. The fixed author-overlap contrast is purely
descriptive and becomes available only after all180 planned evaluation attempts.
Evidence: mvp/tests/test_live_analysis.py covers dependence/weights, late breaches,
missing records, failure denominators, null costs and hostile rendered prose.
"""
from __future__ import annotations

import base64
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
import hashlib
from html import escape
import json
import re

from .mvp_report import MODEL_NAMES
from .synthetic_mvp import score_mvp_response, validate_mvp_packet

VERSION = "tv4-live-analysis-1"
RESOURCE_LABEL = "low effort, 4,096-token generation cap"
OVERLAP = ("openai/gpt-6-astra", "anthropic/claude-fable-5.2")
OTHER = tuple(model for model in MODEL_NAMES if model not in OVERLAP)
WEIGHTS = {"IDE": Decimal(".25"), "IND": Decimal(".25"), "510(k)": Decimal(".125"),
           "PMA": Decimal(".125"), "NDA": Decimal(".125"), "BLA": Decimal(".125")}
METRICS = ("schema_valid", "status_agreement", "complete_required_witness_set", "mechanical_agreement")
CONFIG_LABELS = {
    "pending": "Pending · no observations",
    "pending_incomplete": "Pending · configuration record incomplete",
    "outside_reported_cap": "Separate configuration · reported total above 4,106",
    "outside_unknown_accounting": "Separate configuration · token accounting unknown",
    "observed_within_tolerance": "Observed within the prespecified tolerance",
}


def _sha(value):
    if type(value) is not str or not re.fullmatch(r"[0-9a-f]{64}", value):
        raise ValueError("Expected an exact SHA-256 digest")
    return value


def _integer(value):
    if type(value) is not int or value < 0:
        raise ValueError("Expected a nonnegative integer")
    return value


def _decimal(value):
    if type(value) not in (str, int, Decimal):
        raise ValueError("Cost must preserve exact decimal input")
    try:
        parsed = Decimal(value)
    except (InvalidOperation, ValueError) as error:
        raise ValueError("Invalid monetary value") from error
    if not parsed.is_finite() or parsed < 0 or parsed > 1000000:
        raise ValueError("Invalid monetary value")
    return parsed


def _number(value):
    """Serialize calculated proportions without JSON float rounding claims."""
    return format(value.quantize(Decimal(".000000000001")), "f").rstrip("0").rstrip(".") or "0"


def _resource(value):
    # C is already the combined total reported by OpenRouter. R is a subset.
    # Adding C+R again would unfairly mark reasoning-heavy configurations outside
    # the cap. Native provider counters are retained upstream for inspection.
    unknown = {"combined_tokens": None, "reasoning_tokens": None, "visible_tokens": None,
               "accounting_status": "unknown", "nominal_exceeded": None, "tolerance_exceeded": None}
    if value is None:
        return unknown
    if type(value) is not dict or value.get("accounting_status") not in {"known", "unknown"}:
        raise ValueError("Invalid resource accounting record")
    if value.get("requested_cap") != 4096 or value.get("tolerance_tokens") != 10:
        raise ValueError("Resource record differs from the preregistered requested setting")
    if value["accounting_status"] == "unknown":
        # A contradictory optional/native counter cannot erase a valid reported
        # combined total or its observed breach. Keep uncertainty, without
        # inventing a valid reasoning/visible decomposition from inconsistent data.
        combined = value.get("combined_tokens")
        if type(combined) is int and combined >= 0:
            unknown.update(combined_tokens=combined, nominal_exceeded=combined > 4096,
                           tolerance_exceeded=combined > 4106)
        return unknown
    combined = _integer(value.get("combined_tokens"))
    reasoning = value.get("reasoning_tokens")
    visible = value.get("visible_tokens")
    if reasoning is not None:
        _integer(reasoning)
        if reasoning > combined:
            raise ValueError("Reasoning is not a valid subset of combined tokens")
        expected_visible = combined - reasoning
        if visible is not None and (type(visible) is not int or visible != expected_visible):
            raise ValueError("Visible-token decomposition disagrees with combined accounting")
        visible = expected_visible
    elif visible is not None:
        _integer(visible)
        if visible > combined:
            raise ValueError("Visible tokens exceed reported combined tokens")
    nominal, excess = combined > 4096, combined > 4106
    for name, expected in (("nominal_exceeded", nominal), ("tolerance_exceeded", excess)):
        if value.get(name) is not expected:
            raise ValueError("Saved resource classification disagrees with reported total")
    return {"combined_tokens": combined, "reasoning_tokens": reasoning, "visible_tokens": visible,
            "accounting_status": "known", "nominal_exceeded": nominal, "tolerance_exceeded": excess}


def _weighted(values, cases):
    """Variants -> families -> routes -> fixed product/stage weights.

    Extra IND/510(k) families do not silently change their route's weight. A
    packet seed or triplet variant never becomes an independent family cluster.
    """
    family = defaultdict(list)
    routes = {}
    for packet_id, case in cases.items():
        family[case["family_id"]].append(values[packet_id])
        routes[case["family_id"]] = case["packet"]["route"]
    family_means = {identifier: sum(rows, Decimal(0)) / len(rows) for identifier, rows in family.items()}
    route = defaultdict(list)
    for identifier, mean in family_means.items():
        route[routes[identifier]].append(mean)
    if set(route) != set(WEIGHTS):
        raise ValueError("All six preregistered routes are required")
    total = sum(WEIGHTS[name] * sum(rows, Decimal(0)) / len(rows) for name, rows in route.items())
    return total, family_means


def analyze_live_run(plan, detail, cases, *, plan_sha256):
    """Return an inspectable descriptive analysis of actual supplied observations.

    The collector validates saved result hashes against its ledger before it
    emits detail. This function checks plan/identity/diagnostic consistency, but
    does not authenticate a provider, invoice, person or scientific answer key.
    """
    _sha(plan_sha256)
    if detail.get("plan_sha256") != plan_sha256 or detail.get("run_id") != plan.get("run_id"):
        raise ValueError("Observation detail is not bound to the supplied frozen plan")
    model_ids = [row["id"] for row in plan["models"]]
    if len(model_ids) != 6 or set(model_ids) != set(MODEL_NAMES):
        raise ValueError("The analysis requires the fixed six-model roster")
    if {route: _decimal(weight) for route, weight in plan["route_weights"].items()} != WEIGHTS:
        raise ValueError("Run plan changed the preregistered route weights")
    case_map = {}
    family_variants = defaultdict(set)
    for case in cases:
        packet = case["packet"]
        validate_mvp_packet(packet)
        packet_id = packet["packet_id"]
        if packet_id in case_map or case["gold"]["packet_id"] != packet_id:
            raise ValueError("Duplicate case or mismatched candidate gold")
        if case["family_id"] != case["gold"]["family_id"]:
            raise ValueError("Case and candidate lineage disagree")
        case_map[packet_id] = case
        family_variants[case["family_id"]].add(case["gold"]["candidate_disposition"])
    if len(case_map) != 30 or len(family_variants) != 10 or any(len(rows) != 3 for rows in family_variants.values()):
        raise ValueError("Expected ten dependent three-variant families")
    if (set(case["packet"]["route"] for case in case_map.values()) != set(WEIGHTS) or
            any(len({case["packet"]["route"] for case in case_map.values() if case["family_id"] == family}) != 1
                for family in family_variants)):
        raise ValueError("Family route membership differs from the six-route design")
    jobs = {}
    allocations = defaultdict(list)
    for job in plan["jobs"]:
        request_id = job["spec"]["request_id"]
        if request_id in jobs or job["spec"]["model"] not in model_ids or job["packet_id"] not in case_map:
            raise ValueError("Unexpected or duplicate planned request identity")
        if job["phase"] not in {"evaluation", "smoke_echo", "smoke_schema"}:
            raise ValueError("Unexpected planned phase")
        jobs[request_id] = job
        allocations[job["spec"]["model"]].append(job)
    for model, rows in allocations.items():
        evaluation = [j for j in rows if j["phase"] == "evaluation"]
        smoke_phases = Counter(j["phase"] for j in rows if j["phase"] != "evaluation")
        if (len(evaluation) != 30 or {j["packet_id"] for j in evaluation} != set(case_map) or
                smoke_phases != {"smoke_echo": 1, "smoke_schema": 1}):
            raise ValueError("Allocation differs from thirty evaluations and two smokes per model")
    if len(jobs) != 192 or set(allocations) != set(model_ids):
        raise ValueError("Incomplete fixed allocation")

    observed = {}
    for phase_rows, is_smoke in ((detail.get("results", []), False), (detail.get("smoke_results", []), True)):
        if type(phase_rows) is not list:
            raise ValueError("Observation collections must be lists")
        for supplied in phase_rows:
            if type(supplied) is not dict:
                raise ValueError("Invalid observed request")
            result = supplied.get("result")
            if result is None and "response_text" in supplied:
                result = supplied  # Smoke DTO may be the directly saved result.
            request_id = supplied.get("request_id", result.get("request_id") if result else None)
            if request_id not in jobs or request_id in observed:
                raise ValueError("Unknown or duplicate observed request")
            job = jobs[request_id]
            if is_smoke != (job["phase"] != "evaluation"):
                raise ValueError("Smoke/evaluation collections are mixed")
            model, packet_id = job["spec"]["model"], job["packet_id"]
            score = None
            completed = False
            text = None
            finish = None
            cost = None
            resource = _resource(None)
            if result is not None:
                if type(result) is not dict:
                    raise ValueError("Invalid result envelope")
                for field, expected in (("request_id", request_id), ("model", model),
                                        ("packet_id", packet_id), ("phase", job["phase"]),
                                        ("provider_tag", job["spec"]["provider"])):
                    if result.get(field) != expected:
                        raise ValueError("Saved result differs from its frozen request identity")
                if result.get("semantic_score") is not None or result.get("expert_correctness") is not None:
                    raise ValueError("Synthetic results cannot acquire semantic or expert scores")
                text = result.get("response_text")
                if text is not None and type(text) is not str:
                    raise ValueError("Visible response must be text or null")
                finish = result.get("finish_reason")
                completed = finish == "stop" and bool(text)
                if "completed" in supplied and supplied["completed"] is not completed:
                    raise ValueError("Completion flag differs from its saved transport result")
                cost = _decimal(result["charged_usd"]) if result.get("charged_usd") is not None else None
                resource = _resource(result.get("resource_usage"))
                if not is_smoke:
                    case = case_map[packet_id]
                    score = score_mvp_response(case["packet"], case["gold"], text or "")
                    recorded = supplied.get("diagnostics")
                    if recorded is not None and any(recorded.get(metric) != score[metric] for metric in METRICS):
                        raise ValueError("Saved diagnostics differ from scoring the saved response")
            else:
                # Attempted but unresolved is an observed failure/unknown, not an
                # unattempted planned job. Preserve its zero-success denominator.
                if supplied.get("status") not in {"unresolved", "failed", "terminal_failure"}:
                    raise ValueError("An absent response requires an explicit attempted-failure status")
                for field, expected in (("model", model), ("packet_id", packet_id), ("phase", job["phase"])):
                    if supplied.get(field) != expected:
                        raise ValueError("Unresolved request lacks its frozen identity")
            effective = {metric: int(completed and score is not None and bool(score[metric])) for metric in METRICS}
            if is_smoke:
                outcome = "smoke_completed" if completed else "smoke_noncompletion"
            elif result is None:
                outcome = "unresolved_transport"
            elif finish != "stop":
                outcome = "truncated" if finish == "length" else "transport_noncompletion"
            elif not text:
                outcome = "empty_response"
            elif not score["schema_valid"]:
                outcome = "malformed_response"
            elif score.get("abstained"):
                outcome = "abstention"
            elif effective["mechanical_agreement"]:
                outcome = "mechanical_agreement"
            elif not effective["status_agreement"]:
                outcome = "candidate_state_disagreement"
            else:
                outcome = "citation_or_format_disagreement"
            observed[request_id] = {"request_id": request_id, "model": model, "packet_id": packet_id,
                "phase": job["phase"], "completed": completed, "finish_reason": finish,
                "response_text": text, "resource_usage": resource, "charged_usd": str(cost) if cost is not None else None,
                "metrics": effective, "raw_diagnostics": score, "status": "observed" if result is not None else supplied["status"],
                "outcome": outcome,
                "reported_model": (result.get("returned_model") or result.get("billing", {}).get("model")) if result is not None else None,
                "generation_id": result.get("generation_id") if result is not None else None,
                "accounting_evidence": {key: result.get(key) for key in ("reported_usage", "native_prompt_tokens",
                    "native_completion_tokens", "native_reasoning_tokens", "returned_model", "returned_provider", "resource_usage")}
                    if result is not None else None}

    summaries = []
    per_case = {}
    for model in model_ids:
        selected = [observed[j["spec"]["request_id"]] for j in allocations[model] if j["spec"]["request_id"] in observed]
        evaluation = [row for row in selected if row["phase"] == "evaluation"]
        smokes = [row for row in selected if row["phase"] != "evaluation"]
        breaches = sum(row["resource_usage"]["tolerance_exceeded"] is True for row in selected)
        nominal = sum(row["resource_usage"]["nominal_exceeded"] is True for row in selected)
        unknown = sum(row["resource_usage"]["accounting_status"] != "known" for row in selected)
        if breaches:
            classification = "outside_reported_cap"
        elif unknown:
            classification = "outside_unknown_accounting"
        elif not selected:
            classification = "pending"
        elif len(evaluation) < 30 or len(smokes) < 2:
            classification = "pending_incomplete"
        else:
            classification = "observed_within_tolerance"
        def costs(rows):
            known = [Decimal(row["charged_usd"]) for row in rows if row["charged_usd"] is not None]
            return {"cost_usd": str(sum(known, Decimal(0))) if rows and len(known) == len(rows) else None,
                    "known_cost_usd": str(sum(known, Decimal(0))) if known else None,
                    "unreconciled_attempts": len(rows) - len(known)}
        counts = {metric: sum(row["metrics"][metric] for row in evaluation) if evaluation else None for metric in METRICS}
        values = {row["packet_id"]: Decimal(row["metrics"]["mechanical_agreement"]) for row in evaluation}
        per_case[model] = values
        macro = _weighted(values, case_map)[0] if len(values) == 30 else None
        family_rows = []
        for family_id in sorted(family_variants):
            family_cases = [case for case in case_map.values() if case["family_id"] == family_id]
            identifiers = {case["packet"]["packet_id"] for case in family_cases}
            actual = [row for row in evaluation if row["packet_id"] in identifiers]
            family_rows.append({"family_id": family_id, "route": family_cases[0]["packet"]["route"],
                "planned": 3, "attempted": len(actual),
                "counts": {key: sum(row["metrics"][key] for row in actual) if actual else None for key in METRICS},
                "joint_proportion": _number(sum((Decimal(row["metrics"]["mechanical_agreement"]) for row in actual), Decimal(0)) / 3)
                                    if len(actual) == 3 else None})
        route_rows = []
        for route in WEIGHTS:
            families = [row for row in family_rows if row["route"] == route]
            actual_count = sum(row["attempted"] for row in families)
            route_rows.append({"route": route, "family_count": len(families), "planned": 3 * len(families),
                "attempted": actual_count, "counts": {key: sum(row["counts"][key] or 0 for row in families) if actual_count else None for key in METRICS},
                "mean_family_joint_proportion": _number(sum((Decimal(row["joint_proportion"]) for row in families), Decimal(0)) / len(families))
                                                if all(row["joint_proportion"] is not None for row in families) else None})
        model_spec = next(row for row in plan["models"] if row["id"] == model)
        summaries.append({"model_id": model, "name": MODEL_NAMES[model], "planned_evaluations": 30,
            "provider_tag": model_spec.get("provider_tag"), "provider_name": model_spec.get("provider_name"),
            "accepted_returned_models": model_spec.get("accepted_returned_models", []),
            "reported_models": sorted({row["reported_model"] for row in selected if row["reported_model"] is not None}),
            "attempted_evaluations": len(evaluation), "pending_evaluations": 30 - len(evaluation),
            "completed_evaluations": sum(row["completed"] for row in evaluation),
            "incomplete_or_failed_evaluations": sum(not row["completed"] for row in evaluation),
            "evaluation_cost": costs(evaluation), "smoke_cost": costs(smokes), "observed_smokes": len(smokes),
            "counts": counts, "route_weighted_mechanical_agreement": _number(macro) if macro is not None else None,
            "configuration_status": classification, "bounded_eligible": classification == "observed_within_tolerance",
            "nominal_cap_exceptions": nominal, "tolerance_cap_exceptions": breaches,
            "unknown_accounting_attempts": unknown,
            "late_evaluation_cap_exceptions": sum(row["resource_usage"]["tolerance_exceeded"] is True for row in evaluation),
            "maximum_reported_combined_tokens": max((row["resource_usage"]["combined_tokens"] for row in selected
                  if row["resource_usage"]["combined_tokens"] is not None), default=None),
            "outcome_counts": dict(Counter(row["outcome"] for row in evaluation)),
            "family_metrics": family_rows, "route_metrics": route_rows,
            "semantic_score": None, "expert_correctness": None})

    all_attempted = all(len(per_case[model]) == 30 for model in model_ids)
    contrast = {"status": "pending_missing_evaluation_attempts", "overlap_models": list(OVERLAP),
                "other_models": list(OTHER), "difference_overlap_minus_others": None,
                "overlap_mean": None, "other_mean": None, "family_contrasts": [],
                "bounded_contrast_status": "pending_or_ineligible_configuration",
                "bounded_difference_overlap_minus_others": None,
                "interpretation": "Possible author-overlap/self-preference sensitivity; descriptive, not capability or causal evidence"}
    if all_attempted:
        overlap_by_case = {key: sum((per_case[m][key] for m in OVERLAP), Decimal(0)) / len(OVERLAP) for key in case_map}
        other_by_case = {key: sum((per_case[m][key] for m in OTHER), Decimal(0)) / len(OTHER) for key in case_map}
        paired = {key: overlap_by_case[key] - other_by_case[key] for key in case_map}
        overlap_mean = _weighted(overlap_by_case, case_map)[0]
        other_mean = _weighted(other_by_case, case_map)[0]
        difference, family_means = _weighted(paired, case_map)
        contrast.update(status="complete_fixed_all_model_contrast", overlap_mean=_number(overlap_mean),
                        other_mean=_number(other_mean), difference_overlap_minus_others=_number(difference),
                        family_contrasts=[{"family_id": family, "route": next(case["packet"]["route"] for case in case_map.values() if case["family_id"] == family),
                                           "difference_overlap_minus_others": _number(value)}
                                          for family, value in sorted(family_means.items())])
        if all(row["bounded_eligible"] for row in summaries):
            contrast.update(bounded_contrast_status="complete_fixed_groups_observed_within_tolerance",
                            bounded_difference_overlap_minus_others=_number(difference))
        else:
            contrast["bounded_contrast_status"] = "unavailable_fixed_group_contains_separate_configuration"
    # Public material and proposed answers are for human inspection in this
    # evaluator artifact. No report or private candidate is a transport input.
    return {"schema_version": VERSION, "run_id": plan["run_id"], "plan_sha256": plan_sha256,
            "resource_label": RESOURCE_LABEL, "requested_cap": 4096, "analysis_tolerance": 10,
            "planned_evaluations": 180, "observed_evaluation_attempts": sum(row["attempted_evaluations"] for row in summaries),
            "observed_smoke_attempts": sum(row["observed_smokes"] for row in summaries),
            "independent_family_clusters": 10, "dependent_variants": 30,
            "route_weights": {key: str(value) for key, value in WEIGHTS.items()},
            "models": summaries, "author_overlap": contrast, "ledger": detail.get("ledger"),
            "observed_requests": list(observed.values()), "cases": list(case_map.values()),
            "semantic_score": None, "expert_correctness": None,
            "limits": ["Agent-drafted public development answers; expert and semantic adjudication pending",
                       "The 10-token analysis tolerance is prespecified, not a verified Gemini guarantee",
                       "Usage completion_tokens already includes reasoning; native counters are not added to it",
                       "An observed cap history does not prove future enforcement of the provider setting",
                       "Configuration exceptions remain in the all-model record; no easy-case filtering",
                       "Collector-supplied observations and receipt references are not independently authenticated here"]}


STYLE = """
:root{color-scheme:light;--ink:#182f38;--muted:#4b636b;--line:#d1dcde;--accent:#934328;--light:#f3f7f7}
*{box-sizing:border-box}body{margin:0;color:var(--ink);background:#fff;font:16px/1.6 system-ui,-apple-system,Segoe UI,sans-serif}
main{max-width:1320px;margin:auto;padding:40px 32px}header{padding:25px 0 36px;border-bottom:1px solid var(--line)}
.eyebrow{color:var(--accent);font-size:.875rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase}
h1,h2{font-family:Georgia,serif;font-weight:400;line-height:1.12}h1{font-size:clamp(2.5rem,5vw,4.3rem);margin:.3em 0}h2{font-size:2rem;margin:0 0 .6em}
h3{font-size:1.2rem;margin:0 0 .4em}p{max-width:85ch}a{color:#235968;text-underline-offset:.2em}a:focus-visible,summary:focus-visible{outline:3px solid #df8e50;outline-offset:4px}
section{padding:32px 0;border-bottom:1px solid var(--line)}.notice{border-left:4px solid var(--accent);padding:14px 20px;background:#fff5e9;max-width:100ch}
.stats{display:flex;gap:36px;flex-wrap:wrap;margin:24px 0 0}.stats strong{display:block;font-size:1.8rem}.muted,.caption{color:var(--muted)}.caption{font-size:.875rem;max-width:none}
.table-wrap{overflow-x:auto;width:100%}table{border-collapse:collapse;width:100%;font-size:.9rem;min-width:890px}caption{text-align:left;font-size:.875rem;color:var(--muted);padding:0 0 12px}th,td{text-align:left;vertical-align:top;border-bottom:1px solid var(--line);padding:12px 10px}th{background:var(--light)}
.badge{display:inline-block;padding:5px 9px;background:var(--light);font-size:.875rem}.separate{background:#fff0df;color:#693214}.pending{color:var(--muted)}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}.card{border:1px solid var(--line);padding:22px;min-width:0}.card strong{font-size:1.6rem}
details{border:1px solid var(--line);margin:14px 0;padding:0 18px}summary{cursor:pointer;font-weight:600;padding:15px 0}details>div{padding:0 0 18px}pre{font:14px/1.55 ui-monospace,Consolas,monospace;white-space:pre-wrap;overflow-wrap:anywhere;background:var(--light);padding:16px;max-height:560px;overflow:auto}
code{font-family:ui-monospace,Consolas,monospace;font-size:.85em;overflow-wrap:anywhere}dl{display:grid;grid-template-columns:max-content 1fr;gap:6px 18px}dt{font-weight:600}dd{margin:0;overflow-wrap:anywhere}.proposed{border-left:3px solid #88a6a4;padding-left:15px}.source-note{font-size:.875rem}
footer{padding:24px 0;font-size:.875rem;color:var(--muted)}@media(max-width:700px){main{padding:20px 18px}.grid{grid-template-columns:1fr}.stats{gap:20px}h2{font-size:1.7rem}dl{grid-template-columns:1fr;gap:0}dd{margin-bottom:10px}details{padding:0 12px}.table-wrap{border-right:1px solid var(--line)}}
"""


def render_live_report(analysis):
    """Render a self-contained, script-free inspection report using escaped text."""
    if analysis.get("schema_version") != VERSION or analysis.get("semantic_score") is not None or analysis.get("expert_correctness") is not None:
        raise ValueError("Unsupported or scientifically promoted analysis")
    e = lambda value: escape(str(value), quote=True)
    def value(number):
        return "Pending" if number is None else e(number)
    def cost(row):
        return "Unreconciled / unavailable" if row["cost_usd"] is None else "$" + e(row["cost_usd"])
    def metric(row, field):
        number = row["counts"][field]
        return "Pending" if number is None else f'{e(number)} / {e(row["planned_evaluations"])}'
    style_hash = base64.b64encode(hashlib.sha256(STYLE.encode()).digest()).decode()
    csp = "default-src 'none'; style-src 'sha256-" + style_hash + "'; base-uri 'none'; form-action 'none'"
    rows = []
    resources = []
    for model in analysis["models"]:
        status = model["configuration_status"]
        label = CONFIG_LABELS[status]
        badge = "separate" if status.startswith("outside") else ""
        rows.append(f'<tr><th scope="row">{e(model["name"])}</th><td>{e(model["attempted_evaluations"])} / 30</td>'
                    f'<td>{e(model["completed_evaluations"])}</td><td>{e(model["incomplete_or_failed_evaluations"])}</td>'
                    f'<td>{metric(model,"schema_valid")}</td><td>{metric(model,"status_agreement")}</td>'
                    f'<td>{metric(model,"mechanical_agreement")}</td><td>{value(model["route_weighted_mechanical_agreement"])}</td>'
                    f'<td>{cost(model["evaluation_cost"])}</td><td>{cost(model["smoke_cost"])}</td></tr>')
        resources.append(f'<tr><th scope="row">{e(model["name"])}</th><td><span class="badge {badge}">{e(label)}</span></td>'
                         f'<td>{e(model["observed_smokes"])} / 2</td><td>{value(model["maximum_reported_combined_tokens"])}</td>'
                         f'<td>{e(model["nominal_cap_exceptions"])}</td><td>{e(model["tolerance_cap_exceptions"])}</td>'
                         f'<td>{e(model["late_evaluation_cap_exceptions"])} </td><td>{e(model["unknown_accounting_attempts"])}</td></tr>')
    contrast = analysis["author_overlap"]
    if contrast["difference_overlap_minus_others"] is None:
        contrast_html = '<p class="pending">Pending complete coverage of all 180 planned evaluation attempts. Missing jobs are not converted into fabricated failures or a smaller comparison group.</p>'
    else:
        difference = Decimal(contrast["difference_overlap_minus_others"]) * 100
        contrast_html = (f'<div class="grid"><div class="card"><h3>Fixed pair: Fable 5.2 + GPT-6 Astra</h3><strong>{e(contrast["overlap_mean"])}</strong><p>Route-weighted joint mechanical agreement</p></div>'
                         f'<div class="card"><h3>Fixed other four systems</h3><strong>{e(contrast["other_mean"])}</strong><p>Route-weighted joint mechanical agreement</p></div></div>'
                         f'<p><strong>Pair minus other four: {e(_number(difference))} percentage points.</strong> This is the all-model requested-setting contrast; separately labeled resource configurations remain included.</p>')
    if contrast["bounded_difference_overlap_minus_others"] is None:
        bounded = '<p class="notice">The fixed-group bounded contrast is unavailable while any configuration is incomplete, has unknown accounting, or has an observation above the prespecified tolerance. The groups are not silently reduced.</p>'
    else:
        bounded = f'<p>The same fixed-group contrast is available in the observed-within-tolerance view: {e(_number(Decimal(contrast["bounded_difference_overlap_minus_others"])*100))} percentage points.</p>'
    family_contrasts = ""
    if contrast["family_contrasts"]:
        family_contrasts = ('<details><summary>Inspect the ten family-level paired differences</summary><div class="table-wrap"><table>'
            '<caption>' + e(RESOURCE_LABEL) + ' · descriptive pair-minus-four differences</caption><thead><tr><th>Family</th><th>Route</th><th>Difference (percentage points)</th></tr></thead><tbody>' +
            "".join(f'<tr><td>{e(row["family_id"])}</td><td>{e(row["route"])}</td><td>{e(_number(Decimal(row["difference_overlap_minus_others"])*100))}</td></tr>'
                    for row in contrast["family_contrasts"]) + '</tbody></table></div></details>')
    case_map = {case["packet"]["packet_id"]: case for case in analysis["cases"]}
    detail_sections = []
    for model in analysis["models"]:
        requests = [row for row in analysis["observed_requests"] if row["model"] == model["model_id"]]
        entries = []
        for record in sorted(requests, key=lambda row: (row["phase"] == "evaluation", row["request_id"])):
            case = case_map[record["packet_id"]]
            resource = record["resource_usage"]
            raw = record["response_text"] if record["response_text"] is not None else "No visible response is available for this attempted request."
            title = f'{record["phase"]} · {case["family_id"]} / {case["packet"]["route"]} · {record["outcome"].replace("_", " ")}'
            proposed = ""
            if record["phase"] != "smoke_echo":
                proposed = (f'<div class="proposed"><h4>AI-proposed reference</h4><p><strong>{e(case["gold"]["candidate_disposition"])}</strong>: {e(case["gold"]["candidate_interpretation"])}</p>'
                            '<p class="source-note">Candidate interpretation for inspection; no qualified human gold or semantic correctness score.</p></div>')
            documents = "".join(f'<h4>{e(doc["title"])}</h4>' + "".join(f'<p><code>{e(p["paragraph_id"])}</code><br>{e(p["text"])}</p>' for p in doc["paragraphs"]) for doc in case["packet"]["documents"])
            entries.append(f'<details><summary>{e(title)}</summary><div><dl><dt>Request</dt><dd><code>{e(record["request_id"])}</code></dd>'
                           f'<dt>Provider generation ID</dt><dd><code>{e(record["generation_id"] or "Not available")}</code></dd><dt>Reported model</dt><dd>{e(record["reported_model"] or "Not available")}</dd>'
                           f'<dt>Termination</dt><dd>{e(record["finish_reason"] or "unresolved")}</dd><dt>Reported combined tokens</dt><dd>{value(resource["combined_tokens"])}</dd>'
                           f'<dt>Reasoning / visible breakdown</dt><dd>{value(resource["reasoning_tokens"])} / {value(resource["visible_tokens"])}</dd>'
                           f'<dt>Joint mechanical credit</dt><dd>{e(record["metrics"]["mechanical_agreement"]) if record["phase"] == "evaluation" else "Smoke — excluded"}</dd></dl>'
                           f'<h4>Saved visible response</h4><pre>{e(raw)}</pre>{proposed}'
                           f'<details><summary>Inspect reported token-accounting fields</summary><div><pre>{e(json.dumps(record["accounting_evidence"],ensure_ascii=False,indent=2))}</pre></div></details>'
                           f'<details><summary>Inspect the supplied synthetic dossier</summary><div>{documents}</div></details></div></details>')
        family_metrics = "".join(f'<tr><td>{e(row["family_id"])}</td><td>{e(row["route"])}</td><td>{e(row["attempted"])} / 3</td>'
            f'<td>{value(row["counts"]["schema_valid"])}</td><td>{value(row["counts"]["status_agreement"])}</td>'
            f'<td>{value(row["counts"]["mechanical_agreement"])}</td><td>{value(row["joint_proportion"])}</td></tr>' for row in model["family_metrics"])
        route_metrics = "".join(f'<tr><td>{e(row["route"])}</td><td>{e(row["family_count"])}</td><td>{e(row["attempted"])} / {e(row["planned"])}</td>'
            f'<td>{value(row["counts"]["schema_valid"])}</td><td>{value(row["counts"]["status_agreement"])}</td>'
            f'<td>{value(row["counts"]["mechanical_agreement"])}</td><td>{value(row["mean_family_joint_proportion"])}</td></tr>' for row in model["route_metrics"])
        outcomes = "".join(f'<dt>{e(name.replace("_"," "))}</dt><dd>{e(count)}</dd>' for name,count in sorted(model["outcome_counts"].items()))
        trace = f'<details><summary>Inspect system identity, coverage and scorer components</summary><div><dl><dt>Model pin</dt><dd>{e(model["model_id"])}</dd><dt>Provider route</dt><dd>{e(model["provider_tag"] or "Not supplied")}</dd>'
        trace += f'<dt>Provider name</dt><dd>{e(model["provider_name"] or "Not supplied")}</dd><dt>Reported model versions</dt><dd>{e(", ".join(model["reported_models"]) or "Not yet observed")}</dd></dl>'
        trace += ('<h4>Observed outcome types</h4><dl>' + outcomes + '</dl>') if outcomes else '<p>No observed outcome types yet.</p>'
        trace += f'<div class="table-wrap"><table><caption>{e(RESOURCE_LABEL)} · family components</caption><thead><tr><th>Family</th><th>Route</th><th>Attempted / planned</th><th>Schema</th><th>Candidate state</th><th>Joint mechanical</th><th>Joint proportion</th></tr></thead><tbody>{family_metrics}</tbody></table></div>'
        trace += f'<div class="table-wrap"><table><caption>{e(RESOURCE_LABEL)} · route components</caption><thead><tr><th>Route</th><th>Family clusters</th><th>Attempted / planned</th><th>Schema</th><th>Candidate state</th><th>Joint mechanical</th><th>Mean family joint proportion</th></tr></thead><tbody>{route_metrics}</tbody></table></div></div></details>'
        detail_sections.append(f'<section><h2>{e(model["name"])}</h2><p class="caption">{e(RESOURCE_LABEL)} · {e(CONFIG_LABELS[model["configuration_status"]])}</p>'
                               + trace + ("".join(entries) if entries else '<p class="pending">No observations available.</p>') + '</section>')
    limits = "".join(f'<li>{e(item)}</li>' for item in analysis["limits"])
    ledger = json.dumps(analysis.get("ledger"), ensure_ascii=False, indent=2, default=str)
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{e(csp)}"><title>FDA Bench · observed development results</title><style>{STYLE}</style></head><body><main>
<header><div class="eyebrow">TV-4 / FDA Bench · local evidence report</div><h1>Observed review results.</h1>
<p>Saved responses against thirty synthetic packets and AI-proposed answers. Mechanical agreement is an engineering diagnostic; semantic and expert correctness remain unadjudicated.</p>
<p class="caption">Requested setting: {e(RESOURCE_LABEL)}. Achieved usage and resource exceptions are shown for every configuration.</p>
<div class="stats"><div><strong>{e(analysis["observed_evaluation_attempts"])} / 180</strong>evaluation attempts</div><div><strong>{e(analysis["observed_smoke_attempts"])} / 12</strong>transport checks</div><div><strong>10</strong>dependent family clusters</div></div>
<p><a href="mvp.html">Explore dossiers and proposed answers</a> · <a href="../mvp/LIVE-PREREGISTRATION-22NOV2026.md">Read the prospective analysis rule</a></p></header>
<section><h2>The complete requested-setting record</h2><p>All model configurations remain visible. Counts use the fixed thirty planned evaluation cases; unattempted cases stay pending. Attempted failures, truncated answers and malformed outputs earn zero mechanical success. The route-weighted proportion stays pending until all thirty attempts are recorded.</p>
<div class="table-wrap"><table><caption>{e(RESOURCE_LABEL)} · candidate-state and citation-address diagnostics; no semantic accuracy claim</caption><thead><tr><th>System</th><th>Attempted / planned</th><th>Transport completed</th><th>Transport incomplete</th><th>Schema / 30</th><th>Candidate state / 30</th><th>Joint mechanical / 30</th><th>Route-weighted proportion</th><th>Evaluation cost</th><th>Smoke cost</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div></section>
<section><h2>Observed resource use</h2><p>OpenRouter's reported completion count already includes reasoning. The combined count is used once; reasoning and visible tokens are shown separately when available. The common +10 analysis tolerance is prespecified, not a verified Gemini guarantee. Nominal exceptions above 4,096 are also shown.</p>
<p>A single observation above 4,106 moves the whole configuration outside the bounded view. Unknown accounting is labeled separately. No difficult response is selectively removed from the all-model table.</p>
<div class="table-wrap"><table><caption>{e(RESOURCE_LABEL)} · flags cover smoke and evaluation observations</caption><thead><tr><th>System</th><th>Configuration status</th><th>Smokes observed</th><th>Maximum combined</th><th>Above 4,096</th><th>Above 4,106</th><th>Later evaluation exceptions</th><th>Unknown accounting</th></tr></thead><tbody>{''.join(resources)}</tbody></table></div></section>
<section><h2>Author-overlap sensitivity</h2><p>The fixed Fable 5.2/GPT-6 Astra pair is compared with the fixed other four systems on the same cases. Within-case model-group means are averaged across variants, families and the prespecified route weights. Thirty variants form ten family clusters.</p>{contrast_html}{bounded}{family_contrasts}
<p>This is possible author-overlap/self-preference sensitivity, not capability or causal evidence. Shared conventions, prompt fit, answer-key preferences and other model differences cannot be separated by this small observational comparison. No inferential p-value or model ranking is presented.</p></section>
<section><h2>Trace the observations</h2><dl><dt>Run</dt><dd>{e(analysis["run_id"])}</dd><dt>Frozen plan SHA-256</dt><dd><code>{e(analysis["plan_sha256"])}</code></dd></dl><details><summary>Inspect collector ledger summary</summary><div><pre>{e(ledger)}</pre></div></details><ul>{limits}</ul></section>
{''.join(detail_sections)}
<footer>Angela N. Johnson, PhD, RAC · study lead. Flame Johnson (The Real Cat Labs) · regulatory pattern drafting. TV-4 · instrument and engineering.<br>Local HTML. No model requests, scripts, uploads, remote assets or browser storage. The supplied report does not independently authenticate provider receipts or establish expert gold.</footer>
</main></body></html>'''
