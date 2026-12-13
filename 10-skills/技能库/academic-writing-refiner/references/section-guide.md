# Section-Specific Conventions

## Abstract
- Self-contained: a reader should understand the paper's contribution without reading the body
- 150-250 words for most CS venues
- Structure: Problem → Gap → Approach → Key Result (with numbers) → Significance
- No citations, no undefined acronyms, no "In this paper we..." (just state what you did)
- Lead with the gap, not general background
- End with specific impact, not vague significance

## Introduction
- Funnel: broad context → specific gap → your contribution → results → outline
- The reader should understand what you did and why within the first page
- First sentence: grab attention with a concrete fact or problem, not "X has attracted great interest"
- Gap paragraph: cite specific prior work and say exactly what's missing
- Contribution paragraph: numbered list of 2-3 specific contributions, each with a concrete achievement
- Don't use "In this paper, we..." for every sentence

## Related Work
- Group by theme, not by paper
- Each paragraph: 3-5 related works grouped by shared approach/problem
- End each paragraph with how your work differs
- Avoid laundry-list style: "X did A. Y did B. Z did C."
- Instead: "Approaches to this problem fall into three categories. The first [1-3]... However, these share a common limitation..."
- Don't cite papers you haven't engaged with

## Methodology
- Present in logical order, not chronological order of discovery
- Define notation before using it
- Every equation needs intuition in words alongside it
- Every design choice needs justification (not just "we used X", but "we used X because Y")
- Pseudocode or algorithm blocks for novel methods
- If you have a diagram of your architecture/model, reference it early and explain it

## Experiments
- Lead with research questions or hypotheses
- Then describe setup: datasets, baselines, metrics, implementation details
- Then present results organized by research question
- Every table and figure should be self-contained with descriptive captions
- State whether results are statistically significant
- Include ablation studies showing which components matter
- Include error analysis: when does your method fail?

## Results
- Lead each paragraph with a finding, not a procedure
- "Model A outperforms baselines by 2.1 points on metric X" not "Table 1 shows the results of Model A"
- Present quantitative results with appropriate precision (significant figures)
- Reference figures/tables strategically, not redundantly
- Use active voice for your actions, passive for methods

## Discussion
- Open with the answer to the research question
- Compare with prior work specifically, not "previous studies have shown..."
- Acknowledge limitations honestly but without undermining your work
- End with forward-looking statement: implications, future directions
- Connect back to the motivation from the introduction

## Conclusion
- Summarize contributions (not the whole paper)
- One paragraph per major contribution
- Acknowledge limitations honestly
- Suggest concrete future directions (not "future work could explore this area")
- No new information, no citations
- Make the reader feel the work was worth their time
