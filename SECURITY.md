# Security

## What this repository contains

A synthetic regulatory-review benchmark in standard-library Python: thirty synthetic FDA
dossiers, an answer key, a collector that sent the run's requests to OpenRouter, and the
saved responses. Every product, patient and number in the dossiers is synthetic. There are no
credentials, tokens, personal data or patient data here. The collector reads a key only from
a local environment file or process variable that you supply, and never writes it anywhere.

The tests and the case explorer make no network requests. `scripts/run_synthetic_mvp.py
collect` and `quality/panel.py` do, and they spend money on the key you give them; both
refuse a key without a provider-side spending limit.

## Reporting a problem

If you find something here that should not be (a secret, a personal detail, a path to a
private machine), please report it privately through the "Report a vulnerability" button
on the repository's Security tab. If that button is not there, open an issue that says only
that you have a security report, and a private channel will be arranged.

For anything else, including a wrong regulatory citation, a case you think is keyed wrongly
or a test that should have failed, please open a public issue.
