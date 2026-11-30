"""FDA Dossier Bench: synthetic dossier corpus, scorer, collector and reports.

Public package root. Import the module you need directly:
  fda_bench.synthetic_mvp   corpus renderer, public projection and mechanical scorer
  fda_bench.mvp_runner      collector: frozen requests, budget ledger, transport
  fda_bench.budget          durable spending ledger
  fda_bench.live_policy     token-cap and key-budget policy
  fda_bench.live_analysis   observed-results analysis and report
  fda_bench.mvp_report      the case explorer

The working package re-exported an earlier design's modules here; those modules are not
part of this release, so nothing is re-exported. No clinical validation is implied.
"""
