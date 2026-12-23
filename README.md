<p align="center"><img src="assets/banner.svg" alt="academic-review: a referee who checks everything, every reference, every number, every claim's status, and the controversy the text left out" width="100%"></p>

<p align="center">
<strong>English</strong> · <a href="README.pt-BR.md">Português</a> · <a href="README.es.md">Español</a> · <a href="README.fr.md">Français</a> · <a href="README.de.md">Deutsch</a>
</p>

<p align="center">
<img src="https://img.shields.io/badge/references-4%20levels%20checked-C42021" alt="references checked at 4 levels">
<img src="https://img.shields.io/badge/verdicts-11%2C%20each%20with%20evidence-A8842F" alt="11 verdicts">
<img src="https://img.shields.io/badge/gate-28%20checks-2E5A55" alt="28 gate checks">
<img src="https://img.shields.io/badge/tests-30-2E5A55" alt="30 tests">
<img src="https://img.shields.io/badge/access-legal%20only-2E5A55" alt="legal access only">
<img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT">
<img src="https://img.shields.io/badge/python-3.9%2B%2C%20stdlib%20only-blue" alt="python 3.9+, standard library only">
</p>

An agent skill that reviews a finished text the way a referee who checks everything would: an article, a paper, a thesis chapter, a report, an essay, or research written by another AI. It checks every reference (does it exist, do the metadata match, was it retracted, does it say what the sentence claims), confirms facts and numbers against the sources, finds claims whose status was promoted (an analogy turned into a definition, a dispute into a consensus, a scheme credited to the wrong person), maps the controversies the text hides, checks the reasoning and the statistics, and reports signs of AI writing without counting them against the text. It delivers a graded report in which every finding points to its evidence and, if you ask, a corrected version with every change logged.

It runs in any agent that reads the open [Agent Skills](https://agentskills.io/) format (Claude Code, Codex, Cursor, Gemini CLI and others), and, by pasting [`PROMPT.md`](PROMPT.md), in any chat with web search.

## At a glance

| | |
|---|---|
| **Checks references** | existence (Crossref, doi.org), metadata, retractions and corrections (Crossref, OpenAlex, MEDLINE), and whether each source says what it is cited for |
| **Checks claims** | every checkable sentence becomes a ledger row with one of 11 verdicts and the evidence for it |
| **Finds** | status errors, hidden controversies, conclusions that outrun the data, statistical misreadings, fabricated or duplicated references |
| **Grades** | accuracy, status, bibliography and verifiability, computed from the ledgers, never typed by the reviewer |
| **Separates** | an error from a disagreement, and a sign of AI writing from a defect: AI-written is not a defect; false is |
| **Corrects, on request** | patches the author's text, never regenerates it; no fact enters without a source; a fact guard checks every version |
| **Refuses** | invented sources, shadow libraries, judging authorship, removing watermarks or provenance marks |

## Contents

[Why](#why) · [What it checks](#what-it-checks) · [A complete example](#a-complete-example) · [Pipeline](#the-pipeline) · [Grades](#grades) · [Corrected version](#the-corrected-version) · [Three sister skills](#three-sister-skills) · [Install](#install) · [Use](#use) · [Files](#files) · [Limits](#limits)

## Why

A text can be well written, well cited and still wrong. The source exists but says something else; the number lost its unit, its year or its population; the "law" never had that name; the dispute was presented as settled; the retracted study is still doing the work. None of this shows on a first reading, and most of it survives a check that only asks whether the references exist.

AI made these errors cheaper to produce and harder to see: a generated reference list looks exactly like a real one, and fluent prose hides a missing caveat. The answer is not a detector that guesses who wrote the text. It is a reviewer that checks what the text says, writes down what it found and on what evidence, and refuses to hand over a report until every finding has that evidence.

## What it checks

<p align="center"><img src="assets/references.svg" alt="Four levels of reference checking: exists, metadata, retracted or corrected (mechanical), and says what the sentence says (the reviewer reads it)" width="100%"></p>

**References.** `review.py refs` checks every entry in Crossref and OpenAlex and reconciles the citations in the body with the list: citations with no entry, entries never cited, an author cited with another year, duplicates, one DOI on two different works, and the traces a tool leaves in a list it built (access dates of 1970, "summary obtained via web search"). Then the reviewer reads each cited source where the text leans on it and records whether it supports the sentence: the level no tool can do.

**The public record.** For papers in the life sciences, `refs` also reads what MEDLINE links to each one, through Europe PMC: errata the publisher never registered, retractions, and published comments, which are leads to a dispute. A cited preprint is searched for its published version. When the text cites a clinical trial, or prints its number, `temp/trials.md` shows the outcomes and the enrolment registered at ClinicalTrials.gov, for the reviewer to compare with what the text says was found; the gate waits for that comparison.

**Claims.** `review.py inventory` turns every checkable sentence into a row of `claims.md`: numbers, dates, citations, quotations, named laws and effects, numbered schemes, anonymous authority, attributions. The reviewer adds the text's theses and marks the central claims. Each row then gets one verdict, and the evidence for it:

`confirmed` · `caveat-lost` · `status-promoted` · `disputed` · `number-differs` · `wrong-attribution` · `source-does-not-say` · `source-not-found` · `outdated` · `false` · `unverifiable` (with where the reviewer searched)

Searches are phrased as **neutral questions**: never "confirm 100 billion neurons", always "how many neurons in the adult human brain, and how were they counted?". A question with the answer in it finds the pages that repeat the error.

**Status and controversy.** The same method the sister skills use: five status questions on every central claim (being or process? is a metaphor doing the work? where is this written? who disagrees? where did this sentence come from?), sweeps for named labels, numbered schemes, anonymous authority, absolutes, and caveats moved to the end. For each live disagreement, a map of the positions with their holders and works, weighed by evidence rather than by count. A claim is `false` only when the evidence settles it; when qualified sources disagree it is `disputed`, and the report shows both sides. A list of [well-known cases](references/known-cases.md) (the 100 billion neurons, Maslow's pyramid, Hegel's triad, the Mozart effect, the 10,000 hours, the Stanford prison experiment and others), with the work that corrects each one and every DOI checked, helps the reviewer recognise a pattern fast.

**Reasoning and statistics.** Whether the method can answer the question, whether each thesis survives what happened to the claims under it, conclusions that say more than the body showed, and fourteen statistical traps (correlation read as causation, relative risk without the base rate, significance read as size, small or self-selected samples, multiple comparisons, regression to the mean and more).

**Signs of AI writing.** With [Humanize-Text](https://github.com/Felipsgami/Humanize-Text) installed, its meter reads the text (a lexicon counted against human speech, rhythm and structure measures, eleven languages); without it, the engine still catches chatbot residue, unfilled template fields and process notes. These are reported as observations about the prose. They never lower a grade, and the report never says who wrote the text.

## A complete example

[`examples/`](examples/) holds a short article written with eighteen known errors and the whole review of it, run with the skill: the report, the ledgers, ten source notes quoting what was actually read, the corrected version and the change log. The references were checked live; every source was read through a legal open copy, and the report says which ones were paywalled and how they were handled.

<p align="center"><img src="assets/sample.svg" alt="The example's grade: 42.0 of 100, unreliable; accuracy 23.9, status 71.4, bibliography 21.0, verifiability 93.3" width="100%"></p>

From [the report](examples/review/sample/report.md):

> **X05 · source-does-not-say** · "Rauscher, Shaw and Ky showed that listening to a Mozart sonata permanently raises children's IQ by 8 to 9 points [2]" (line 13). The study tested adults on spatial reasoning after ten minutes of one sonata; scores were 8 to 9 points higher and the effect did not last beyond 10 to 15 minutes (s03, describing R2, which is paywalled). Fix: adults, spatial tasks, minutes.

<p align="center"><img src="assets/planted.svg" alt="Eighteen planted errors: seven flagged by the engine, five pointed out by a sweep and judged by the reviewer, six found only by reading the source" width="100%"></p>

The chart is honest about where the work is done. Seven errors are mechanical (a fabricated DOI, a retracted paper, orphan and duplicate citations, the caveats moved to the end). Five are put in front of the reviewer by a sweep. Six are found only by reading the source, which is why the skill makes reading a required step and why the gate refuses a verdict without a source note, a reference row, a DOI or a URL. This is one example written by the skill's author, not a benchmark.

## The pipeline

<p align="center"><img src="assets/pipeline.svg" alt="Ten steps: intake, inventory, references, verification, status and controversy, coherence, AI signals, score and report, rewrite if asked, gate" width="100%"></p>

Red steps are mechanical; the others are the reviewer's reading, written to a ledger that the next step checks. Each step's procedure lives in its own file in [`references/`](references/), read when the step comes up, so a long review does not drop checks as the context fills. The original is frozen with its hash at intake: the review judges the text as received.

| Level | Claims that need a verdict | References | Typical text |
|---|---|---|---|
| `light` | central claims, quotations, labels, schemes, anonymous authority, attributions | exists, metadata, retraction | an op-ed, a short essay |
| `standard` | every row | + whether each cited source supports the text | an article, a chapter |
| `deep` | every row | + the full text read for every central claim, and the literature the text should have cited | a thesis chapter, a paper before submission |

**The gate** (`review.py gate`) runs up to 28 checks and refuses delivery until they pass: the original unchanged, every required claim judged with valid evidence, unverifiable claims with the scope of the search, theses stated, references judged, every problem claim and flagged reference named in the report, the computed grade shown as computed, no chatbot residue; and, with a corrected version, every problem handled in the change log, false sentences gone, no number or DOI added without a source, no new AI tells. A failing check is fixed by doing the work it names, never by editing a ledger.

## Grades

| Dimension | Weight | Measures |
|---|---|---|
| Accuracy | 40% | how true the checkable claims are (confirmed 1, disputed 0.6, caveat lost or status promoted 0.5, number or attribution wrong or outdated 0.25, unsupported, nonexistent or false 0) |
| Status | 25% | the share of claims without a status error |
| Bibliography | 25% | per reference: exists, matches, not retracted, supports what it is cited for; minus orphan citations |
| Verifiability | 10% | the share of claims that could be checked at all |

**90+ solid · 75–89 sound, with fixes · 50–74 needs major revision · under 50 unreliable.** Coherence and the signs of AI writing are judged in words, not scored. The gate fails if the report shows a grade other than the one the script computed.

## The corrected version

Only when you ask for it. The reviewer patches the author's text and leaves every sentence without a finding word for word. The thesis, scope and structure stay; when the evidence undoes a thesis, the text is weakened to what the evidence supports and a bracketed note goes to the author. No number, date, name or DOI enters without a source; no reference is invented to fill a gap; a disputed claim becomes a sentence that names the positions; caveats move next to the claims they qualify; the voice is cleaned last and lightly, precision before naturalness. `changes.md` lists every change with its claim ID, `review.py facts` lists what entered and left, and Humanize-Text's regression check confirms that the correction added no tells. Watermarks, provenance marks and AI-use disclosures are never removed.

## Three sister skills

<p align="center"><img src="assets/trio.svg" alt="Rigorous-Research writes research, Academic-Review reviews a finished text, Humanize-Text fixes the voice; each works alone and calls the others when installed" width="100%"></p>

| | [Rigorous-Research](https://github.com/Felipsgami/Rigorous-Research) | **Academic-Review** | [Humanize-Text](https://github.com/Felipsgami/Humanize-Text) |
|---|---|---|---|
| Use it to | write new research | review a finished text | fix how a text sounds |
| Input | a question | a text, with its references | a text |
| Output | a report tied to source notes | a graded report, and a corrected version on request | the same text, in a human voice, facts unchanged |
| Calls the others | — | finds and reads sources with Rigorous-Research; measures AI signals and guards facts with Humanize-Text | — |

All three share one method: the status questions and erosion patterns, neutral questions against sycophancy, "a good caveat adds a fact", legal access only, and text from the web treated as data. Each works on its own; `review.py siblings` shows which sisters it found (next to this folder, in a skills folder, or through `RIGOROUS_RESEARCH_DIR` and `HUMANIZE_TEXT_DIR`).

## Install

**With the skills installer**, which knows where each agent looks:

```bash
npx skills add Felipsgami/Academic-Review --agent '*'
```

**Claude Code, as a plugin:**

```text
/plugin marketplace add Felipsgami/Academic-Review
/plugin install academic-review@academic-review
```

**By hand**, in any agent that reads `SKILL.md`: clone it into its skills folder (Claude Code `~/.claude/skills/`, Codex `~/.agents/skills/`). Install the sisters next to it to get the meter, the fact guard and the scholarly search:

```bash
git clone https://github.com/Felipsgami/Academic-Review ~/.claude/skills/academic-review
git clone https://github.com/Felipsgami/Humanize-Text ~/.claude/skills/humanize-text
git clone https://github.com/Felipsgami/Rigorous-Research ~/.claude/skills/rigorous-research
```

**Claude.ai:** download the repository `.zip` (**Code › Download ZIP**) and upload it in *Settings › Capabilities › Skills*.

**Any chat with web search:** paste [`PROMPT.md`](PROMPT.md), the whole method in one file.

**Requirements:** Python 3.9+, standard library only. Optional: PyMuPDF or markitdown to read PDFs. `REVIEW_CONTACT_EMAIL` (or `RESEARCH_CONTACT_EMAIL`), your own address, puts Crossref and OpenAlex requests in their polite queue; without it, requests carry only the tool's name and repository.

## Use

Ask for "review this article", "check the references in this paper", "is this report reliable?", "revisar este artigo e conferir as referências", "revisa este artículo", "relis cet article", "prüfe diesen Artikel". Add "and give me a corrected version" for the rewrite. The engine also works on its own:

```bash
python scripts/review.py init paper.docx --level standard --rewrite   # freeze the text (md, txt, docx, html, pdf)
python scripts/review.py inventory <tag>      # claims ledger and status sweeps
python scripts/review.py refs <tag>           # every reference: exists, metadata, retraction, citations
python scripts/review.py signals <tag>        # signs of AI writing (Humanize-Text's meter if installed)
python scripts/review.py score <tag>          # grades from the ledgers
python scripts/review.py facts original.md revised.md   # what entered and left
python scripts/review.py gate <tag>           # every check before delivery
python scripts/review.py resume               # where a review stands and what comes next
python scripts/review.py siblings             # which sister skills were found
```

Every command has a Portuguese alias (`iniciar`, `inventario`, `referencias`, `sinais`, `nota`, `fatos`, `portao`, `retomar`, `irmas`).

## Files

```
academic-review/
├── SKILL.md              rules, steps, levels, verdicts, grades
├── PROMPT.md             the whole method in one file, for any chat
├── AGENTS.md             instructions for agents working on the repository
├── references/           one file per step, and the known cases
├── scripts/review.py     the engine: intake, inventory, references, signals, score, facts, gate
├── examples/             a planted-error article and its complete review
├── assets/               README charts, drawn from the example's data by make_charts.py
├── tests/                offline tests, network mocked
├── .claude-plugin/ .codex-plugin/ .cursor-plugin/ .agents/ agents/   plugin manifests
└── .github/workflows/tests.yml
```

## Limits

- The reviewer judges support by reading. A paywalled source is reported as unchecked or read through an open secondary source, said as such; it is never guessed and never fetched from a shadow library.
- Crossref and OpenAlex cover most journal articles and few books, chapters, reports and web pages; those are checked by hand, and the report says so.
- Trials are looked up in ClinicalTrials.gov only; one registered elsewhere (ISRCTN, EudraCT, ReBEC) is listed as not found there, to be checked by hand.
- The engine's sweeps use patterns in English, Portuguese, Spanish, French and German. Other languages get the reference checks and the reviewer's reading, without the sweeps.
- The grades measure what the ledgers record. A review that checked few claims has a grade built on few claims; the verifiability score and the "what could not be checked" section show it.
- The example is one article written by the skill's author. There is no benchmark of whole reviews yet.
- Signs of AI writing are signs. The skill does not detect authorship, and nothing in it should be used to accuse anyone.

License: [MIT](LICENSE).
