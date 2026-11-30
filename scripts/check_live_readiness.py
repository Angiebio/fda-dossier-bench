"""Run the smoke-first collector checks without a key or inference request.

The receipt establishes local implementation behavior only. Credential preflight,
real smoke observations, bills and model outcomes remain separate evidence.
Failure or a skipped browser check cannot inherit a prior passing receipt.
"""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))


def main():
    target = ROOT / "evidence/live-readiness-checks.json"
    receipt = {"checked_at": datetime.now(timezone.utc).isoformat(), "status": "running",
        "scope": "Offline implementation checks for the 22-Nov authorized smoke-first run",
        "python": sys.version.split()[0], "inference_requests_by_this_check": 0,
        "credential_access_by_this_check": False, "commands": []}
    def save():
        target.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8", newline="\n")
    save()
    suite = unittest.defaultTestLoader.discover(str(ROOT / "mvp/tests"))
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    receipt["tests"] = {"run": result.testsRun, "failures": len(result.failures),
                        "errors": len(result.errors), "skipped": len(result.skipped)}
    good = result.wasSuccessful() and not result.skipped and result.testsRun >= 113
    for args in (["scripts/build_synthetic_mvp.py", "--check"],
                 ["scripts/build_mvp_report.py", "--check"],
                 ["scripts/run_synthetic_mvp.py", "check"],
                 ["scripts/build_release.py", "--check"]):
        completed = subprocess.run([sys.executable, "-B", *args], cwd=ROOT, capture_output=True,
                                   text=True, encoding="utf-8", timeout=60)
        expected_block = args[0] == "scripts/build_release.py"
        passed = completed.returncode == 0
        if expected_block:
            status = json.loads(completed.stdout)
            passed = completed.returncode != 0 and status.get("status") == "blocked" and status.get("release_written") is False
        receipt["commands"].append({"command": ["python", "-B", *args], "exit_code": completed.returncode,
            "expected_qualified_release_block": expected_block, "check_passed": passed,
            "stdout": completed.stdout, "stderr": completed.stderr})
        good &= passed
    paths = [*ROOT.glob("src/fda_bench/mvp*.py"), *ROOT.glob("src/fda_bench/live*.py"),
             ROOT / "src/fda_bench/synthetic_mvp.py", ROOT / "src/fda_bench/budget.py",
             *ROOT.glob("mvp/tests/*.py"), ROOT / "scripts/run_synthetic_mvp.py",
             ROOT / "scripts/build_live_report.py", ROOT / "scripts/check_live_readiness.py",
             ROOT / "mvp/run-plan.json", ROOT / "mvp/LIVE-PREREGISTRATION-22NOV2026.md",
             ROOT / "research/LIVE-TRANSPORT-22NOV2026.md", *ROOT.glob("mvp/data/*")]
    receipt["source_sha256"] = {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                                for p in sorted(paths)}
    receipt["plan_sha256"] = hashlib.sha256((ROOT / "mvp/run-plan.json").read_bytes()).hexdigest()
    receipt["limits"] = ["Mocks and browser checks are not real model observations",
        "A finite provider cap must still be checked using the actual authorized credential",
        "Qualified human gold and semantic correctness remain pending",
        "The project ledger, not this offline check, establishes actual spending"]
    receipt["status"] = "passed" if good else "failed"
    save()
    print(json.dumps({"status": receipt["status"], "tests": receipt["tests"], "inference_requests": 0}))
    return int(not good)


if __name__ == "__main__":
    raise SystemExit(main())
