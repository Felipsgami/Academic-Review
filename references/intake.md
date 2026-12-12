# Intake and inventory (steps 0 and 1)

## What the user wants
Read the request once and settle five things. Ask **one** short question only if an answer changes the work and cannot be inferred; otherwise take the most likely reading and say which in the report's method section.

| Decision | Default | Changes when |
|---|---|---|
| **Deliverable** | report only | the user says "fix", "rewrite", "corrected version", "reescreva", "corrija", "corrige", "réécris", "überarbeite": add `--rewrite` |
| **Level** | `standard` | "quick look", "só as referências", a short op-ed → `light`; "for submission", "thesis", "before the defence", "deep" → `deep` |
| **Report language** | the language the user writes in | the user names another |
| **Genre** | `academic` | essay, journalism, popular science, a post → `essay` or `general`. Genre changes what counts as a missing citation, never what counts as false |
| **Focus** | everything | the user asks for one thing ("only the references", "only the statistics"): do that thing at full depth and say what was not reviewed |

A text that is not the user's (a paper they are refereeing, a report from another AI, a student's work) is reviewed the same way. The report is about the text, never about the person.

## Freezing the text
`review.py init <file>` converts the file to Markdown and stores its hash. Check the conversion before going on: headings, footnotes and the reference list must have survived. A PDF whose two columns were merged, or whose footnotes landed mid-sentence, is converted again (Rigorous-Research `research.py read <file>`, or ask the user for the source file). Tables and equations that did not convert are listed in the method section as not reviewed.

## The inventory
`review.py inventory <tag>` writes `claims.md`: one row per sentence that has something to check (a number, a date, a citation, a quotation, a named law or effect, a numbered scheme, an anonymous authority, an attribution). It also writes `temp/inventory.md` with the sweeps the next steps use. The script finds candidates; you decide what they are.

Then, by hand, before any search:
1. **State the theses.** Replace the placeholder `T1` with the text's central claims, in your words, one per row (`T1`, `T2`...), usually three to seven. A thesis is what the text wants the reader to believe at the end. They get verdicts like any other row, from what the rows under them found.
2. **Mark the central claims** with `*` after the ID (`X04*`): the ones a thesis rests on. If one of them falls, a thesis falls. Typically a fifth to a third of the rows.
3. **Add what the regexes missed.** Claims with no number, citation or label can still be checkable ("the method was abandoned in the 1990s", "most clinicians agree"). Add them as rows `X90`, `X91`... with kind `claim`.
4. **Drop what is not a claim.** A row the script took for a claim (a figure caption, a sentence that only announces the next section) gets verdict `confirmed` with evidence pointing to the line itself only if it really asserts nothing checkable; otherwise delete the row and say so in the Note of the row above. Do not delete rows to make the ledger shorter.
5. **Split compound rows.** A sentence with two claims and two sources becomes `X05a` and `X05b`.

## Reading the text before judging it
Read the whole text once, start to end, before checking anything. Write down in `temp/coherence.md` (it is used again in step 5):
- the question the text asks and the answer it gives;
- the method it says it used (survey of literature, experiment, case, argument);
- where the conclusions are, and whether they say more than the body showed.

## Citation style
Note the style (numeric, author-year, footnotes, mixed). The engine reconciles numeric and author-year citations; footnote references and "op. cit." chains are reconciled by hand. A text that mixes styles is a finding for the bibliography section, not a reason to skip reconciliation.
