"""Build a self-contained local explorer, optionally with saved observations.

Purpose: turn the frozen synthetic corpus into a reviewable offline page.
Contract: write only demo/mvp.html; --check is read-only. --results reads a local
collector DTO, never requests a model or uploads material. Byte/source drift and
malformed observations stop the build. Evidence: mvp/tests/test_mvp_report.py.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from fda_bench.mvp_report import render_mvp_report  # noqa: E402
from fda_bench.synthetic_mvp import generate_mvp_cases  # noqa: E402


def _unique(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError("Duplicate observation JSON key")
        value[key] = item
    return value


def _constant(value):
    raise ValueError(f"Nonstandard JSON constant: {value}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, help="Local tv4-mvp-observations-1 JSON; omitted models remain pending")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    observations = None
    if args.results is not None:
        raw = args.results.read_bytes()
        if len(raw) > 8 * 1024 * 1024:
            raise ValueError("Observation artifact exceeds the local 8 MiB parse limit")
        observations = json.loads(raw, object_pairs_hook=_unique, parse_constant=_constant)
    rendered = render_mvp_report(generate_mvp_cases(), observations).encode("utf-8")
    target = ROOT / "demo" / "mvp.html"
    if target.is_symlink() or target.resolve() != target:
        raise ValueError("Refusing linked report destination")
    if args.check:
        if not target.is_file() or target.read_bytes() != rendered:
            raise ValueError("MVP explorer drift")
    else:
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(rendered)
    print(json.dumps({"status": "verified" if args.check else "written", "file": "demo/mvp.html",
                      "bytes": len(rendered), "sha256": hashlib.sha256(rendered).hexdigest(),
                      "model_requests": 0, "saved_observations_loaded": observations is not None}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
