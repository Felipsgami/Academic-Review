# Status and controversy (step 4)

A sentence can have a real source and still misstate **what kind of claim it is**. Source checking covers where a claim came from; this step covers what it is (a fact, a model, an analogy, one reading among several) and how sure anyone is. The method is the same one Rigorous-Research and Humanize-Text use (`status-check.md` in both), applied here to someone else's text. Write the findings to `temp/status.md`; problem rows get their verdict in `claims.md`.

## Three ways a claim erodes
| | What is lost | Typical sentence |
|---|---|---|
| **D1 · Status** | the kind of claim: definition, analogy, model, hypothesis | "the brain is a computer" (the source said it can be modelled as one) |
| **D2 · Provenance** | who holds it, where it was first said | a scheme credited to a famous name who never wrote it |
| **D3 · Uncertainty** | the margin, and whether the field agrees | an interval turned into a point; a live dispute turned into "science says" |

A flawless citation only covers D2. D1 and D3 are found by reading the source next to the sentence.

## Five questions for every central claim
1. **Being or process?** Does the sentence say *is / consists of / means* where the source describes a process, a function or a model? Put the source's verb back.
2. **Is a metaphor doing the work?** Take the image out: is the claim still true? If not, the text owes the reader the point where the analogy breaks.
3. **Where is this written?** Primary text with an exact location, or a textbook summary of a summary?
4. **Who disagrees?** If there is documented disagreement and the text gives one reading as the only one, it misleads by omission.
5. **Where did this sentence come from?** A sentence that appears in many places with no locatable origin (a round number, a famous quote, "the X rule") is suspect until its first appearance is found.

## The sweeps in `temp/inventory.md`
The engine lists candidates; each needs a decision.
- **Copula with a metaphor noun** ("is a machine", "is literally a computer", "é um mapa"): identity, or function? If the source says function, the row is `status-promoted`.
- **Agency** ("the gene wants", "the algorithm decides", "evolution chose"): licensed shorthand in the field, or a claim about intention? Shorthand that a lay reader will take literally is noted, not punished; shorthand that carries an argument is a finding.
- **Absolutes** ("the first", "the only", "always", "proves"): each is a claim about the whole literature or the whole population. Check the scope.
- **Named laws, effects, principles, rules, paradoxes** (pattern 3): does it exist under that name in the field, with that content? Popular names often outlive or exceed the finding ("the Mozart effect" names a short-lived spatial-task result, not a gain in children's IQ).
- **Numbered schemes** (pattern 7): "the five stages", "the three levels", "thesis, antithesis, synthesis". Does the list exist in the source credited for it, in that number and order? Lists stabilised by textbooks and credited to a founder are worth checking every time (`known-cases.md` has several).
- **Anonymous authority** ("studies show", "experts agree", "segundo a ciência"): which studies? If the text names none, the claim is checked like an uncited one, and the vague attribution itself is a finding.
- **Caveats concentrated at the end**: the body asserts what the closing section qualifies. Every central claim that a closing caveat touches is at least `caveat-lost` where it is first stated.

## Mapping a controversy
For each central claim and each thesis, decide whether there is a live disagreement among qualified sources. If there is, write in `temp/status.md`:

```
### X07 · deliberate practice and expertise
Positions: (a) practice is the main determinant (Ericsson, Krampe and Tesch-Römer 1993; Ericsson and Pool 2016) · (b) practice explains a minority of variance, other factors matter (Macnamara et al. 2014, meta-analysis; Hambrick et al. 2014)
Where they differ: definition of deliberate practice; which studies count; domain
State of play: (b) has the larger quantitative synthesis; (a) disputes which activities the meta-analysis counted as deliberate practice. No consensus that practice alone suffices.
The text: presents (a) as a law; does not mention (b)
Verdict: status-promoted (the "rule" is a popularisation, not a finding of either side)
```

Rules for the map:
- **Name the positions with their holders and works,** not "some say". Two or three positions are usual; more is a sign you are listing nuances.
- **Weigh by evidence, not by count.** One large preregistered replication can outweigh ten small studies; one meta-analysis counts as one voice when it is used as one.
- **A contrarian is not a controversy.** A position held by a single author against a large body of evidence is reported as such ("a minority position, held by..."), and the claim is not `disputed` on its account.
- **Do not settle what the field has not settled.** The verdict is `disputed`, and the correction shows both positions. Picking a side silently is the same error the text made.
- **Check the date of the dispute.** Some were settled after the text's sources were written (then the claim may be `outdated`); some reopened.

## Well-known cases
`references/known-cases.md` lists errors that recur in academic and popular texts (the 100 billion neurons, Maslow's pyramid, Hegel's triad, the 10,000 hours, the Mozart effect, the Stanford prison experiment...), each with the sources that correct it. Use it to recognise a pattern quickly, then verify in the sources as usual: the list is a lead, never evidence.

## What a good correction looks like
A status correction adds a fact; it does not add hedging. Not "in a sense, the brain is somewhat like a computer", but "the computer comparison describes some functions; it breaks where the brain stops being digital, serial and centrally clocked". Not "some scholars may disagree", but who disagrees, in what work, on what point. The same rule governs the corrected version (`rewrite.md`).
