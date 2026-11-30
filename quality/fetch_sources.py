"""Fetch the primary sources the answer key leans on, and pin their exact bytes.

Version 0.1 · 25NOV2026 · Flame Johnson (The Real Cat Labs)

Practical: every authority paraphrase in the thirty packets cites a CFR section or
an FDA/IMDRF document. This script retrieves each one, extracts plain text, and
writes a receipt with URL, retrieval time, HTTP status, raw-byte SHA-256 and
text SHA-256. eCFR sections come from the official versioner API at a pinned
date, so the receipt names the exact dated version of the regulation.

Philosophical: a paraphrase is a promise about someone else's words. The answer
key was drafted by one model and rendered by another; before a third family of
models is asked to judge whether those promises were kept, the words themselves
have to be on the table, fixed and hashed, so the judging is about the text and
not about anyone's memory of it. Bytes first, opinions second.

Fail loud: any non-200 response, empty extraction or unknown content type stops
the run. A source we could not read is not a source we can cite.
"""

from __future__ import annotations

import hashlib
import html
import io
import json
import re
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / "sources" / "raw"
TEXT = HERE / "sources" / "text"
RECEIPTS = HERE / "sources" / "receipts.json"
UA = "fda-dossier-bench-source-check/0.1 (research; contact via repository)"

# Every source cited by a packet's authority paragraph (packet text, verbatim
# URLs) plus the research-record sources those paragraphs rest on (SMxx ids in
# research/synthetic-mvp-sources.json). Keys are stable graph node ids.
ECFR = {
    "CFR-21-312.23": ("312", "312.23"),
    "CFR-21-312.42": ("312", "312.42"),
    "CFR-21-601.2": ("601", "601.2"),
    "CFR-21-807.100": ("807", "807.100"),
    "CFR-21-812.25": ("812", "812.25"),
    "CFR-21-812.27": ("812", "812.27"),
    "CFR-21-812.30": ("812", "812.30"),
    "CFR-21-860.7": ("860", "860.7"),
}
DOCS = {
    "FDA-87247-salt-naming": "https://www.fda.gov/media/87247/download",
    "FDA-71542-ICH-M3R2": "https://www.fda.gov/media/71542/download",
    "FDA-71735-deficiency-letters-2022": "https://www.fda.gov/media/71735/download",
    "FDA-162416-multiple-endpoints-2022": "https://www.fda.gov/media/162416/download",
    "FDA-71203-phase1-IND-content": "https://www.fda.gov/media/71203/download",
    "FDA-71489-ICH-Q5E": "https://www.fda.gov/media/71489/download",
    "FDA-72309-MRSD": "https://www.fda.gov/media/72309/download",
    "FDA-184856-AI-device-lifecycle-draft": "https://www.fda.gov/media/184856/download",
    "FDA-GMLP-guiding-principles": "https://www.fda.gov/medical-devices/artificial-intelligence-enabled-medical-devices/good-machine-learning-practice-medical-device-development-guiding-principles",
    "IMDRF-N88-GMLP-2025": "https://www.imdrf.org/sites/default/files/2025-02/IMDRF_AIML%20WG_GMLP_N88%20Final.pdf",
    # GPO govinfo is the official edition; 2023 is the latest main edition there.
    "USC-21-360j": "https://www.govinfo.gov/content/pkg/USCODE-2023-title21/html/USCODE-2023-title21-chap9-subchapV-partA-sec360j.htm",
}


def get(url: str) -> tuple[int, str, bytes]:
    # eCFR's full-text endpoint refuses uncompressed responses (HTTP 406,
    # supportCode 11), so ask for gzip everywhere and undo it here. The hashed
    # "raw" bytes are always the decompressed payload, never transport encoding.
    import gzip
    request = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*", "Accept-Encoding": "gzip"})
    with urllib.request.urlopen(request, timeout=60) as response:
        body = response.read()
        if response.headers.get("Content-Encoding", "").lower() == "gzip":
            body = gzip.decompress(body)
        return response.status, response.headers.get("Content-Type", ""), body


def html_to_text(raw: bytes) -> str:
    # govinfo serves its US Code pages with no declared charset in Windows-1252;
    # strict UTF-8 first, so genuine UTF-8 pages are never double-decoded.
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        text = raw.decode("cp1252", errors="replace")
    text = re.sub(r"(?is)<(script|style|noscript)[^>]*>.*?</\1>", " ", text)
    text = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</li>|</h\d>|</tr>", "\n", text)
    text = re.sub(r"(?s)<[^>]+>", " ", text)
    text = html.unescape(text)
    text = re.sub(r"[ \t\r\f\v]+", " ", text)
    return re.sub(r"\n\s*\n+", "\n\n", text).strip()


def pdf_to_text(raw: bytes) -> tuple[str, int]:
    from pypdf import PdfReader
    reader = PdfReader(io.BytesIO(raw))
    pages = [f"[[page {i}]]\n" + (page.extract_text() or "") for i, page in enumerate(reader.pages, 1)]
    return "\n".join(pages), len(reader.pages)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    TEXT.mkdir(parents=True, exist_ok=True)
    # Pin the eCFR date to the title's own "up to date as of" so the receipt
    # names a real published version, not "current" (which moves).
    _, _, titles = get("https://www.ecfr.gov/api/versioner/v1/titles.json")
    t21 = next(t for t in json.loads(titles)["titles"] if t["number"] == 21)
    pin = t21["up_to_date_as_of"]
    receipts = {"schema": "fda-bench-source-receipts-0.1", "ecfr_title21_pinned_date": pin,
                "retrieved_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "sources": []}
    for node, (part, section) in ECFR.items():
        url = f"https://www.ecfr.gov/api/versioner/v1/full/{pin}/title-21.xml?part={part}&section={section}"
        status, ctype, raw = get(url)
        if status != 200 or not raw:
            raise RuntimeError(f"SOURCE FETCH FAILED: {node} HTTP {status}")
        text = html_to_text(raw)
        if len(text) < 200:
            raise RuntimeError(f"SOURCE EXTRACTION EMPTY: {node}")
        (RAW / f"{node}.xml").write_bytes(raw)
        (TEXT / f"{node}.txt").write_text(text, encoding="utf-8", newline="\n")
        receipts["sources"].append({"node": node, "kind": "regulation", "url": url,
            "human_url": f"https://www.ecfr.gov/on/{pin}/title-21/section-{section}",
            "http_status": status, "content_type": ctype, "raw_sha256": sha(raw), "raw_bytes": len(raw),
            "text_sha256": sha(text.encode()), "text_chars": len(text)})
        print("ok", node, len(text))
        time.sleep(0.5)
    for node, url in DOCS.items():
        status, ctype, raw = get(url)
        if status != 200 or not raw:
            raise RuntimeError(f"SOURCE FETCH FAILED: {node} HTTP {status}")
        pages = None
        if raw[:5] == b"%PDF-":
            text, pages = pdf_to_text(raw)
            ext = "pdf"
        elif "html" in ctype or raw.lstrip()[:1] == b"<":
            text, ext = html_to_text(raw), "html"
        else:
            raise RuntimeError(f"UNKNOWN CONTENT TYPE: {node} {ctype}")
        if len(text) < 500:
            raise RuntimeError(f"SOURCE EXTRACTION EMPTY: {node} ({len(text)} chars)")
        (RAW / f"{node}.{ext}").write_bytes(raw)
        (TEXT / f"{node}.txt").write_text(text, encoding="utf-8", newline="\n")
        receipts["sources"].append({"node": node, "kind": "pdf" if ext == "pdf" else "web page", "url": url,
            "http_status": status, "content_type": ctype, "raw_sha256": sha(raw), "raw_bytes": len(raw),
            "pages": pages, "text_sha256": sha(text.encode()), "text_chars": len(text)})
        print("ok", node, len(text), f"{pages} pages" if pages else "")
        time.sleep(0.5)
    RECEIPTS.write_text(json.dumps(receipts, indent=2) + "\n", encoding="utf-8", newline="\n")
    print("receipts:", len(receipts["sources"]), "sources, eCFR pinned", pin)


def verify() -> int:
    """Re-fetch every source from its RECORDED url (eCFR urls carry the pinned edition
    date) and compare bytes with receipts.json. Writes the extracted text the panel
    reads; never rewrites the receipts. Added after Astra's README read (30 Nov 2026):
    the original main() fetches the latest eCFR edition and overwrites the receipts,
    which re-records sources rather than checking them.

    Raw-byte agreement is the check. Extracted text can differ under another pypdf
    version even when the bytes match, so a text difference is reported, not fatal.
    Web pages (not PDFs or pinned regulations) can change without notice; a mismatch
    there is reported for what it is."""
    receipts = json.loads(RECEIPTS.read_text(encoding="utf-8"))
    TEXT.mkdir(parents=True, exist_ok=True)
    raw_mismatch = 0
    for row in receipts["sources"]:
        status, ctype, raw = get(row["url"])
        text = pdf_to_text(raw)[0] if raw[:5] == b"%PDF-" else html_to_text(raw)
        (TEXT / f"{row['node']}.txt").write_text(text, encoding="utf-8", newline="\n")
        same_raw = status == 200 and sha(raw) == row["raw_sha256"]
        same_text = sha(text.encode()) == row["text_sha256"]
        raw_mismatch += not same_raw
        print(f"{'ok  ' if same_raw else 'DIFF'} {row['node']:40} bytes {'match' if same_raw else 'differ'}"
              f"{'; extracted text identical' if (same_text and not same_raw) else ''}"
              f"{'' if same_text else '; extracted text differs (extractor version or changed source)'}")
        time.sleep(0.5)
    print(f"{len(receipts['sources']) - raw_mismatch} of {len(receipts['sources'])} sources byte-identical to the receipts "
          f"(eCFR edition {receipts['ecfr_title21_pinned_date']})")
    return 1 if raw_mismatch else 0


if __name__ == "__main__":
    if "--verify" in sys.argv:
        sys.exit(verify())
    sys.exit(main())
