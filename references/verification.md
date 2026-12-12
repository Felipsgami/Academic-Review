# Verifying claims (step 3)

Every row of `claims.md` gets a verdict and the evidence for it. Work central rows first (`*`), then the rest in order. At `light`, only central rows and the kinds listed in SKILL.md are required; the others may stay `?`, and the report says they were not checked.

## The order of work for one claim
1. **Read the claim in its paragraph.** What exactly is asserted: about whom, how much, since when, how certain? Write that down in the Note if the sentence is ambiguous.
2. **If it cites a source, go to that source first.** The question is not "is this true?" but "does this source say this?". The answer goes in the row (and in *Supports* for the reference).
3. **Then ask whether it is true.** A claim can be faithfully cited and still wrong (the source is outdated, retracted, an outlier, contradicted by a later review). Check the current state of the evidence for central claims at every level, and for every claim at `deep`.
4. **If it cites nothing, find the best source you can.** Primary over secondary, recent review over single study, the original over the press release.
5. **Write the verdict and the evidence.** One verdict from the vocabulary; evidence as `s03`, `R4`, a DOI or a URL; a Note when the verdict needs a reason a reader could not guess.

## Neutral questions (the rule that stops sycophancy)
The search query never contains the answer the text gives. A question with the answer built in finds the pages that repeat it, which is how errors circulate.

| Claim in the text | Contaminated query | Neutral query |
|---|---|---|
| "The brain has 100 billion neurons" | "100 billion neurons brain" | "how many neurons in the adult human brain, counting method" |
| "Mozart raises IQ" | "Mozart effect IQ increase study" | "effect of listening to music on spatial or IQ test scores, meta-analysis" |
| "Hegel's thesis-antithesis-synthesis" | "Hegel thesis antithesis synthesis" | "origin of the triad thesis antithesis synthesis, who used the terms" |

When you hand a claim to a helper (a sub-agent, Rigorous-Research's researchers in its `cross-check` profile), the helper gets the neutral question and **never the text under review**. A helper who has read the text tends to confirm it.

## Numbers: the five-tuple
A number is checked as five things, and any of them can be the error: **value · unit · scope** (who or what was measured) **· period** (when) **· source**. "Unemployment fell to 6%" can have the right value and the wrong country, the wrong year or the wrong definition. Rounding is not an error unless it changes the meaning; a ratio reported as a percentage point change is.

Common number errors to test on purpose:
- an old estimate presented as current (the source updated it);
- relative risk reported as absolute ("doubles the risk" from 1 in 10,000 to 2 in 10,000);
- a subgroup result reported as the overall result;
- an interval reduced to its upper bound;
- a figure from a press release that differs from the paper;
- unit or order-of-magnitude slips (million and billion; per cent and per mille; the long and short billion in older European texts).

## Quotations
A quotation is checked word for word against the source, with its location. Report: words changed, words cut without an ellipsis, a quotation that is really a paraphrase, a quotation given to the wrong person or to a more famous person (the quote sites that attribute everything to Einstein are leads, never evidence; look for the first appearance in print). An interview quote is checked with the question that was asked: an answer cut from its question can say the opposite.

## Authorship, dates and firsts
- **Who said it first.** "X coined the term", "X discovered", "the first study to" are claims about the whole literature: the evidence is the earliest occurrence you found, and the Note says where you searched.
- **Negative claims** ("no study has shown", "never replicated") need a search scope in the Note: databases, terms, languages, date. Without it they are `unverifiable` at best.
- **Dates.** Original publication against the edition cited; online-first against print; the date of a law's passage against its entry into force.

## Source notes
Save what you read to `sources/sNN-<short>.md`. The frontmatter uses the fields of Rigorous-Research's source notes, so a note can move between the two skills (and into its vault); `ref` is this skill's addition:

```markdown
---
id: s01
ref: R1                # the reference row it belongs to, if any
title: Equal numbers of neuronal and nonneuronal cells make the human brain an isometrically scaled-up primate brain
author: Azevedo, F. A. C.; ...; Herculano-Houzel, S.
year: 2009
venue: Journal of Comparative Neurology, 513(5), 532-541
doi: 10.1002/cne.21974
url:
language: en
access: abstract       # full-text · full-text-oa · abstract · indirect (someone else's description; say whose in the body)
editorial-state: published   # published · preprint · corrected <date, DOI> · retracted
accessed: 2026-12-09
---
> "…" (Abstract)

What it says about the claims: X01 (the count is 86.1 ± 8.1 billion neurons, in adult male brains)...
```

A note quotes; it does not summarise from memory. If you could not open the source, there is no note, and the claim's evidence is what you could open (or the verdict is `unverifiable`).

## Verdicts, with the line between neighbours
| Verdict | Use when | Not when |
|---|---|---|
| `confirmed` | the evidence supports the sentence as written, with its certainty | it supports a weaker version (that is `caveat-lost` or `status-promoted`) |
| `caveat-lost` | the source says it with a qualification the sentence dropped (sample, conditions, "in mice", "preliminary") | the qualification does not change the meaning |
| `status-promoted` | an analogy became a definition, a hypothesis a fact, a minority reading the consensus, a correlation a cause | the source itself overstates (then `confirmed`, and say in the Note the source overstates) |
| `disputed` | qualified sources disagree and the text presents one side as settled | one side is fringe; a dispute among experts is not the same as a contrarian existing |
| `number-differs` | any element of the five-tuple differs in a way that changes meaning | rounding |
| `wrong-attribution` | the idea, quote or finding belongs to someone else, or to another year or work | the right author with a typo in the year (that is a bibliography finding) |
| `source-does-not-say` | the cited source exists and does not support the sentence | the source supports part of it (`caveat-lost`, or split the row) |
| `source-not-found` | the cited work does not exist as cited, or its DOI points elsewhere and no matching work exists | the work exists with different metadata (bibliography finding, and judge the claim on the real work) |
| `outdated` | the source was retracted or corrected on this point, or superseded by stronger evidence the text should have known | the newer evidence is itself contested (`disputed`) |
| `false` | the best evidence settles that it is wrong | the evidence is mixed |
| `unverifiable` | you searched and could not settle it; the Note says where (databases, terms, languages, date) | you did not search |

When two verdicts fit, use the one that tells the author what to fix. A retracted study misreported is `outdated` (the larger problem) with the misreport in the Note.
