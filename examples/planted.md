# Errors planted in the sample article

The sample article was written for the example with these errors in it. The table says how the review found each one: **engine** (the script flagged it with no judgement needed), **pointed** (a script sweep put the sentence in front of the reviewer, who judged it), **read** (only reading the source found it). This is one example written by the skill's author, not a benchmark: it shows where the work is done, not how often the skill succeeds.

| # | Error | Row | Found by | Where |
|---|---|---|---|---|
| 1 | Fabricated reference (DOI registered nowhere) | X06, R6 | engine | `refs`: DOI NOT FOUND |
| 2 | Retracted paper used as evidence | X11, R3 | engine | `refs`: RETRACTION in Crossref and OpenAlex |
| 3 | Citation with no entry in the list ([8]) | X11 | engine | `refs`: citations with no entry |
| 4 | Author cited with the wrong year (Azevedo 2007 for 2009) | X03 | engine | `refs`: orphan citation, with the R1 hint |
| 5 | Duplicate reference, never cited | R7 | engine | `refs`: duplicate, same DOI |
| 6 | Caveats moved to a closing section | — | engine | `inventory`: caveat position |
| 7 | Stock phrases of generated prose | — | engine | `signals`: Humanize-Text meter |
| 8 | Anonymous authority ("studies show") | X02 | pointed | `inventory`: anonymous-authority sweep |
| 9 | Analogy stated as identity ("literally a computer") | X02 | pointed | `inventory`: copula sweep; judged `disputed` after reading |
| 10 | Popular label promoted to a finding (Mozart effect) | X04 | pointed | `inventory`: label sweep |
| 11 | Popular "rule" presented as proof (10,000 hours) | X07 | pointed | `inventory`: label and absolute sweeps |
| 12 | Numbered scheme with the wrong author (Hegel's triad) | X10 | pointed | `inventory`: scheme sweep |
| 13 | Round number the cited source corrects (100 billion neurons) | X01 | read | source note s01 |
| 14 | Cited source reaches the opposite conclusion (primate brain) | X03 | read | source note s01 |
| 15 | Study described with the wrong population, measure and duration (Mozart 1993) | X05 | read | source note s03 |
| 16 | Cited meta-analysis says the opposite ("almost all") | X08 | read | source note s04 |
| 17 | Famous image credited to the wrong author (Maslow's pyramid) | X09 | read | source note s05 |
| 18 | Unsourced claim about policy ("many states") | X90 | read | added to the ledger by the reviewer; left `unverifiable` |
