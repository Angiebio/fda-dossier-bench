# Spend

Every dollar this study spent, where the record of it is, and how the completed run's total was
checked against the provider's own counter. All figures are US dollars from OpenRouter, and every
call used one capped key that was used for nothing else in these windows.

| Component | Amount | Record |
|---|---:|---|
| Answer-key panel, billed | 18.671827850 | `quality/results/panel-ledger.json`, 795 settled entries |
| Answer-key panel, unconfirmed | 0.160281000 | The same ledger, 1 entry: a response with no `choices` field. Its cost was never confirmed, so its full reservation stays counted |
| Run 1 | 0.000324 | `runs/run-1/results/`, the echo smoke's own `usage.cost`. That run's ledger halted before reconciling it |
| Run 2 | 0.000324 | `runs/run-2/`, settled by GET-only reconciliation |
| Run 3 | 0.419397778 | `runs/run-3/`: 0.412493778 settled, plus 0.006904 for the call whose billing record arrived late (its own `usage.cost`; the record later appeared at the same figure) |
| Run 4, the completed run | 4.361563735 | `runs/run-4/ledger-snapshot.json`, 192 settled requests, none from the inline fallback |
| Diagnostics, 26 Nov | 0.001044 | Four 16-token requests to diagnose incident 1, outside every ledger. Recorded in `mvp/RUN-INCIDENT-01-26NOV2026.md` |
| **Total committed** | **23.614762363** | 23.453437363 in published receipts and ledgers, 0.001044 in operator-recorded diagnostics with no receipt, and 0.160281 in the one unconfirmed reservation |

## The completed run against the provider's counter

The key's remaining limit (`GET /api/v1/key`) was read by the collector's budget preflight
before run 4's first request, and by the operator after its last:

| Reading | Remaining limit |
|---|---:|
| Before run 4 | 100.913986372 |
| After run 4 | 96.545518637 |
| **Drop** | **4.368467735** |

Run 4's ledger settled 4.361563735. The difference, 0.006904, is exactly the run-3 charge above,
which posted to the key during run 4's window. Run 4's books therefore match the provider's to
the cent.

The authorization for all of this was strictly below USD 90 (`quality/AUTHORIZATION.json`). The
completed run's own stop was USD 45, and the panel's USD 40.
