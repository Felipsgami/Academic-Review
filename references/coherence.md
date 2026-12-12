# Coherence, reasoning and statistics (step 5)

The claims can each be right and the text still wrong: the conclusion says more than the evidence, the method cannot answer the question, two sections contradict each other, a correlation carries a causal verb. Write the findings to `temp/coherence.md` (where the intake notes already are). Coherence is judged in words in the report; problems that live in one sentence also get a verdict in `claims.md`.

## The argument
1. **Question, method, answer.** Can the method the text used answer the question it asked? A literature survey cannot establish a cause; a single case cannot establish a rate; an argument from definitions cannot establish an empirical fact.
2. **Theses against their support.** For each thesis `T`, list the rows it rests on. If the central rows fell (`false`, `source-not-found`, `outdated`), the thesis falls with them; if they were weakened (`caveat-lost`, `disputed`), the thesis must be weakened too. Give each `T` row its verdict from this.
3. **Conclusion overreach.** Compare the conclusion with the body sentence by sentence. Typical forms: a finding in one population generalised to all; a finding in the lab generalised to policy; "associated with" in the results, "leads to" in the conclusion; a limitation stated and then ignored.
4. **Internal contradiction.** The same number given twice with different values; a term defined one way and used another; a section that undoes an earlier one without saying so. The engine lists name variants and author-year mismatches in `temp/inventory.md`; the rest is found by reading.
5. **Loops and degradation.** Paragraphs that repeat (the engine lists near-duplicate sentences), sections that restate the introduction, text that drifts into lists of words with no claim: in long AI-generated reports these mark where generation degraded and where errors cluster. Read those passages with extra care.
6. **Missing counter-evidence.** Does the text deal with the strongest objection to its thesis, or only with weak ones?

## Statistical reasoning (check whenever the text reports data)
| Problem | What to look for |
|---|---|
| **Correlation as causation** | causal verbs ("causes", "leads to", "improves", "provoca", "aumenta") over observational data; no mention of confounders |
| **Relative without absolute** | "doubles the risk", "50% more", without the base rate |
| **Significance as size** | "highly significant" used as "large"; tiny effects in huge samples presented as important |
| **p-values misread** | p as the probability the hypothesis is true; "no significant difference" read as "no difference" |
| **Small or selected samples** | a dozen participants, students only, one hospital, survivors only, volunteers who chose to answer |
| **Multiple comparisons** | many outcomes tested, one reported; subgroup findings with no correction or replication |
| **Regression to the mean** | improvement after an intervention given to extreme cases, with no control group |
| **Base-rate neglect** | test accuracy reported without prevalence; "90% of X were Y" without the share of Y in the population |
| **Ecological fallacy** | country or group averages used to say something about individuals |
| **Simpson's paradox** | an aggregate trend reversed within the subgroups the text does not show |
| **Cherry-picked window** | a time series that starts or ends where the trend looks best |
| **Wrong denominator** | percentages of different totals compared; per capita against absolute |
| **Unit and scale** | axis that does not start at zero used to dramatise; million against billion; percent against percentage point |
| **Single study as settled** | one study, never replicated, presented as an established finding |

When the text gives the numbers, recompute what can be recomputed (percentages, differences, rates) and write the calculation in `temp/coherence.md`. A recomputed figure that differs is `number-differs` on its row, with the calculation as evidence.

## What not to judge here
Style, voice and whether the text sounds machine-written belong to `ai-signals.md`. Whether the argument is persuasive to you is not a finding; whether it follows from its evidence is.
