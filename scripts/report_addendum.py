"""Addendum 1 report: observations, analysis and HTML for the Claude Opus 5.5 run.

Version 1.0 · 30NOV2026 · Flame Johnson (The Real Cat Labs)

Practical: `run_addendum.py report` stops on a serialization bug found after collection. The
agreement count is a Decimal, and the JSON writer refuses it. That script is hash-bound to
the addendum plan (it is the collector that made every request), so it stays exactly as it
collected. This wrapper runs its observations and analysis functions unchanged. It only hands
them a writer that turns a whole-number Decimal into an integer and any other Decimal into its
exact string.

  LOCALAPPDATA=…\\FDABench-run5  python -B scripts/report_addendum.py

Philosophical: the plan binds the collector so that nobody can change how requests were made
after the fact. That binding also caught me changing a line of analysis code after the data
were in. That is the binding working, so the fix lives beside the bound file and not inside it.
"""
from __future__ import annotations

from decimal import Decimal
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import run_addendum as addendum  # noqa: E402  (verifies nothing by importing)


def _plain(value):
    if isinstance(value, Decimal):
        return int(value) if value == value.to_integral_value() else str(value)
    if isinstance(value, dict):
        return {k: _plain(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_plain(v) for v in value]
    return value


_save = addendum.save_json
addendum.save_json = lambda path, value: _save(path, _plain(value))


def main():
    addendum.verify_bundle()
    plan = addendum.read_json(addendum.PLAN)
    addendum.verify(plan, check_age=False)
    runtime = addendum.runtime_directory()
    with addendum.CollectionLedger(runtime / "spending.sqlite3", plan, cap_usd=addendum.CAP_USD,
                                   holdback_usd=addendum.HOLDBACK_USD) as ledger:
        detail = addendum.observations(plan, ledger, runtime)
    a = _plain(addendum.analyze(plan, detail))
    print(json.dumps({k: a[k] for k in ("mechanical_agreements", "route_weighted_mechanical_agreement", "outcome_counts",
                                        "supported_near_misses", "evaluation_cost_usd", "smoke_cost_usd",
                                        "maximum_reported_combined_tokens", "tolerance_cap_exceptions")}, indent=2))


if __name__ == "__main__":
    main()
