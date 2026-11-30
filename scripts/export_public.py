"""Export the curated public copy of FDA Dossier Bench into a separate git working tree.

Version 0.3 · 30NOV2026 · Flame Johnson (The Real Cat Labs)
(v0.3: addendum 1, Claude Opus 5.5, as run-5 with its own plan, preregistration and report)

Practical: the working folder holds three weeks of process (design checkpoints, a
legacy 255-test instrument for an earlier contract, review rounds, archives). The
public repository holds what a reader needs to understand, rerun and check the
benchmark: the MVP code and data, the run plan and its preregistration, the
answer-key quality gate with every panel verdict, the explorer and the results.
This script copies exactly that list, scrubs absolute local paths, refuses to
copy anything that looks like a credential, and prints what it wrote. Rerun it
after any change; the public tree is never edited by hand.

Philosophical: a public repository is a publication, not a backup. Choosing what
goes in is an editorial act, so the choice lives in code where it can be read
and argued with, instead of in someone's memory of which folder they dragged.

Fail loud: a listed file that is missing stops the export; a secret-shaped string
stops the export; a hash-bound file whose bytes would change under scrubbing
stops the export rather than silently breaking the run plan's bindings.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# (path or glob relative to ROOT, why it is public)
MANIFEST = [
    ("src/fda_bench/synthetic_mvp.py", "corpus renderer, public projection and mechanical scorer"),
    ("src/fda_bench/mvp_runner.py", "collector: frozen requests, budget ledger, transport"),
    ("src/fda_bench/budget.py", "durable spending ledger"),
    ("src/fda_bench/live_policy.py", "token-cap and key-budget policy"),
    ("src/fda_bench/live_analysis.py", "observed-results analysis and report"),
    ("src/fda_bench/mvp_report.py", "the case explorer"),
    ("scripts/build_synthetic_mvp.py", "rebuild or byte-check the corpus"),
    ("scripts/build_mvp_report.py", "rebuild or byte-check the explorer"),
    ("scripts/run_synthetic_mvp.py", "collector CLI"),
    ("scripts/build_live_report.py", "results page builder"),
    ("scripts/check_live_readiness.py", "readiness receipt"),
    ("scripts/snapshot_mvp_catalog.py", "endpoint quote snapshot"),
    ("scripts/snapshot_catalog.py", "catalog fetch helper"),
    ("scripts/export_public.py", "this export, so the public tree can be regenerated"),
    ("design/pilot-v0.2.json", "the six-model roster the run plan reads"),
    ("design/pattern-intake.json", "human-study boundary: no human-authored pattern or sign-off is claimed"),
    ("design/reviewer-registry.json", "human-study boundary: no verified reviewer"),
    ("design/release-approvals.json", "human-study boundary: no release approval"),
    ("mvp/CONTENT.md", "corpus contract and exact scoring limits"),
    ("mvp/RUN.md", "run guide"),
    ("mvp/LIVE-PREREGISTRATION-22NOV2026.md", "preregistration and its dated amendments"),
    ("mvp/run-plan.json", "the frozen 192-request plan of the completed run"),
    ("archives/run-plan-26NOV2026-run1.json", "plan as executed by run 1 (halted)"),
    ("archives/run-plan-30NOV2026-run2.json", "plan as executed by run 2 (halted)"),
    ("archives/run-plan-30NOV2026-run3.json", "plan as executed by run 3 (halted)"),
    ("mvp/RUN-INCIDENT-01-26NOV2026.md", "the run incident, its corrections and both fixes"),
    ("mvp/ADDENDUM-01-OPUS-5.5-30NOV2026.md", "addendum 1 preregistration: Claude Opus 5.5, added after the results"),
    ("mvp/addendum-opus-5.5/run-plan.json", "addendum 1 frozen plan"),
    ("mvp/addendum-opus-5.5/catalog/*", "addendum 1 endpoint quote"),
    ("mvp/addendum-opus-5.5/observations-detail.json", "addendum 1 every result"),
    ("mvp/addendum-opus-5.5/analysis.json", "addendum 1 scored analysis"),
    ("scripts/run_addendum.py", "addendum 1 collector and analysis (hash-bound to its plan)"),
    ("scripts/report_addendum.py", "addendum 1 report: runs the bound analysis with a Decimal-safe writer"),
    ("mvp/observations.json", "per-model mechanical aggregates of the completed run"),
    ("mvp/observations-detail.json", "every evaluation and smoke result of the completed run"),
    ("mvp/live-analysis.json", "the results analysis, including the author-overlap contrast"),
    ("mvp/smoke-checkpoint.json", "the smoke checkpoint the evaluations were released on"),
    ("mvp/data/*", "public packets, answer key, pattern records, manifest"),
    ("mvp/catalog/*", "endpoint quotes the plan was priced on"),
    ("mvp/tests/*.py", "behavioral tests"),
    ("research/synthetic-mvp-sources.md", "the 16 primary-source records behind the scenarios"),
    ("research/synthetic-mvp-sources.json", "same, machine-readable"),
    ("research/LIVE-TRANSPORT-22NOV2026.md", "transport evidence"),
    ("research/benchmark-landscape.md", "what exists already and where this differs"),
    ("reviews/synthetic-mvp-regulatory-review.md", "source-verification review of the corpus"),
    ("reviews/synthetic-mvp-adversarial-review.md", "adversarial review of the corpus"),
    ("reviews/flame-synthetic-feedback-18NOV2026/README.md", "how the pattern set was drafted"),
    ("reviews/flame-synthetic-feedback-18NOV2026/synthetic-pattern-feedback-flame-r2-25NOV2026.json", "the pattern set the corpus reads (hash-bound)"),
    ("quality/QUALITY-GATE-PROTOCOL-25NOV2026.md", "the answer-key quality gate"),
    ("quality/DEVIATION-*.md", "dated deviations"),
    ("quality/ASTRA-REVIEW-*.md", "the cross-model design reviews, as written"),
    ("quality/AUTHORIZATION.json", "the spending authorization the gate enforces"),
    ("quality/FREEZE*.json", "frozen hashes"),
    ("quality/fetch_sources.py", "fetch and hash the 19 primary sources"),
    ("quality/sources/receipts.json", "source hashes and retrieval receipts"),
    ("quality/oracles.py", "computation checks"),
    ("quality/panel.py", "the review panel"),
    ("quality/panel_cross.py", "objections, cross-examination, gate decision"),
    ("quality/build_plants.py", "planted-error construction"),
    ("quality/planted/*", "the ten planted errors"),
    ("quality/repairs/*", "repairs drafted and applied"),
    ("quality/results/**/*.json", "every panel verdict, judge ruling and summary"),
    ("demo/mvp.html", "the case explorer"),
    ("demo/live-results.html", "observed results, once collected"),
    ("demo/addendum-opus-5.5.html", "addendum 1 results"),
    ("evidence/live-readiness-checks.json", "readiness receipt"),
]
# Primary-source texts are not redistributed (some are not US-government works);
# quality/fetch_sources.py re-fetches them and checks every byte against receipts.json.
# Real key shapes only: the tests carry obvious fixtures such as "sk-or-testnotasecret".
NEVER = [re.compile(p) for p in (r"sk-or-v1-[0-9a-f]{32,}", r"BEGIN [A-Z ]*PRIVATE KEY-----")]


def live_secrets():
    """The project's actual key, read in memory only, so the export can prove its absence."""
    import os
    env = Path(os.environ.get("LOCALAPPDATA", "")) / "TV4FDABench" / ".env"
    if not env.exists():
        return []
    return [m.group(1) for m in re.finditer(r"OPENROUTER_API_KEY\s*=\s*(\S+)", env.read_text(encoding="utf-8-sig"))]
# Any user-home prefix, plus this working folder's own prefix (derived, not spelled out).
_HOME = r"(?:file:///)?[A-Za-z]:[\\/]+Users[\\/]+[^\\/\s]+[\\/]+"
_HERE = "|".join(r"(?:file:///)?" + re.escape(str(ROOT).replace("\\", sep)) + r"[\\/]+" for sep in ("\\", "/"))
LOCAL_PATH = re.compile(f"(?i)(?:{_HERE})|{_HOME}")


# Overlay: repository-root files that exist only for the public copy.
OVERLAY = ROOT / "public"
# Saved run records live outside the package (a local, unsynced runtime folder per run).
# Only the per-request records are published: responses, billing receipts and scored
# results. Credential fingerprints, key-budget receipts and the SQLite ledger stay local;
# the ledger is represented by its snapshot, written by the run's own `status` action.
RUNS = {
    "run-1": ("TV4FDABench", "synthetic-development-18NOV2026", "halted at its first request (incident 1)"),
    "run-2": ("FDABench-run2", "synthetic-development-18NOV2026", "halted at its first request (incident 1, same cause)"),
    "run-3": ("FDABench-run3", "synthetic-development-18NOV2026", "halted after 11 evaluations (incident 1, third form)"),
    "run-4": ("FDABench-run4", "synthetic-development-18NOV2026", "the completed run"),
    "run-5": ("FDABench-run5", "addendum-opus-5.5-30NOV2026", "addendum 1, Claude Opus 5.5, added after the results"),
}


def run_files():
    import os
    local = Path(os.environ.get("LOCALAPPDATA_BASE", Path.home() / "AppData" / "Local"))
    out = []
    for name, (base, sub, _why) in RUNS.items():
        results = local / base / "TV4FDABench" / sub / "results" if base != "TV4FDABench"             else local / "TV4FDABench" / sub / "results"
        if not results.exists():
            raise SystemExit(f"EXPORT FAILURE: no results folder for {name} at {results}")
        for f in sorted(results.glob("*.json")):
            out.append((f, f"runs/{name}/results/{f.name}"))
        snap = local / base / "ledger-snapshot.json" if base != "TV4FDABench" else local / "TV4FDABench" / "ledger-snapshot-run-1.json"
        if snap.exists():
            out.append((snap, f"runs/{name}/ledger-snapshot.json"))
    return out


WORKSPACE = re.compile(r'("workspace_id"\s*:\s*)"[0-9a-fA-F-]{36}"')


def redact(rel: str, data: bytes) -> bytes:
    """REDACTIONS.md: the account's workspace_id becomes "[redacted]" in run records
    and the observation detail. Nothing else is altered, and nothing hash-bound."""
    if rel.startswith("runs/") or rel in {"mvp/observations-detail.json", "mvp/addendum-opus-5.5/observations-detail.json"}:
        return WORKSPACE.sub(r'\1"[redacted]"', data.decode("utf-8")).encode("utf-8")
    return data


def account_ids():
    """The real workspace id, read from a private receipt, so its absence can be proven."""
    import os
    local = Path(os.environ.get("LOCALAPPDATA_BASE", Path.home() / "AppData" / "Local"))
    for f in [*(local / "FDABench-run4").rglob("*.billing.json"), *(local / "FDABench-run5").rglob("*.billing.json")]:
        m = WORKSPACE.search(f.read_text(encoding="utf-8"))
        if m:
            return [m.group(0).split('"')[-2]]
    return []


def still_json(rel: str, data: bytes) -> bytes:
    """A redaction that breaks a record is worse than none (30 Nov 2026: a lost back
    reference would have published 384 invalid JSON files). Every JSON file must parse."""
    if rel.endswith(".json"):
        try:
            json.loads(data.decode("utf-8"))
        except ValueError as error:
            raise SystemExit(f"EXPORT FAILURE: {rel} is not valid JSON after export ({error})")
    return data


def bound_files():
    bound = set()
    for name in ("mvp/run-plan.json", "mvp/addendum-opus-5.5/run-plan.json"):
        bound |= set(json.loads((ROOT / name).read_text(encoding="utf-8"))["bindings"])
    return bound


def export(dest: Path, dry: bool):
    bound = bound_files()
    secrets = live_secrets() + account_ids()
    if len(secrets) < 2:
        raise SystemExit("EXPORT FAILURE: could not load the key and the account id to prove their absence")
    written = []
    for pattern, _why in MANIFEST:
        matches = sorted(p for p in ROOT.glob(pattern) if p.is_file() and "__pycache__" not in p.parts)
        if not matches and not pattern.endswith("live-results.html"):
            raise SystemExit(f"EXPORT FAILURE: nothing matches {pattern}")
        for src in matches:
            rel = src.relative_to(ROOT).as_posix()
            data = still_json(rel, redact(rel, src.read_bytes()))
            decoded = data.decode("utf-8", errors="ignore")
            if any(s and s in decoded for s in secrets):
                raise SystemExit(f"EXPORT REFUSED: the project key appears in {rel}")
            for rx in NEVER:
                if rx.search(decoded):
                    raise SystemExit(f"EXPORT REFUSED: secret-shaped string in {rel}")
            if src.suffix in {".md", ".json", ".py", ".txt", ".html", ".jsonl"}:
                text = data.decode("utf-8")
                scrubbed = LOCAL_PATH.sub("", text)
                if scrubbed != text:
                    if rel in bound:
                        raise SystemExit(f"EXPORT FAILURE: {rel} is hash-bound to the run plan and contains a local path")
                    data = scrubbed.encode("utf-8")
            written.append((rel, hashlib.sha256(data).hexdigest(), len(data)))
            if not dry:
                out = dest / rel
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(data)
    extra = [(f, f.relative_to(OVERLAY).as_posix()) for f in sorted(OVERLAY.rglob("*")) if f.is_file()] + run_files()
    for src, rel in extra:
        data = still_json(rel, redact(rel, src.read_bytes()))
        decoded = data.decode("utf-8", errors="ignore")
        if any(s and s in decoded for s in secrets) or any(rx.search(decoded) for rx in NEVER):
            raise SystemExit(f"EXPORT REFUSED: secret-shaped string in {rel}")
        if src.suffix in {".md", ".json", ".py", ".txt", ".html", ".yml"}:
            data = LOCAL_PATH.sub("", data.decode("utf-8")).encode("utf-8")
        written.append((rel, hashlib.sha256(data).hexdigest(), len(data)))
        if not dry:
            out = dest / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(data)
    for rel, digest, size in written:
        print(f"{digest[:12]} {size:>9} {rel}")
    print(f"{len(written)} files{' (dry run)' if dry else ''}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("dest", type=Path)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if not a.dry_run and not (a.dest / ".git").exists():
        sys.exit("Destination must be a git working tree")
    export(a.dest, a.dry_run)
