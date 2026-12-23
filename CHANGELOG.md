# Changelog

## 1.1.0 · 2026-12-23

### Added
- **Notices from MEDLINE** (through Europe PMC) as another source of editorial state in `refs`: retractions, errata and expressions of concern the publisher did not register in Crossref. Published comments on a cited paper are listed as leads to a dispute.
- **Registered trials** (`temp/trials.md`): for each trial the text cites or numbers, the primary and secondary outcomes, enrolment, dates and status at ClinicalTrials.gov, to compare with the text. New gate check `trials-compared` (standard and deep), up to 28 checks in all.
- **Preprints**: the published version, by Crossref's link or as a title match to open.
- An entry Crossref does not know is looked up in Europe PMC by title, year and first author.

### Fixed
- The engine runs on Python 3.9 again: it used an argument of `Path.write_text` that only exists from 3.10.
- A service that refuses to answer (OpenAlex's daily limit, for one) is now named under the table; before, its silence read as a clean result. After three refusals the host is asked once per entry instead of three times.

### Tests
- 30, offline.

## 1.0.0 · 2026-12-09

First public version.

### Added
- **Engine** `scripts/review.py` (Python 3.9+, standard library only): `init` freezes the text with its hash (Markdown, text, Word, HTML, PDF through PyMuPDF or markitdown); `inventory` turns every checkable sentence into a row of `claims.md` and writes the status sweeps (copula with a metaphor noun, agency, absolutes, named labels, numbered schemes, anonymous authority, caveat position, name and year variants, repetition, chatbot residue) in English, Portuguese, Spanish, French and German; `refs` checks every reference in Crossref and OpenAlex (existence, metadata, retraction, correction), reconciles numeric and author-year citations with the list, and flags fabrication signatures (one DOI on two works, duplicates, process traces); `signals` runs Humanize-Text's meter when installed; `score` computes four grades from the ledgers; `facts` lists what entered and left between versions; `gate` runs up to 27 checks before delivery; `resume` and `siblings`.
- **Method** in `SKILL.md` and nine procedure files: intake, bibliography (four levels of reference checking and the missing literature), verification (neutral questions, the five-tuple for numbers, quotations, negative claims, source notes), status and controversy, coherence and statistics, AI signals, report, rewrite, and 27 known cases with every DOI checked live.
- **Eleven verdicts**, each with evidence; a claim is `false` only when the evidence settles it, `disputed` when qualified sources disagree.
- **Corrected version on request**: patched, never regenerated; change log keyed to the claims; no fact without a source; Humanize-Text's regression check when installed.
- **Portable prompt** (`PROMPT.md`) for any chat with web search.
- **Example**: an article with eighteen planted errors and its complete review, run live (report, ledgers, ten source notes, corrected version, change log; gate 26 of 26).
- **README** in English, Portuguese, Spanish, French and German, with charts drawn from the example's data (`assets/make_charts.py`).
- **Tests** (22, offline, network mocked), **CI** on Linux, Windows and macOS with Python 3.9, 3.12 and 3.13, plugin manifests for Claude Code, Codex and Cursor, `AGENTS.md`, `package.json` for pi.

### Known gaps
- No benchmark of whole reviews; the example is one article written by the skill's author.
- The sweeps cover five languages; other languages get reference checks and reading only.
- Books, chapters, reports and web pages are mostly outside Crossref and are checked by hand.
