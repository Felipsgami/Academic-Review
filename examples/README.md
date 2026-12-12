# Example: a complete review

[`sample-article.md`](sample-article.md) is a short article written for this example, with errors of the kinds that recur in real papers and in AI-written research: a round number that the cited source corrects, a study described as saying the opposite of what it found, a reference that does not exist, a retracted paper still used as evidence, two famous schemes with the wrong author, a caveat moved to the end, and the stock phrases of generated prose.

[`review/sample/`](review/sample/) is the whole review of it, run with the skill on 2026-12-09 at the standard level with a corrected version requested. The references were checked live in Crossref, OpenAlex and doi.org; every source note quotes what was actually read, through legal open copies only, and says so when a source was paywalled.

| File | What it is |
|---|---|
| [`report.md`](review/sample/report.md) | the report: grade 42.0 of 100, unreliable; every finding with its evidence |
| [`revised.md`](review/sample/revised.md) | the corrected version, patched from the original |
| [`changes.md`](review/sample/changes.md) | every change, with the claim it answers |
| [`claims.md`](review/sample/claims.md) | the claims ledger: 15 rows, verdict and evidence for each |
| [`temp/references.md`](review/sample/temp/references.md) | the reference ledger: existence, metadata, retractions, support |
| [`sources/`](review/sample/sources/) | ten source notes, each with the passage read and how it was accessed |
| [`temp/inventory.md`](review/sample/temp/inventory.md), [`status.md`](review/sample/temp/status.md), [`coherence.md`](review/sample/temp/coherence.md), [`ai-signals.md`](review/sample/temp/ai-signals.md) | the sweeps and the notes behind each section of the report |
| [`original.md`](review/sample/original.md), [`run.json`](review/sample/run.json) | the text as received, frozen with its hash |

To check the example yourself: `REVIEW_DIR=examples/review python scripts/review.py gate sample` (26 of 26 checks pass; the last one needs Humanize-Text installed).
