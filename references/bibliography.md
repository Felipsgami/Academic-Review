# References and the literature (step 2)

A reference can fail at four levels, each harder to check than the one before. Report the level at which each one fails.

| Level | Question | Who checks |
|---|---|---|
| **1 · Existence** | Is there such a work? | `refs` (Crossref by DOI, or a bibliographic match without one); by hand for books, chapters, reports and web pages |
| **2 · Metadata** | Do authors, year, title, venue and DOI belong to the same work? | `refs` compares the entry with the registered record |
| **3 · Editorial state** | Was it retracted, corrected, given an expression of concern, withdrawn? | `refs` reads Crossref `updated-by`, OpenAlex `is_retracted` and the notices MEDLINE links (through Europe PMC) |
| **4 · Support** | Does it say what the sentence citing it says? | **you**, by reading it where the body leans on it |

Level 4 is the one that matters most and the one no tool does: a real paper cited for something it does not say passes every other check.

## Running the check
`review.py refs <tag>` parses the reference list, queries Crossref and OpenAlex, reconciles citations in the body with the entries, and writes `temp/references.md` (one row per entry) and `temp/references.json`. It needs the network; `--offline` reads only the cache, and the gate then fails unless you pass `--allow-offline` and say so in the report.

Read every row the engine flags:
- **DOI NOT FOUND.** Crossref does not know the DOI. Some DOIs are registered with DataCite (datasets, theses, preprints on Zenodo): open `https://doi.org/<doi>` before calling it fabricated. A DOI that resolves nowhere, for a paper whose title also cannot be found anywhere, is `source-not-found` for every claim citing it.
- **DOI points to another work.** The DOI exists but belongs to a different paper. Either the DOI is a typo (find the right one and say so) or the entry was assembled from pieces, a signature of fabrication.
- **Title, year or first author differ.** Small differences (a subtitle dropped, online year against print year) are noted, not punished. A different first author or a title with other words is a metadata error.
- **RETRACTION, CORRECTION, EXPRESSION OF CONCERN.** Open the notice. A retraction makes every claim resting on the work `outdated` at best; a correction matters only if it touches what the text uses, so read the notice and compare it with the figure the text quotes.
- **Published comments** (Note column). MEDLINE links letters, critiques and replications to the paper they discuss. They are leads for the controversy map (`status-and-controversy.md`): read them; that they exist proves nothing against the paper.
- **Preprint.** "Published as" is a registered link: cite and check the published version. "Possibly published as" is a title match: open it and compare. "No published version found" does not prove there is none. A number that changed between the two versions is a finding.
- **Not checked.** A service that did not answer is named, in the row or under the table. It is not a clean result: run `refs` again, or say so in the report.
- **Not in Crossref.** Normal for books, chapters, legal texts, reports, web pages and older journals. Check by hand: ISBN (the engine checks the check digit), the publisher's page, a library catalogue (WorldCat, the national library), the archived page (Wayback Machine) for a URL.
- **Weak match (`??`).** The engine found something similar. Never accept it unseen.
- **Same DOI on two entries, duplicate entries, process traces** ("accessed [date]", "summary obtained via web search", "unknown author", access dates of 1970-01-01): signatures of a reference list built by a tool. Each is a finding; together they are a pattern worth one sentence in the summary.
- **Citations with no entry, entries never cited.** A citation in the body with no entry is a broken claim; an entry never cited is padding. An author cited with a year that differs from the entry ("Azevedo 2007" against "Azevedo 2009") is either a typo or a second work missing from the list: decide which.

## Registered trials (`temp/trials.md`)
Written when the text cites a clinical trial or prints an NCT number. For each row compare the text, the paper and the registration, then fill **Agrees** (`yes` · `partly` · `no` · `unchecked`) and a note unless it is `yes`:
1. **Main outcome.** Is the result the text leads with a registered *primary* outcome? If it is a secondary one, or is not registered, the claim is `caveat-lost` or `status-promoted`, whatever its p-value.
2. **Time point and measure.** Registered at six weeks and reported at two is a difference to state.
3. **Participants.** Registered enrolment against the number the text gives.
4. **Dates and results.** `REGISTERED AFTER THE START`, or a finished trial with no results posted, weakens the claim and is reported as a fact, not as an accusation.
A registry entry can be edited, sometimes years later: before writing that an outcome was switched, open the record's history and read the version that was current when the trial started. A trial listed as not found may be in another registry (ISRCTN, EudraCT, ReBEC...): look there before saying that it was not registered.

## Support: reading what is cited
For each entry that the body cites, fill **Supports** in `temp/references.md`:
`yes` · `partly` (supports part of the sentence; say which part in the Note) · `no` · `not-cited` · `unchecked` (say why: paywall, not found, out of scope at this level).

How to read for support:
1. Find the cited claim in the source. Full text first: Rigorous-Research `research.py fulltext <doi>` (legal open copies only), `fetch <url>` for a page, `read <file>` for a PDF the user gave you. Without the sister skill, use the publisher's page, PubMed Central, arXiv, the author's repository.
2. Save what you read as a source note `sources/sNN-<short>.md` (format in `verification.md`), with the passage quoted and its location (page, section, table).
3. Compare the sentence with the passage: same population, same measure, same direction, same size, same certainty. The sentence may be shorter; it may not be stronger.
4. If only the abstract is available, say so in the note (`access: abstract`). An abstract can support a headline finding; it never supports a number, a subgroup result or a quotation it does not contain.

## The literature the text should have cited (deep level, and central claims at standard)
A bibliographic review is also about absence. For each thesis, run one or two neutral searches (Rigorous-Research `research.py scholar "<neutral question>"`, or Google Scholar through the browser with `gscholar`) and ask:
- **Is there a systematic review or meta-analysis** on this question that the text ignores? It outranks the single studies the text cites.
- **Is there a failed replication** or a large later study with a different result?
- **Is the most recent work missing?** A text published this year whose newest source is twelve years old needs a reason.
- **Is one side of a known dispute missing?** (`status-and-controversy.md`)
- **Are the sources independent?** Five citations to one lab, or to papers that all cite the same original, are one voice. Rigorous-Research's `independence` command measures it.

Report these as **missing literature**, with the reference you found, and only when the missing work changes what a reader should believe. A list of "you could also cite" is noise.

## Venue and type
Note, without moralising, when a central claim rests on a preprint, a conference abstract, a press release, a predatory or hijacked journal (check the journal's ISSN and site against its listing in DOAJ or the publisher), a retracted paper, or an opinion piece cited as evidence. The type of source decides what it can support, not whether it may be cited.
