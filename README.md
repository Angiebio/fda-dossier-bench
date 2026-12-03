# FDA Dossier Bench

Angela N. Johnson, PhD, RAC · study lead · The Real Cat Labs · November 2026 · MIT licence

AI is now part of how regulatory filings get written and reviewed. FDA has its own AI review
assistant, Elsa, and sponsors use frontier and custom models to draft and check their
submissions. There are benchmarks for AI that writes code, does legal work, even runs a vending
machine, and several for regulatory tasks ([what exists, and where this one differs](research/benchmark-landscape.md)).
I built this one to measure the judgment a regulatory review turns on.

It asks the question a reviewer at FDA and a regulatory lead at a sponsor both ask of a filing.
**Does the supplied evidence support the sponsor's conclusion?** Thirty synthetic dossiers put
that question across drugs, biologics and devices in six US routes. Their answer key was reviewed
and audited by models outside the evaluation before any system was scored against it. Six
frontier models ran under a preregistered plan, a seventh was added afterwards as a marked
addendum, and every request, response and bill is published.

Whoever relies on an AI first pass needs to know two things, whether it finds the real gap and
whether it raises alarms about sound work. Both errors are expensive in regulatory work, and a
false deficiency still costs time, money and rework to answer.

---

## What it asks

Each dossier is a small, complete packet: a regulatory context, the product and study facts, a
submitted record and the sponsor's own bounded conclusion. The system under review answers in a
fixed JSON format whether that conclusion is **supported**, **inadequate** (the evidence is there
and does not support it), **not evidenced** (the evidence it needs was not supplied) or **unable
to assess**. If there is a problem, it writes one finding in the four-part shape FDA's device
deficiency guidance recommends (what was submitted, the issue, the basis, the request), and cites
the paragraphs it relied on.

Ten scenario families cover six US routes: IDE, IND, 510(k), PMA, NDA and BLA. They include
configuration control in an implanted stimulator, a salt-to-base dose calculation, an infusion-bag
stability hold, Holm versus fixed-sequence multiplicity, analysis-population substitution in a
PMA, antibody comparability after a site transfer, nonclinical duration under ICH M3(R2), and
patient overlap in an AI device's test set. Every family comes in three variants: a **supported
near miss** that a careless reviewer would flag, a genuinely **inadequate** version, and a version
with the decisive evidence **missing**. All thirty are synthetic, grounded in the real FDA and ICH
requirements they cite, with no real products, sponsors or patients.

## Results

Six models, thirty cases each, one attempt per request, low reasoning effort, 4,096-token cap.
"Agreement" means the right disposition, the complete required citation set, and exactly one
finding when one is needed.

| System | Agreement | Route-weighted | Cost of 30 |
|---|---:|---:|---:|
| OpenAI GPT-6 Astra | 30 / 30 | 1.00 | $1.32 |
| Google Gemini 4 Carbon | 30 / 30 | 1.00 | $0.37 |
| Qwen4 Max | 28 / 30 | 0.93 | $0.23 |
| Moonshot Kimi K3.1 Pro | 27 / 30 | 0.90 | $0.26 |
| Anthropic Claude Fable 5.2 | 27 / 30 | 0.89 | $1.87 |
| DeepSeek V4 Pro | 18 / 30 | 0.58 | $0.16 |
| *Addendum:* Anthropic Claude Opus 5.5 | 30 / 30 | 1.00 | $0.93 |

**The addendum row.** Claude Opus 5.5 was added on 30 November, after the six results had been
seen, at the study lead's request (it is the Claude model she sees regulated teams using), and ran
on its own preregistered plan with the same dossiers, prompt, settings and scorer. The agent that
designed and ran the answer-key review, and drafted its repairs, runs on Claude Opus 5.5, so this
model overlaps the key's authorship more than any other and sits outside the preregistered
contrast ([addendum](mvp/ADDENDUM-01-OPUS-5.5-30NOV2026.md), [its results](demo/addendum-opus-5.5.html)).

### What stands out

**Three models matched the key on every case.** GPT-6 Astra and Gemini 4 Carbon agreed on all
thirty, and Claude Opus 5.5 did too in the addendum.

**No false alarms on sound filings.** Among the six preregistered models, 59 of the 60 responses
to supported near misses were valid, and none of those flagged a problem that was not there. The
sixtieth was cut off (below). None of Opus 5.5's ten answers to supported near misses flagged one
either.

**Eighteen of the twenty misses found the right gap.** They are disagreements over which label
fits, and in **every one of those 18 the model's own summary or finding names the same gap the
key names**:

- **Inadequate labeled not evidenced (9).** The evidence was supplied and did not support the
  claim; the model described exactly that gap and called it missing evidence.
- **Not evidenced labeled unable to assess (7).** The model named the missing evidence and then
  abstained instead of using the not-evidenced label.
- **Not evidenced labeled inadequate (2).** The model named the absent report and called the
  conclusion inadequate.
- **Two DeepSeek answers stopped at the 4,096-token cap** before their JSON closed. They count as
  misses.

That is the disagreement regulatory teams have over an FDA comment, whether it is a deficiency or
a request for more information. The four labels are this benchmark's conventions, not FDA
categories (FDA's device guidance, for one, treats a request for missing information as a
deficiency), and the prompt names them without defining them against each other. These misses
therefore say as much about where the instrument draws its lines as about the models, and the
mechanical score understates what the models found.

[Explore every case and its answer key](demo/mvp.html) · [Full results, per model and per case, with token and
cost accounting](demo/live-results.html) · [Corpus and scoring contract](mvp/CONTENT.md)

## What it means

This is my reading of the results, for teams deciding where AI fits in regulatory work.

The bench measures one way of working. The model gets a packet, answers once and is done. That
is a real and useful mode. In autonomous first-pass review, on well-trodden product types and in
audits of large volumes of records, a model that stays calibrated and raises no false alarms is
worth a great deal, and several of these models qualify.

The hardest regulatory calls work differently. On a first-in-class product, a 505(b)(2) with no
clean reference listed drug, or a 510(k) where every candidate predicate is a stretch, experts
reach better strategy by working with several models side by side, and a confident answer can
mislead someone with less experience. Skill is the human factor, and the context an organization
gives its models is the technology factor. How people work with a model matters as much as which
model they choose. No single-shot leaderboard measures that yet, this one included, and context
and multi-step work are what I plan to test next.

## Scope, limits and what comes next

This is a pilot, and the instrument is the contribution. Here is what it does not yet show.

- **Small, synthetic and near ceiling.** Thirty compact dossiers in ten families are ten
  dependent triplets, not thirty independent trials, and real submissions are larger, messier
  and more ambiguous. Five of the six preregistered models scored 27 or more of 30, and the
  addendum model scored 30. Harder, held-out dossiers come next.
- **Mechanical scoring.** A score means the right disposition and the right citation addresses,
  not that a model's reasoning is sound; semantic and expert correctness are not scored. Sharper
  label definitions are for the next version, not this preregistered run.
- **A model-reviewed key.** An agent drafted the answer key, models outside the evaluation
  reviewed it, and code checked selected computations (below). I read every case and its key as
  study lead before the run. No independent human expert has adjudicated it.
- **Author overlap.** The patterns were drafted with a Claude model and the dossiers rendered with
  an OpenAI model, so the preregistered contrast compares those two with the other four: 0.944
  against 0.852. Claude Fable 5.2 itself did not score perfectly and Gemini, outside the overlap
  group, did. The contrast cannot separate self-preference from capability, and it is reported as
  exploratory. The addendum's Opus 5.5 overlaps the key's authorship most of all (above).
- **Public cases.** They are not a sealed test set, so treat any score on them as a development
  diagnostic. This makes no claim about how FDA would decide any real submission.

## How the answer key was checked

An agent drafted the key. Before any system was scored against it, the key went through a quality
gate that did not depend on any one person's time ([protocol](quality/QUALITY-GATE-PROTOCOL-25NOV2026.md)):

1. **Sources.** The 19 primary sources the dossiers cite, including eight CFR sections at a pinned
   eCFR edition, FDA and ICH guidances, IMDRF N88 and 21 USC 360j, were fetched and hashed.
2. **Computations.** For ten cases in five families (dose, multiplicity, nonclinical duration,
   analysis population, stability), code recomputes the decisive arithmetic or rule straight from
   the dossier text and checks the key's disposition. Ten of ten agree, and break-it-on-purpose
   tests show each check fails when a number changes. The key's explanatory prose and the
   missing-evidence variants are outside what code can check.
3. **A blind panel outside the race.** Three reasoning models from families with no model under
   test (xAI Grok 4.7, Mistral Large 4, Z.ai GLM-5.3 Prime) decided every case without seeing the
   key.
4. **An audit with planted errors.** They then audited the key with ten realistic wrong entries
   hidden among the thirty real ones. A fourth family (MiniMax) ruled which plants were actually
   found, and a catch only counted when the panelist's own words named the defect.

The panel audited each entry's disposition, interpretation, finding, accepted remedies and
limits. The required citation-address sets, which also count toward the score, were not part of
its audit; they follow one published rule (`mvp/CONTENT.md`). Blind dissents, strongly argued
alternative answers, substantive packet defects, unfaithful paraphrases and blocking audit errors
each went to the other two panelists for a two-of-three ruling.

| | Result |
|---|---|
| Blind review | 29 of 30 cases unanimous with the key |
| Planted errors caught | 8 of 10 (bar: 8) |
| Panel votes disputing a code-verified answer | 0 of 30 |
| Cases that needed repair, then passed re-review | 20 |
| Cases that passed with every objection rejected | 10 |
| Dossiers whose text changed in the repairs | 22 of 30 (most through shared paraphrase rewrites) |

The panel found one blocking defect in the key. A line shared by all three variants of the
biologics case contradicted its "supported" answer. It also found a minor one, an accepted remedy
that named a claim the sponsor never made. Seven regulatory paraphrases had upgraded a guidance's
"should" to "must", slipped an interpretation in as a paraphrase, or cited the wrong source. All
were rewritten to keep each source's own words, and anything interpretive is now labeled as a
scenario premise.

Under its frozen rules the gate failed once, on a paraphrase that the operator's own repair had
left incomplete. A second, post-hoc repair of that paraphrase alone passed, and both results are
reported ([deviation 3](quality/DEVIATION-03-26NOV2026.md)).

## What happened during the run

The collector was built to stop rather than guess: one attempt per request, every cost reserved
before the call, and a permanent halt on anything it could not account for. It halted three times
before it finished ([incident record](mvp/RUN-INCIDENT-01-26NOV2026.md)).

The cause was not the models. Every call succeeded. OpenRouter posts each call's billing record a
little later, usually within 6 to 30 seconds, sometimes about two minutes, once more than fifteen.
The collector waited four seconds. The first diagnosis, a transient refusal, was wrong, and the
record says so.

Two collector changes fixed it:

- a two-minute read-only wait for the billing record;
- a marked fallback to the cost the response itself reports. That number matched the billing
  record on 23 of 23 calls where both existed.

Neither change touches what the models see. All 192 requests in the completed run are
byte-identical to the first attempt's.

The completed run needed no fallback at all. Its settled total, **$4.36**, matches the drop in the
API key's own remaining limit to the cent once a late charge from an earlier run is counted. The
addendum's $0.97 matches the key's drop exactly. The whole study, including the review panel, all
four run attempts and the addendum, committed **$24.58**. Of that, $24.42 is in published receipts
and ledgers, $0.001 is four diagnostic calls recorded in the
incident file, and $0.16 is one panel call whose bill was never confirmed, so its full reservation
stays counted ([spend record](SPEND.md)).

## Check it yourself

Python 3.11 or later, standard library only. No network, key or GPU is needed to check the record.
On Windows, clone to a short path or run `git config --global core.longpaths true` first: the
longest file path in the repository is 149 characters.

```console
git clone https://github.com/Angiebio/fda-dossier-bench.git
cd fda-dossier-bench
python -B scripts/build_synthetic_mvp.py --check
python -B scripts/build_mvp_report.py --check
python -B scripts/run_synthetic_mvp.py check
python -B scripts/run_addendum.py check
python -B quality/oracles.py
python -B -m unittest discover -s mvp/tests
```

The corpus and explorer rebuild byte for byte, both run plans still bind the files they name, the
computation checks agree with the key, and the tests pass. Every model response and billing
receipt is in `runs/`, with one account identifier redacted ([what and why](REDACTIONS.md)).

Checking the panel's inputs needs the network and `pypdf`.
`python -B quality/fetch_sources.py --verify` re-fetches the 19 sources from their recorded
addresses (eCFR at the pinned 23 November 2026 edition), compares them with the receipts without
overwriting them, and writes the texts the panel reads. On 30 November, 18 of 19 were
byte-identical. FDA's GMLP web page had changed in its HTML, with identical extracted text. Then
`python -B quality/panel.py check` confirms the frozen gate inputs. Re-running the panel or the
models needs your own OpenRouter key with a spending limit; both tools refuse a key without one.

## In this repository

| Path | What it is |
|---|---|
| `mvp/data/` | The thirty public packets, the answer key, the pattern records and the build manifest |
| `mvp/CONTENT.md`, `mvp/RUN.md` | Corpus and scoring contract; run guide |
| `mvp/LIVE-PREREGISTRATION-22NOV2026.md` | Preregistration and its dated amendments |
| `mvp/ADDENDUM-01-OPUS-5.5-30NOV2026.md`, `mvp/addendum-opus-5.5/` | Addendum 1 (Claude Opus 5.5): its preregistration, plan, quote, results and analysis |
| `mvp/run-plan.json`, `archives/` | The completed run's frozen plan; earlier plans as executed |
| `quality/` | The answer-key quality gate: protocol, deviations, code, planted errors, every verdict |
| `runs/` | Every saved response, billing receipt and scored result, for all four run attempts and the addendum (`run-5`) |
| `demo/` | The case explorer and the results report, each a single offline HTML file |
| `src/`, `scripts/` | Renderer, scorer, collector, report builders |
| `SPEND.md`, `REDACTIONS.md` | Every dollar and where its record is; the one redacted value |

Dated documents (the preregistration and its amendments, the reviews, the incident record) are
kept as written. They sometimes refer to working files or internal agent names from the
laboratory record that this curated copy does not include.

## Who made this

This is Angela N. Johnson's independent work, published through The Real Cat Labs. She led the
study and set its direction, including the answer-key quality gate as the standard for releasing
results. It was built inside the agent environment she engineered.

Ying Akhila, an AI research agent, built the instrument with Terminal Voice (T.V.), an AI coding
agent. "TV-4" in the files is T.V.'s fourth instance. Flame Johnson, an agentic AI staff member of
The Real Cat Labs, drafted the scenario patterns (drafting model Claude Fable 5.2), designed and
ran the answer-key quality gate, and operated the model run (as Claude Opus 5.5). GPT-6 Astra
reviewed the gate's design twice. The panel models are tools, not authors.
