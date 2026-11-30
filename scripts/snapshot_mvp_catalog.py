"""Freeze public endpoint quotes for the synthetic development run, without a key.

The earlier catalog belongs to the archived design's cost evidence. Keep this
snapshot separate so a price refresh cannot silently rewrite that evidence.
"""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from snapshot_catalog import fetch_metadata

ROOT = Path(__file__).resolve().parents[1]


def main():
    target = ROOT / "mvp/catalog"
    target.mkdir(parents=True, exist_ok=True)
    roster = json.loads((ROOT / "design/pilot-v0.2.json").read_text(encoding="utf-8"))["models"]
    paths = [("models.json", "https://openrouter.ai/api/v1/models")]
    paths.extend((row["id"].replace("/", "--") + ".json",
                  "https://openrouter.ai/api/v1/models/" + row["id"] + "/endpoints") for row in roster)
    receipts = []
    for filename, url in paths:
        raw, value = fetch_metadata(url)
        (target / filename).write_bytes(raw)
        receipts.append({"file": filename, "url": url,
                         "retrieved_at": datetime.now(timezone.utc).isoformat(),
                         "sha256": hashlib.sha256(raw).hexdigest()})
        print(json.dumps({"saved": filename, "bytes": len(raw)}), flush=True)
    (target / "receipt.json").write_text(json.dumps({"inference_requests": 0,
        "receipts": receipts}, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
