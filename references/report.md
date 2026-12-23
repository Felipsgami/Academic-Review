# The report (steps 7 and 9)

## Grades
`review.py score <tag>` computes four grades from the ledgers and writes `temp/score.json`. Run it after the last change to `claims.md` or `temp/references.md`; the gate refuses a stale score.

| Dimension | Weight | How it is computed |
|---|---|---|
| **Accuracy** | 40% | mean over judged claims (excluding `unverifiable`): confirmed 1 · disputed 0.6 · caveat-lost and status-promoted 0.5 · number-differs, wrong-attribution and outdated 0.25 · source-does-not-say, source-not-found and false 0 |
| **Status** | 25% | share of judged claims without a status error (status-promoted, caveat-lost, disputed) |
| **Bibliography** | 25% | per reference: 1, minus metadata errors, process traces and partial support; 0 for a DOI that resolves nowhere, a DOI of another work, a retraction or no support; minus 2 points per citation with no entry |
| **Verifiability** | 10% | share of judged claims that could be checked at all |

**Overall** is the weighted mean of the dimensions that could be measured: **90+ solid · 75–89 sound, with fixes · 50–74 needs major revision · under 50 unreliable**. Coherence and AI signals are judged in words. The grade is what the script computed; if it feels wrong, the ledger is wrong or the weights do not fit this text: fix the ledger, or say in the method section why the grade misleads here. Never type a different number.

## Structure
Write `report.md` in the user's language, with these section markers exactly (the gate looks for them; they do not show when the Markdown is rendered). Every claim and reference with a problem is named by its ID (`X04`, `R6`), so the author can find it in the ledgers.

```markdown
# Review: <title of the text>
<!-- ar:summary -->
## Summary
Four to eight sentences: what the text claims, the overall grade and its label, the three findings
that most change what a reader should believe, and whether the central theses survive.

<!-- ar:scores -->
## Grades
| Dimension | Grade | Reading |
| Accuracy | 41.7 | unreliable |  ... | Overall | 52.3 | needs major revision |
Counts by verdict, in one line.

<!-- ar:claims -->
## Claims that need correction
One entry per problem row, most serious first (false, source-not-found, source-does-not-say, outdated,
number-differs, wrong-attribution, status-promoted, caveat-lost, disputed):
**X01 · number-differs** · "The human brain contains 100 billion neurons" (line 9)
What the evidence says, in one or two sentences, with the source (s01, R1). The fix, in one line.

<!-- ar:references -->
## References
A table of every reference with a problem (exists, metadata, editorial state, support), then the
citations with no entry, duplicates and fabrication signatures, then missing literature (deep level
and central claims).

<!-- ar:status -->
## Status of the claims
Analogies read as definitions, labels and numbered schemes, anonymous authority, caveats moved to
the end. Each with its row ID.

<!-- ar:controversies -->
## Controversies the text does not show
For each: the positions with holders and works, the state of play, what the text did.
"None found" is a valid section, with the searches that were run.

<!-- ar:coherence -->
## Argument and reasoning
Theses against their support (T1, T2... with verdicts), overreach, contradictions, statistics.

<!-- ar:ai-signals -->
## Writing
The meter's reading and the habits that most affect the reader (ai-signals.md). Not a judgement
of authorship.

<!-- ar:corrections -->
## What to fix, in order
A numbered list the author can work through: first what is false or unsupported, then what is
overstated, then references, then writing. If a corrected version was requested, say it is in
revised.md and that changes.md lists every change.

<!-- ar:unverified -->
## What could not be checked
Unverifiable claims with where they were searched, paywalled sources, parts of the text not
reviewed (tables that did not convert, out-of-scope sections), offline checks.

<!-- ar:method -->
## How this review was done
Level, date, databases and tools used (Crossref, OpenAlex, MEDLINE through Europe PMC, ClinicalTrials.gov, the sister skills if installed), how
many claims and references were checked and how, and anything the reviewer decided without asking.
```

## Tone
Write for the author, who will have to fix it, and for a reader deciding whether to trust it. Name the error, the evidence and the fix; do not editorialise ("sloppy", "obviously"). Credit what is right: a section with no findings gets one sentence saying so. A finding the reviewer is unsure of is stated with its uncertainty and its evidence, never inflated to fill the report.

## The gate
`review.py gate <tag>` must pass before delivery. It checks: the original is unchanged; the request is recorded; inventory, references and signals ran; every required claim has a verdict from the vocabulary with valid evidence (a source note that exists, a reference row, a DOI or a URL); unverifiable rows say where you searched; theses were stated (standard and deep); references have *Supports* filled and every registered trial is compared with the text (standard and deep); central confirmed claims rest on a source you read (deep); the report has every section marker, names every problem claim and every flagged reference, shows the computed overall grade, and carries no chatbot residue, placeholders or process notes. With a rewrite, it also checks `revised.md` (see `rewrite.md`).

A failing check is fixed by doing the work it names, never by editing a ledger to make it pass. If the work cannot be done (offline only, a paywall), the method section says so, and `gate --allow-offline` is the only exception the gate accepts.

## Delivery
Give the user the report, not the ledgers: a short message with the overall grade, the three main findings and the path to `report.md` (and to `revised.md` if requested). The ledgers stay in the folder for anyone who wants to audit the review.
