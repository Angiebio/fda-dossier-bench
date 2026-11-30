"""Offline reservation/accounting kernel; no HTTP, credentials, or billing oracle.

Purpose: prevent cooperating collectors from allocating the same remaining USD
twice, including asynchronous jobs whose costs are not yet known.
Contract: trusted, frozen request/price manifests enter a local SQLite database;
an API adapter must separately verify quotes, token semantics and billing receipts.
Invariant: BEGIN IMMEDIATE serializes allocation; uncertain submissions retain
their full reservation across restart; no method retries a POST or infers a refund.
Rationale: a crash between a remote POST and its acknowledgement cannot be made
exactly-once by a local database. Burn the submission transition before that POST.
Failure: reject malformed/changed identities and receipts. Unexpected charges are
recorded and durably halt new reservations, rather than being hidden by rollback.
Evidence: BudgetTests covers competing processes, crash/reopen, stale manifests,
unknown/duplicate IDs, partial results, cancellation, and over-reservation bills.

This is not a production collector, provider attestation, or protection against a
malicious process editing the database. Use a local disk, not a cloud-sync folder.
"""

from __future__ import annotations

from contextlib import contextmanager
from decimal import Decimal, InvalidOperation, ROUND_CEILING, localcontext
import hashlib
import json
from pathlib import Path
import re
import sqlite3


NANODOLLARS = 1_000_000_000
MAX_OPERATIONAL_USD = Decimal("45")
EXCLUSIVE_USER_USD = Decimal("50")
SCHEMA = "tv4-budget-1"
TERMINAL = frozenset({"completed", "failed", "expired", "cancelled"})


class BudgetError(ValueError):
    """Invalid accounting operation; a new submission must not proceed."""


class BudgetOverrun(BudgetError):
    """Observed charge exceeded its reservation; halt is persisted before raising."""


def decimal_amount(value) -> Decimal:
    """Finite nonnegative exact values only; never import binary float money."""
    if type(value) not in (str, int, Decimal) or isinstance(value, bool):
        raise BudgetError("Money requires decimal text, Decimal, or an integer")
    if len(str(value)) > 128:
        raise BudgetError("Amount representation is too long")
    try:
        result = Decimal(value)
    except InvalidOperation as error:
        raise BudgetError("Invalid decimal amount") from error
    if not result.is_finite() or result < 0 or result > 1_000_000:
        raise BudgetError("Amount must be finite and in [0, 1000000]")
    if len(result.as_tuple().digits) > 30 or abs(result.as_tuple().exponent) > 18:
        raise BudgetError("Amount precision outside the supported exact domain")
    return result


def money_units(value) -> int:
    """Round both reservations AND charged amounts upward to integer nanodollars.

    Never floor a bill: that understates exposure. Exact decimal receipts remain
    recorded separately. Evidence: BudgetTests.test_money_and_rounding.
    """
    with localcontext() as context:
        context.prec = 80
        return int((decimal_amount(value) * NANODOLLARS).to_integral_value(rounding=ROUND_CEILING))


def usd(units: int) -> str:
    if type(units) is not int or units < 0:
        raise BudgetError("Units must be a nonnegative integer")
    return f"{units // NANODOLLARS}.{units % NANODOLLARS:09d}"


def _count(value, *, positive=False):
    if type(value) is not int or not (int(positive) <= value <= 10_000_000):
        raise BudgetError("Token counts must be bounded integers")
    return value


def _text(value):
    if type(value) is not str or not value.strip() or len(value) > 512:
        raise BudgetError("Expected a nonempty bounded identifier")
    return value


def _hash(value):
    if type(value) is not str or re.fullmatch(r"[0-9a-f]{64}", value) is None:
        raise BudgetError("Expected a lowercase SHA-256 digest")
    return value


def canonical(value) -> str:
    """Stable JSON for identities; float/NaN and non-JSON objects are rejected."""
    def check(item):
        if type(item) is dict:
            if any(type(k) is not str for k in item):
                raise BudgetError("Manifest keys must be strings")
            for child in item.values():
                check(child)
        elif type(item) is list:
            for child in item:
                check(child)
        elif type(item) not in (str, int, bool, type(None)):
            raise BudgetError("Manifest must use JSON values and decimal strings, not floats")
    check(value)
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def digest(value) -> str:
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def cost_bound(quote: dict, input_tokens: int, generated_tokens: int) -> Decimal:
    """Price total generated tokens INCLUDING reasoning, plus the flat request fee.

    This compact normalized quote supports uncached text only. Extra billing
    fields are rejected: an adapter must resolve tiers, cache writes and tool fees
    before issuing it. A quote hash is consistency evidence, not live provenance.
    Evidence: BudgetTests.test_fee_reasoning_and_quote_contract.
    """
    if type(quote) is not dict or set(quote) != {
        "input_per_token", "output_per_token", "request_fee", "source_sha256"
    }:
        raise BudgetError("Unsupported or missing quote fields")
    _hash(quote["source_sha256"])
    values = [decimal_amount(quote[k]) for k in ("input_per_token", "output_per_token", "request_fee")]
    with localcontext() as context:
        context.prec = 80
        result = _count(input_tokens) * values[0] + _count(generated_tokens) * values[1] + values[2]
    decimal_amount(result)
    return result


def _request(spec: dict) -> tuple[dict, int]:
    required = {"request_id", "model", "provider", "mode", "endpoint", "body_sha256",
                "quote", "input_token_cap", "generated_token_cap", "reasoning_in_output"}
    if type(spec) is not dict or set(spec) != required:
        raise BudgetError("Request manifest fields differ from the accounting contract")
    for field in ("request_id", "model", "provider"):
        _text(spec[field])
    if spec["mode"] not in ("sync", "batch") or spec["endpoint"] not in (
        "/v1/chat/completions", "/v1/responses", "/v1/messages"
    ):
        raise BudgetError("Unsupported mode or endpoint")
    if spec["model"].endswith(":batch"):
        raise BudgetError("Request model uses its normal slug; :batch is catalog metadata")
    if spec["reasoning_in_output"] is not True:
        raise BudgetError("Total generated cap must include billed reasoning")
    _hash(spec["body_sha256"])
    _count(spec["input_token_cap"], positive=True)
    _count(spec["generated_token_cap"], positive=True)
    amount = cost_bound(spec["quote"], spec["input_token_cap"], spec["generated_token_cap"])
    normalized = json.loads(canonical(spec))
    for field in ("input_per_token", "output_per_token", "request_fee"):
        normalized["quote"][field] = format(decimal_amount(spec["quote"][field]), "f")
    return normalized, money_units(amount)


class Ledger:
    """One immutable study manifest and cap per persistent project ledger.

    All paid operations must use this same database. A newly created database
    cannot know charges made elsewhere. Shared account budgets are not modified.
    SQL durability assumes a working local filesystem and SQLite locking.
    """

    def __init__(self, path, manifest: dict, *, cap_usd="45", holdback_usd="6"):
        cap, holdback = decimal_amount(cap_usd), decimal_amount(holdback_usd)
        if not 0 < cap <= MAX_OPERATIONAL_USD < EXCLUSIVE_USER_USD or holdback > cap:
            raise BudgetError("Cap must be <=45 and holdback must fit the cap")
        if money_units(cap) != cap * NANODOLLARS:
            raise BudgetError("Cap must be representable in integer nanodollars")
        if str(path) == ":memory:":
            raise BudgetError("Use a persistent local ledger path")
        self.path = Path(path)
        self.connection = sqlite3.connect(str(self.path), timeout=20, isolation_level=None)
        self.connection.row_factory = sqlite3.Row
        try:
            self.connection.execute("PRAGMA busy_timeout=20000")
            self.connection.execute("PRAGMA journal_mode=WAL")
            self.connection.execute("PRAGMA synchronous=FULL")
            self.connection.execute("PRAGMA foreign_keys=ON")
            self.connection.executescript("""
                CREATE TABLE IF NOT EXISTS metadata (
                    singleton INTEGER PRIMARY KEY CHECK(singleton=1),
                    schema_id TEXT NOT NULL, manifest_hash TEXT NOT NULL,
                    cap_units INTEGER NOT NULL, holdback_units INTEGER NOT NULL,
                    halted INTEGER NOT NULL DEFAULT 0);
                CREATE TABLE IF NOT EXISTS batches (
                    batch_id TEXT PRIMARY KEY, manifest_hash TEXT NOT NULL,
                    state TEXT NOT NULL, remote_id TEXT UNIQUE,
                    terminal TEXT, reserved_units INTEGER NOT NULL,
                    settled_units INTEGER, billed_decimal TEXT,
                    from_holdback INTEGER NOT NULL DEFAULT 0);
                CREATE TABLE IF NOT EXISTS requests (
                    request_id TEXT PRIMARY KEY,
                    batch_id TEXT NOT NULL REFERENCES batches(batch_id),
                    spec_json TEXT NOT NULL, request_hash TEXT NOT NULL,
                    quote_hash TEXT NOT NULL, reserved_units INTEGER NOT NULL,
                    receipt_json TEXT, charged_units INTEGER);
                CREATE TABLE IF NOT EXISTS observed_bills (
                    observation_id INTEGER PRIMARY KEY,
                    batch_id TEXT NOT NULL REFERENCES batches(batch_id),
                    charged_units INTEGER NOT NULL, billed_decimal TEXT NOT NULL);
            """)
            config = (SCHEMA, digest(manifest), money_units(cap), money_units(holdback))
            with self._transaction():
                found = self.connection.execute("SELECT * FROM metadata WHERE singleton=1").fetchone()
                if found is None:
                    self.connection.execute("INSERT INTO metadata VALUES (1,?,?,?,?,0)", config)
                elif tuple(found[key] for key in ("schema_id", "manifest_hash", "cap_units", "holdback_units")) != config:
                    raise BudgetError("Existing ledger manifest/cap/holdback changed; no reset allowed")
        except BaseException:
            self.connection.close()
            raise

    def close(self):
        self.connection.close()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    @contextmanager
    def _transaction(self):
        self.connection.execute("BEGIN IMMEDIATE")
        try:
            yield
            self.connection.commit()
        except BaseException:
            self.connection.rollback()
            raise

    def _batch(self, batch_id):
        row = self.connection.execute("SELECT * FROM batches WHERE batch_id=?", (_text(batch_id),)).fetchone()
        if row is None:
            raise BudgetError("Unknown batch ID")
        return row

    def _usage(self):
        meta = self.connection.execute("SELECT * FROM metadata WHERE singleton=1").fetchone()
        allocated = self.connection.execute(
            "SELECT COALESCE(SUM(reserved_units),0) FROM batches WHERE from_holdback=1 AND state!='void'"
        ).fetchone()[0]
        exposure = meta["holdback_units"] - allocated
        spent = known = 0
        for row in self.connection.execute("SELECT * FROM batches"):
            if row["state"] == "void":
                continue
            if row["settled_units"] is not None:
                spent += row["settled_units"]
                exposure += row["settled_units"]
            else:
                items = self.connection.execute(
                    "SELECT reserved_units,charged_units FROM requests WHERE batch_id=?", (row["batch_id"],)
                ).fetchall()
                known += sum(item["charged_units"] or 0 for item in items)
                observed = self.connection.execute(
                    "SELECT COALESCE(MAX(charged_units),0) FROM observed_bills WHERE batch_id=?",
                    (row["batch_id"],)).fetchone()[0]
                exposure += max(observed, sum(max(item["reserved_units"], item["charged_units"] or 0) for item in items))
        return meta, exposure, spent, known

    def snapshot(self):
        # A consistent reader snapshot is also useful while another process books.
        with self._transaction():
            meta, exposure, spent, known = self._usage()
            unresolved = [row[0] for row in self.connection.execute(
                "SELECT batch_id FROM batches WHERE state NOT IN ('settled','void') ORDER BY batch_id"
            )]
            allocated = self.connection.execute("SELECT COALESCE(SUM(reserved_units),0) FROM batches WHERE from_holdback=1 AND state!='void'").fetchone()[0]
            return {"cap_usd": usd(meta["cap_units"]), "holdback_usd": usd(meta["holdback_units"]),
                    "holdback_available_usd": usd(meta["holdback_units"] - allocated),
                    "exposure_usd": usd(exposure), "settled_usd": usd(spent),
                    "unsettled_known_charges_usd": usd(known), "halted": bool(meta["halted"]),
                    "unresolved_batches": unresolved}

    def reserve(self, batch_id: str, requests: list[dict], *, use_holdback=False):
        """Reserve all requests atomically before the caller may begin submission.

        Mutation: reading usage before BEGIN IMMEDIATE lets concurrent allocators
        both consume the same space. Evidence: BudgetTests.test_process_race.
        """
        _text(batch_id)
        if type(use_holdback) is not bool:
            raise BudgetError("Holdback allocation must be an explicit boolean")
        if type(requests) is not list or not requests:
            raise BudgetError("Reserve a nonempty list")
        parsed = [_request(item) for item in requests]
        ids = [item[0]["request_id"] for item in parsed]
        if len(ids) != len(set(ids)):
            raise BudgetError("Duplicate request IDs in manifest")
        configs = {(s["model"], s["provider"], s["mode"], s["endpoint"]) for s, _ in parsed}
        if len(configs) != 1 or (parsed[0][0]["mode"] == "sync" and len(parsed) != 1):
            raise BudgetError("A batch has one pinned configuration; sync jobs have one request")
        maximum = sum(units for _, units in parsed)
        with self._transaction():
            meta, exposure, _, _ = self._usage()
            if meta["halted"]:
                raise BudgetError("Ledger halted after an accounting overrun")
            if use_holdback:
                allocated = self.connection.execute("SELECT COALESCE(SUM(reserved_units),0) FROM batches WHERE from_holdback=1 AND state!='void'").fetchone()[0]
                if maximum > meta["holdback_units"] - allocated:
                    raise BudgetError("Named allowance reservation exceeds remaining holdback")
            if exposure + (0 if use_holdback else maximum) > meta["cap_units"]:
                raise BudgetError("Reservation exceeds operational cap")
            if self.connection.execute("SELECT 1 FROM batches WHERE batch_id=?", (batch_id,)).fetchone():
                raise BudgetError("Batch ID already reserved; no automatic resubmission")
            for request_id in ids:
                if self.connection.execute("SELECT 1 FROM requests WHERE request_id=?", (request_id,)).fetchone():
                    raise BudgetError("Request identity already exists; retries require a new reviewed plan")
            self.connection.execute("INSERT INTO batches (batch_id,manifest_hash,state,reserved_units,from_holdback) VALUES (?,?,?,?,?)",
                                    (batch_id, digest([s for s, _ in parsed]), "reserved", maximum, int(use_holdback)))
            for spec, units in parsed:
                self.connection.execute("INSERT INTO requests VALUES (?,?,?,?,?,?,NULL,NULL)",
                                        (spec["request_id"], batch_id, canonical(spec), digest(spec),
                                         digest(spec["quote"]), units))
        return {"batch_id": batch_id, "reserved_usd": usd(maximum),
                "requests": [{"request_id": s["request_id"], "request_sha256": digest(s),
                              "quote_sha256": digest(s["quote"])} for s, _ in parsed]}

    def begin_submission(self, batch_id: str, requests: list[dict]):
        """One-use dispatch transition, committed BEFORE any future network POST.

        A crash after this return is ambiguous. Reopening cannot produce another
        dispatch permission. Evidence: BudgetTests.test_restart_and_no_post_retry.
        """
        specs = [_request(item)[0] for item in requests]
        with self._transaction():
            row = self._batch(batch_id)
            meta, _, _, _ = self._usage()
            if meta["halted"] or row["state"] != "reserved" or row["manifest_hash"] != digest(specs):
                raise BudgetError("Submission already consumed, halted, or request manifest changed")
            self.connection.execute("UPDATE batches SET state='submission_started' WHERE batch_id=?", (batch_id,))
        return {"batch_id": batch_id, "manifest_sha256": digest(specs), "dispatch_permitted_once": True}

    def acknowledge(self, batch_id, remote_id, *, model, provider):
        """Bind recovered/returned provider job identity; no fallback is inferred."""
        _text(remote_id)
        with self._transaction():
            row = self._batch(batch_id)
            spec = json.loads(self.connection.execute("SELECT spec_json FROM requests WHERE batch_id=? LIMIT 1", (batch_id,)).fetchone()[0])
            if row["state"] not in ("submission_started", "uncertain") or row["remote_id"] is not None:
                raise BudgetError("Remote identity already bound or submission not begun")
            if (model, provider) != (spec["model"], spec["provider"]):
                raise BudgetError("Returned model/provider differs from pin")
            if self.connection.execute("SELECT 1 FROM batches WHERE remote_id=?", (remote_id,)).fetchone():
                raise BudgetError("Remote ID already belongs to another submission")
            self.connection.execute("UPDATE batches SET state='submitted',remote_id=? WHERE batch_id=?", (remote_id, batch_id))

    def mark_uncertain(self, batch_id):
        """Timeout, lost response, cancellation request or unknown billing: retain."""
        with self._transaction():
            row = self._batch(batch_id)
            if row["state"] not in ("submission_started", "submitted", "uncertain"):
                raise BudgetError("No unresolved submission to mark uncertain")
            self.connection.execute("UPDATE batches SET state='uncertain' WHERE batch_id=?", (batch_id,))

    def void_unsubmitted(self, batch_id):
        """Release only a reservation whose dispatch transition never happened."""
        with self._transaction():
            if self._batch(batch_id)["state"] != "reserved":
                raise BudgetError("Cannot void a possible provider charge")
            self.connection.execute("UPDATE batches SET state='void' WHERE batch_id=?", (batch_id,))

    def observe_terminal(self, batch_id, status):
        """A remote terminal label alone does not settle or release any dollars."""
        if status not in TERMINAL:
            raise BudgetError("Unknown terminal status")
        with self._transaction():
            row = self._batch(batch_id)
            if row["state"] not in ("submitted", "uncertain") or row["remote_id"] is None:
                raise BudgetError("Terminal event requires a bound unresolved submission")
            if row["terminal"] not in (None, status):
                raise BudgetError("Conflicting terminal status")
            self.connection.execute("UPDATE batches SET terminal=? WHERE batch_id=?", (status, batch_id))

    def record_results(self, batch_id, receipts: list[dict]):
        """Atomic new-ID accounting; ordering is irrelevant, duplicates are errors.

        Partial results and known charges are stored, but the complete batch hold
        stays until settle verifies all IDs and the authoritative aggregate bill.
        A trusted API adapter supplies these normalized receipts; raw model text
        must never control their billing/model/provider fields.
        Evidence: BudgetTests.test_partial_out_of_order_and_cancel and
        test_duplicate_unknown_and_wrong_identity_are_atomic.
        """
        if type(receipts) is not list or not receipts:
            raise BudgetError("Expected nonempty normalized receipts")
        prepared = []
        seen = set()
        for receipt in receipts:
            if type(receipt) is not dict or set(receipt) != {
                "request_id", "request_sha256", "quote_sha256", "model", "provider",
                "result_sha256", "charged_usd"
            }:
                raise BudgetError("Receipt fields differ from the accounting contract")
            request_id = _text(receipt["request_id"])
            if request_id in seen:
                raise BudgetError("Duplicate result ID in payload")
            seen.add(request_id)
            for field in ("request_sha256", "quote_sha256", "result_sha256"):
                _hash(receipt[field])
            for field in ("model", "provider"):
                _text(receipt[field])
            charge = None if receipt["charged_usd"] is None else money_units(receipt["charged_usd"])
            normalized = dict(receipt)
            if charge is not None:
                normalized["charged_usd"] = format(decimal_amount(receipt["charged_usd"]), "f")
            prepared.append((normalized, charge))
        overrun = False
        with self._transaction():
            row = self._batch(batch_id)
            if row["state"] not in ("submitted", "uncertain") or row["remote_id"] is None:
                raise BudgetError("Results require a bound unresolved submission")
            for receipt, charge in prepared:
                item = self.connection.execute("SELECT * FROM requests WHERE request_id=? AND batch_id=?",
                                               (receipt["request_id"], batch_id)).fetchone()
                if item is None or item["receipt_json"] is not None:
                    raise BudgetError("Unknown or already recorded result ID")
                spec = json.loads(item["spec_json"])
                if (receipt["request_sha256"], receipt["quote_sha256"], receipt["model"], receipt["provider"]) != (
                    item["request_hash"], item["quote_hash"], spec["model"], spec["provider"]
                ):
                    raise BudgetError("Receipt request/provider/price identity mismatch")
                self.connection.execute("UPDATE requests SET receipt_json=?,charged_units=? WHERE request_id=?",
                                        (canonical(receipt), charge, receipt["request_id"]))
                overrun |= charge is not None and charge > item["reserved_units"]
            if overrun:
                self.connection.execute("UPDATE metadata SET halted=1 WHERE singleton=1")
        if overrun:
            raise BudgetOverrun("Recorded charge exceeds request reservation; ledger durably halted")

    def settle(self, batch_id, *, remote_id, total_cost_usd, billing_receipt_sha256):
        """Release excess only after complete result identities and a final bill.

        Terminal failure/cancellation does not imply zero cost. Unknown costs and
        missing IDs cannot call this successfully. A zero bill requires an explicit
        authoritative receipt. Evidence: BudgetTests.test_missing_ids_and_bill,
        test_overrun_is_recorded_and_halts and test_partial_out_of_order_and_cancel.
        """
        _hash(billing_receipt_sha256)
        exact = decimal_amount(total_cost_usd)
        actual = money_units(exact)
        overrun = False
        conflict = None
        with self._transaction():
            row = self._batch(batch_id)
            if row["state"] not in ("submitted", "uncertain") or row["terminal"] not in TERMINAL:
                raise BudgetError("No unsettled terminal submission")
            if row["remote_id"] != remote_id:
                raise BudgetError("Billing receipt remote ID mismatch")
            # An identified bill is evidence even if reconciliation subsequently
            # fails. Preserve it before returning an error, without calling it
            # settled. Otherwise a larger conflicting bill disappears on rollback.
            observed_bill = canonical({"usd": format(exact, "f"), "receipt_sha256": billing_receipt_sha256})
            self.connection.execute("INSERT INTO observed_bills (batch_id,charged_units,billed_decimal) VALUES (?,?,?)",
                                    (batch_id, actual, observed_bill))
            items = self.connection.execute("SELECT * FROM requests WHERE batch_id=?", (batch_id,)).fetchall()
            if any(item["receipt_json"] is None for item in items):
                conflict = "Missing request result IDs; observed bill and reservation retained"
            known_exact = [decimal_amount(json.loads(item["receipt_json"])["charged_usd"])
                           for item in items if item["charged_units"] is not None]
            with localcontext() as context:
                context.prec = 80
                known_sum = sum(known_exact, Decimal(0))
            if known_sum > exact or (len(known_exact) == len(items) and known_sum != exact):
                conflict = "Aggregate bill conflicts with per-request charges; observed bill retained"
            observed_max = self.connection.execute(
                "SELECT MAX(charged_units) FROM observed_bills WHERE batch_id=?", (batch_id,)).fetchone()[0]
            if actual < observed_max:
                conflict = "Lower bill cannot erase prior observed charge; reconciliation required"
            # Do not rollback an inconvenient bill. Halt survives reopen and the
            # actual spend remains visible, even if an upstream bound was false.
            overrun = actual > row["reserved_units"]
            if conflict is None:
                self.connection.execute("UPDATE batches SET state='settled',settled_units=?,billed_decimal=? WHERE batch_id=?",
                                        (actual, observed_bill, batch_id))
            if overrun or conflict is not None:
                self.connection.execute("UPDATE metadata SET halted=1 WHERE singleton=1")
        if overrun:
            raise BudgetOverrun("Recorded aggregate charge exceeds reservation; ledger durably halted")
        if conflict is not None:
            raise BudgetError(conflict)
