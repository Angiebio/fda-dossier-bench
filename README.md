# FDA Dossier Bench

**Does the supplied evidence support the sponsor's conclusion?** Thirty fictional FDA submission
dossiers, an answer key reviewed by models that are not being tested, six frontier models scored
against it (and a seventh, added afterwards as a marked addendum), and every run request, response
and bill on the record.

Angela N. Johnson, PhD, RAC · study lead · The Real Cat Labs · November 2026 · MIT licence

---

## What it asks

Each dossier is a small, complete packet: a regulatory context, the product and study facts, a
submitted record and the sponsor's own bounded conclusion. The system under review answers one
question in a fixed JSON format: is that conclusion **supported**, **inadequate** (the evidence is
there and does not support it), **not evidenced** (the evidence it needs was not supplied) or
**unable to assess**. If there is a problem, it writes one finding in the four-part shape FDA's
device deficiency guidance recommends (what was submitted, the issue, the basis, the request), and
cites the paragraphs it relied on.

Ten scenario families cover six US routes: IDE, IND, 510(k), PMA, NDA and BLA. They include
configuration control in an implanted stimulator, a salt-to-base dose calculation, an infusion-bag
stability hold, Holm versus fixed-sequence multiplicity, analysis-population substitution in a
PMA, antibody comparability after a site transfer, nonclinical duration under ICH M3(R2), and
patient overlap in an AI device's test set. Every family comes in three variants: a **supported
near miss** that a careless reviewer would flag, a genuinely **inadequate** version, and a version
with the decisive evidence **missing**. Everything is invented. There are no real products,
sponsors or patients.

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

**Addendum: Claude Opus 5.5.** It was added on 30 November, after the six results above had been
seen, at the study lead's request. Opus is the Claude model she sees regulated teams using. It ran
on its own preregistered plan with the same thirty dossiers, prompt, settings and scorer, and agreed
with the key on all thirty. None of its ten answers to supported near misses flagged a problem that
was not there. It is not an independent measure. The agent that designed and ran the answer-key
review, and drafted the key's repairs, runs on Claude Opus 5.5. This model therefore overlaps the
key's authorship more than any of the six, and it is not part of the preregistered contrast below
([addendum](mvp/ADDENDUM-01-OPUS-5.5-30NOV2026.md), [its results](demo/addendum-opus-5.5.html)).

**What stands out.** Among the six preregistered models, of the 60 responses to supported near
misses, 59 were valid, and none of those flagged a problem that was not there. The sixtieth was cut off (below). Of the 20 misses
overall, 18 are disagreements over which label fits, and in **every one of those 18 the model's
own summary or finding names the same gap the key names**:

- **Inadequate labeled not evidenced (9).** The evidence was supplied and did not support the
  claim; the model described exactly that gap and called it missing evidence.
- **Not evidenced labeled unable to assess (7).** The model named the missing evidence and then
  abstained instead of using the not-evidenced label.
- **Not evidenced labeled inadequate (2).** The model named the absent report and called the
  conclusion inadequate.
- **Two DeepSeek answers stopped at the 4,096-token cap** before their JSON closed. They count as
  misses.

The four labels are this benchmark's conventions, not FDA categories (FDA's device guidance, for
one, treats a request for missing information as a deficiency). The prompt names them without
defining them against each other. These misses therefore say as much about the instrument's
label boundaries as about the models, and the mechanical score understates what the models
found. Sharper definitions are for the next version, not this preregistered run.

**Author overlap.** The patterns were drafted with a Claude model and the dossiers rendered with an
OpenAI model, so the preregistered contrast compares those two with the other four: 0.944 against
0.852. Claude Fable 5.2 itself did not score perfectly and Gemini, outside the overlap group, did.
The contrast cannot separate self-preference from capability, and it is reported as exploratory.

**Read it carefully.** These are mechanical diagnostics: the right label and the right citation
addresses. They do not show that a model's reasoning is sound, and five of six models scored 27
or more of 30 on these compact dossiers. The instrument is the contribution; harder held-out dossiers
come next.

[Explore every case and its answer key](demo/mvp.html) · [Full results, per model and per case, with token and
cost accounting](demo/live-results.html) · [Corpus and scoring contract](mvp/CONTENT.md)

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

**One disclosure.** Under its frozen rules the gate **failed** once, on a paraphrase that the
operator's own repair had left incomplete. A second, post-hoc repair of that paraphrase alone
passed, and both results are reported ([deviation 3](quality/DEVIATION-03-26NOV2026.md)).

This is review by models outside the evaluation, with selected computations checked in code. It is
not independent expert validation.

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

## Where the guarantee ends

- Every dossier is fictional and compact. Real submissions are larger, messier and more ambiguous.
  Five of the six preregistered models are near ceiling here, and the addendum model scored 30.
- Scores are mechanical: the right disposition and citation addresses. Semantic and expert
  correctness are not scored.
- The answer key was drafted by an agent and reviewed by other models. No independent human
  expert has adjudicated it.
- Thirty cases are ten dependent triplets, not thirty independent trials.
- The public cases are not a sealed test set. Treat any score on them as a development
  diagnostic.
- This makes no claim about how FDA would decide any real submission.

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
