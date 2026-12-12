# The corrected version (step 8, only on request)

Write it only when the user asked for it (`init --rewrite`, or a request after the report). The corrected version is the author's text with the errors fixed. It is not a new text on the same subject.

## Rules
1. **Patch, do not regenerate.** Start from `original.md` and change the sentences that the review found wrong. Paragraphs with no findings stay as they are, word for word. A rewrite from scratch loses what the author got right and adds new errors nobody checked.
2. **Keep the thesis, the scope and the structure.** If the evidence undoes a thesis, do not invent a new one: weaken it to what the evidence supports and add a bracketed note for the author (`[Author: the review found no support for T2; see report, X07–X09]`). Section order, headings and length stay close to the original.
3. **Every change answers a row.** Each problem row in `claims.md` gets an entry in `changes.md`, even when the decision is to cut the sentence or leave it with a note. Format:
   ```
   ## X01 · number-differs · line 9
   Before: The human brain contains 100 billion neurons [1], and each of them is shaped by experience.
   After:  The adult human brain contains about 86 billion neurons [1], and their connections are shaped by experience.
   Why: Azevedo et al. 2009 (s01) counted 86.1 ± 8.1 billion; "each of them is shaped" overstated the source.
   ```
4. **No new fact without a source.** A number, date, name or DOI that enters the text must come from a source note in `sources/` or be justified in `changes.md`. `review.py facts original.md revised.md` lists what entered and left; the gate fails on an added number or DOI it cannot trace.
5. **Never invent a reference.** A claim whose source was not found is rewritten to what a real source supports, with that source; or marked for the author; or cut. A plausible-looking reference added to fill the gap is the exact error this skill exists to catch.
6. **Fix the references.** Correct metadata, replace a wrong DOI with the right one (checked), remove duplicates, add the entries for orphan citations if the work exists, mark retracted works ("retracted in 2010") or replace them with what supersedes them, renumber in order of first citation if the style is numeric.
7. **Fix status with facts, not hedges.** A status correction adds a name, a date, a scope or the point where an analogy breaks (`status-and-controversy.md`). "May", "could" and "it is possible that" are not corrections.
8. **Move caveats to their claims.** A limitation in the closing section that qualifies a claim in the body goes next to that claim; the closing section keeps only the limitations of the work as a whole.
9. **Show disputes as disputes.** A `disputed` claim becomes a sentence that names the positions, briefly, in the author's voice.
10. **Clean the voice last, and lightly.** After the content is right, remove the AI habits the review found, in the light regime for academic prose: precision beats naturalness, field terms stay, hedges that carry information stay, citations and numbers do not move. With Humanize-Text installed, follow its method in mode C (audit) or the technical regime, and run `scan.py --regress original.md revised.md` (the gate runs it too): the corrected version must not add tells. Never remove provenance marks or AI-use disclosures, and never make a text "pass" a detector: that is not what this step is for.
11. **The author's language and variant.** Write in the language and variant of the original (pt-BR stays pt-BR, en-GB stays en-GB), whatever the language of the report.

## Checks before delivery
- `review.py facts review/<tag>/original.md review/<tag>/revised.md`: every added item is in `changes.md` or a source note.
- `review.py gate <tag>`: with `revised.md` present it also checks that `changes.md` covers every problem row, that sentences judged `false` or `source-not-found` are gone, that no number or DOI entered without a trace, that no new AI tells were added (Humanize-Text installed), and that there is no residue.
- Read the corrected version once, start to end, as a reader. A patched text can have seams: a pronoun pointing to a cut sentence, a "therefore" after a claim that was weakened, a renumbered citation that no longer matches.
