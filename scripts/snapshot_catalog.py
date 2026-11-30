"""Capture public model metadata without reading a credential or making inference calls.

Purpose: A dated price table is evidence; a remembered model nickname is not.
Contract: GET the public OpenRouter catalog, save its exact bytes and a SHA-256
receipt, then print a compact shortlist for a human to review. The hash provides
consistency, not authenticity. This script never selects models for evaluation.
Failure: HTTP/schema errors propagate before a successful receipt is written.
"""

from datetime import datetime, timezone
import argparse
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


MAX_METADATA_BYTES = 16 * 1024 * 1024


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ValueError("Public metadata redirects are not followed")


def fetch_metadata(url, *, opener=None):
    """Fetch one allowlisted, bounded JSON resource, without inferred trust.

    Redirects and encoded bodies are rejected before reading; both declared and
    observed sizes are bounded. A caller-injected opener exists for offline tests,
    not production arbitrary endpoints. No inference request or key is involved.
    Evidence: tests/test_catalog.py exercises redirect, URL, size and schema edges.
    """
    parsed = urlsplit(url)
    if (parsed.scheme != "https" or parsed.netloc != "openrouter.ai" or parsed.query or parsed.fragment
            or not re.fullmatch(r"/api/v1/models(?:/[a-z0-9.-]+/[a-z0-9:._-]+/endpoints)?", parsed.path)):
        raise ValueError("Metadata URL is outside the explicit public catalog surface")
    client = opener or build_opener(NoRedirect())
    request = Request(url, headers={"User-Agent": "TV4-FDA-Bench-research/0.3", "Accept-Encoding": "identity"})
    with client.open(request, timeout=45) as response:
        if response.geturl() != url or response.status != 200:
            raise ValueError("Metadata response changed origin/path or status")
        if response.headers.get("Content-Encoding", "identity").lower() != "identity":
            raise ValueError("Encoded metadata bodies are not accepted")
        length = response.headers.get("Content-Length")
        if length is not None and (not re.fullmatch(r"[0-9]+", length) or int(length) > MAX_METADATA_BYTES):
            raise ValueError("Declared metadata size exceeds the bound or is invalid")
        raw = response.read(MAX_METADATA_BYTES + 1)
        if len(raw) > MAX_METADATA_BYTES:
            raise ValueError("Observed metadata size exceeds the bound")
    value = json.loads(raw)
    if type(value) is not dict or "data" not in value:
        raise ValueError("Metadata requires a data envelope")
    return raw, value


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    target = root / "evidence" / "catalog"
    target.mkdir(parents=True, exist_ok=True)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--endpoints", action="store_true", help="Snapshot the six proposed models' public endpoints")
    args = parser.parse_args()
    if args.endpoints:
        ids = ("openai/gpt-6-astra", "anthropic/claude-fable-5.2", "google/gemini-4-carbon",
               "deepseek/deepseek-v4-pro-0813", "qwen/qwen4-max", "moonshotai/kimi-k3.1-pro")
        receipts = []
        for model_id in ids:
            url = "https://openrouter.ai/api/v1/models/" + model_id + "/endpoints"
            raw, value = fetch_metadata(url)
            path = model_id.replace("/", "--") + "--endpoints.json"
            (target / path).write_bytes(raw)
            receipts.append({"source": url, "file": path,
                             "retrieved_at": datetime.now(timezone.utc).isoformat(),
                             "sha256": hashlib.sha256(raw).hexdigest()})
            for endpoint in value.get("data", {}).get("endpoints", []):
                print(json.dumps({"model": model_id, **{key: endpoint.get(key) for key in
                      ("provider_name", "tag", "pricing", "supported_parameters")}}))
        (target / "endpoint-receipts.json").write_text(json.dumps(receipts, indent=2) + "\n", encoding="utf-8")
        return
    url = "https://openrouter.ai/api/v1/models"
    raw, catalog = fetch_metadata(url)
    rows = catalog["data"]
    (target / "models.json").write_bytes(raw)
    receipt = {
        "source": url,
        "retrieved_at": datetime.now(timezone.utc).isoformat(),
        "sha256": hashlib.sha256(raw).hexdigest(),
        "models": len(rows),
        "inference_requests": 0,
    }
    (target / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    authors = {"openai", "anthropic", "google", "deepseek", "qwen", "moonshotai", "z-ai"}
    for author in sorted(authors):
        recent = sorted((row for row in rows if row["id"].split("/")[0] == author),
                        key=lambda row: row.get("created", 0), reverse=True)[:9]
        for row in recent:
            print(json.dumps({key: row.get(key) for key in
                              ("id", "canonical_slug", "pricing", "context_length", "reasoning")}, ensure_ascii=True))
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
