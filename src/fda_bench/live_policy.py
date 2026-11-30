"""Prospective resource and key checks for the authorized smoke-first run.

Observed resource classification and dollar accounting are separate. An output
above the comparison threshold remains an observation, not a reason to erase
its bill or selectively remove a difficult evaluation. A passed smoke cannot
establish a universal provider guarantee. The policy is frozen before any call.
"""
from datetime import datetime, timezone
from decimal import Decimal
from .budget import BudgetError, decimal_amount

REQUESTED_CAP = 4096
ANALYTICAL_TOLERANCE = 10
RESOURCE_POLICY = {
    "version": "smoke-first-22NOV2026",
    "requested_cap": REQUESTED_CAP,
    "tolerance_tokens": ANALYTICAL_TOLERANCE,
    "comparison_threshold": REQUESTED_CAP + ANALYTICAL_TOLERANCE,
    "combined_field": "usage.completion_tokens",
    "reasoning_is_subset": True,
    "tolerance_scope": "Common study tolerance informed by Alibaba; not a verified Gemini allowance",
    "configuration_rule": "Any smoke/evaluation threshold breach or unknown combined accounting separates the whole configuration",
    "smoke_order": "Gemini echo and schema first, then echo/schema pairs for the other five",
    "evaluation_boundary": "A collection invocation cannot cross from smoke into evaluation",
    "financial_rule": "Observed cap flags do not waive dollar reservations, incident holds, or the USD45 project stop",
}


def _token(value):
    return type(value) is int and value >= 0


def classify_usage(usage, native=None):
    """Classify documented total C, never C+R: R is already inside C.

    Missing R permits a known total with unknown visible/reasoning breakdown.
    Malformed R or contradictory metadata is disclosed as unknown accounting.
    Native output fields are retained separately; their additive semantics have
    not been established by the generation API's schema.
    """
    usage = usage if type(usage) is dict else {}
    native = native if type(native) is dict else {}
    total = usage.get("completion_tokens")
    details = usage.get("completion_tokens_details")
    reasoning = details.get("reasoning_tokens") if type(details) is dict else None
    reasons = []
    if not _token(total):
        reasons.append("missing_or_invalid_combined_total")
    if details is not None and type(details) is not dict:
        reasons.append("malformed_reasoning_details")
    if reasoning is not None and (not _token(reasoning) or (_token(total) and reasoning > total)):
        reasons.append("invalid_reasoning_subset")
    # Differences are not repaired using an invented addition formula. This is
    # conservative comparison eligibility, not an allegation of bad billing.
    native_completion = native.get("native_tokens_completion")
    if native_completion is not None and (not _token(native_completion) or
            (_token(total) and native_completion != total)):
        reasons.append("native_completion_disagrees_with_response_total")
    native_reasoning = native.get("native_tokens_reasoning")
    if native_reasoning is not None and (not _token(native_reasoning) or
            (_token(total) and native_reasoning > total) or
            (_token(reasoning) and native_reasoning != reasoning)):
        reasons.append("native_reasoning_disagrees_with_response_breakdown")
    known = not reasons
    combined = total if _token(total) else None
    valid_reasoning = reasoning if _token(reasoning) and combined is not None and reasoning <= combined else None
    return {"combined_tokens": combined, "reasoning_tokens": valid_reasoning,
            "visible_tokens": combined - valid_reasoning if valid_reasoning is not None else None,
            "accounting_status": "known" if known else "unknown",
            "accounting_notes": reasons, "combined_source": "usage.completion_tokens",
            "nominal_exceeded": combined > REQUESTED_CAP if combined is not None else None,
            "tolerance_exceeded": combined > REQUESTED_CAP + ANALYTICAL_TOLERANCE if combined is not None else None,
            "requested_cap": REQUESTED_CAP, "tolerance_tokens": ANALYTICAL_TOLERANCE}


def key_budget_receipt(payload, *, required_usd, now=None):
    """Return only allowed metadata; never retain a key label or account IDs.

    A finite direct limit OR an applicable enforced budget meets the user's
    capped-key condition. A larger/shared/resetting remote cap never replaces
    the persistent local project ledger. This function is read-only.
    """
    if type(payload) is not dict or type(payload.get("data")) is not dict:
        raise ValueError("Key metadata requires a data object")
    data = payload["data"]
    if data.get("is_management_key") is True or data.get("is_provisioning_key") is True:
        raise ValueError("Use an inference credential, not a management credential")
    now = now or datetime.now(timezone.utc)
    expires = data.get("expires_at")
    if expires is not None:
        if type(expires) is not str:
            raise ValueError("Invalid key expiry metadata")
        expiry = datetime.fromisoformat(expires.replace("Z", "+00:00"))
        if expiry.tzinfo is None or expiry <= now:
            raise ValueError("Inference credential has expired")
    budgets = []
    def add(limit, remaining, reset, scope):
        if limit is None and remaining is None:
            return
        if limit is None or remaining is None:
            raise ValueError("Incomplete spending-cap metadata")
        limit, remaining = decimal_amount(limit), decimal_amount(remaining)
        if remaining > limit or reset not in (None, "daily", "weekly", "monthly", "lifetime"):
            raise ValueError("Inconsistent spending-cap metadata")
        budgets.append({"scope": scope, "limit_usd": str(limit), "remaining_usd": str(remaining),
                        "reset_interval": reset})
    add(data.get("limit"), data.get("limit_remaining"), data.get("limit_reset"), "direct_key")
    rows = data.get("budgets", [])
    if type(rows) is not list:
        raise ValueError("Invalid applicable-budget metadata")
    if data.get("effective_budget") is not None:
        rows = [*rows, data["effective_budget"]]
    allowed_scopes = {"key", "key_limit", "api_key", "member", "workspace", "workspace_default_member", "workspace_default_key"}
    for item in rows:
        if type(item) is not dict:
            raise ValueError("Invalid applicable budget")
        add(item.get("limit_usd"), item.get("remaining_usd"), item.get("reset_interval"),
            item.get("scope") if item.get("scope") in allowed_scopes else "other_applicable_budget")
    if not budgets:
        raise BudgetError("No finite enforced provider budget was reported; the approved capped-key condition is unmet")
    required = decimal_amount(required_usd)
    remaining = min(Decimal(row["remaining_usd"]) for row in budgets)
    if remaining < required:
        raise BudgetError("The provider budget cannot cover the next reserved request")
    return {"checked_at": now.isoformat(), "finite_provider_cap_verified": True,
            "effective_remaining_usd": str(remaining), "required_for_next_request_usd": str(required),
            "expires_at": expires, "budgets": budgets,
            "limit_scope": "Remote applicable caps; project USD45 ledger remains authoritative across resets",
            "inference_requests": 0}
