# Redactions

One value is redacted from this record, and only one.

**What.** OpenRouter's billing receipts carry a `workspace_id`, a UUID that identifies the account
that paid. It is not a credential, but it is account metadata that a public record does not need.
Every occurrence is replaced with `"[redacted]"`. That covers the `*.billing.json` receipts and
the `billing` field of each scored result under `runs/`, plus the same field in
`mvp/observations-detail.json`.

**What that changes.** Those files differ from the bytes the collector wrote only in that one
value. Two hashes therefore refer to the unredacted originals:

- the `detail_sha256` recorded in `mvp/live-analysis.json`;
- the `result_sha256` receipts held in each run's local ledger, which are not published.

Every other file, including the corpus, the answer key, the run plans and the model-facing
request bodies, is byte-identical to the working record. The run plan's hash bindings and the
build checks in the README run on unredacted files.

**What is not here at all.** Primary-source texts (some are not US-government works) are
re-fetched by `quality/fetch_sources.py --verify` and checked against `quality/sources/receipts.json`.
Credentials, credential fingerprints, key-budget receipts and the SQLite ledgers also stay local.
The panel ledger is published as `quality/results/panel-ledger.json`. Each run's ledger is
represented by its snapshot in `runs/*/ledger-snapshot.json`.
