"""Build the local results report from actual saved collector observations only.

No missing artifact is replaced with illustrative data. The prospective corpus
must reproduce exactly, detail must bind the exact plan bytes, and report output
is escaped/static. This is an evaluator report, never a model-input projection.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from fda_bench.live_analysis import analyze_live_run, render_live_report
from fda_bench.synthetic_mvp import generate_mvp_cases
from build_synthetic_mvp import build_payloads


def _unique(pairs):
    output = {}
    for key, value in pairs:
        if key in output:
            raise ValueError("Duplicate saved JSON key")
        output[key] = value
    return output


def read(path):
    raw = path.read_bytes()
    if len(raw) > 32 * 1024 * 1024:
        raise ValueError("Saved report input exceeds32MiB")
    def invalid(_):
        raise ValueError("Nonfinite JSON is not accepted")
    return raw, json.loads(raw, object_pairs_hook=_unique, parse_constant=invalid)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, default=ROOT / "mvp/observations-detail.json")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for name, expected in build_payloads().items():
        if (ROOT / "mvp/data" / name).read_bytes() != expected:
            raise ValueError("Frozen synthetic corpus drift: " + name)
    plan_raw, plan = read(ROOT / "mvp/run-plan.json")
    detail_raw, detail = read(args.results)
    analysis = analyze_live_run(plan, detail, generate_mvp_cases(), plan_sha256=hashlib.sha256(plan_raw).hexdigest())
    analysis["detail_sha256"] = hashlib.sha256(detail_raw).hexdigest()
    payloads = {ROOT / "mvp/live-analysis.json": (json.dumps(analysis, ensure_ascii=False, indent=2, allow_nan=False) + "\n").encode(),
                ROOT / "demo/live-results.html": render_live_report(analysis).encode()}
    for path, content in payloads.items():
        if path.is_symlink() or path.resolve() != path:
            raise ValueError("Refusing linked analysis/report destination")
        if args.check:
            if not path.is_file() or path.read_bytes() != content:
                raise ValueError("Observed report drift: " + path.name)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
    print(json.dumps({"status": "verified" if args.check else "written", "observed_evaluation_attempts": analysis["observed_evaluation_attempts"],
                      "observed_smoke_attempts": analysis["observed_smoke_attempts"], "model_requests": 0,
                      "files": {path.relative_to(ROOT).as_posix(): hashlib.sha256(raw).hexdigest() for path, raw in payloads.items()}}, indent=2))


if __name__ == "__main__":
    main()
