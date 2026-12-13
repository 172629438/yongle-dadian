# Trigger Routing Smoke Result

Date: 2026-08-30

## Setup

A routing evaluator read only the current `SKILL.md` frontmatter name and description, then classified all 20 queries in `trigger-evals.json`.

The set contains 10 positive research tasks and 10 near-miss negatives covering translation, simple web facts, citation formatting, data analysis, ungrounded writing, connector troubleshooting, bibliography conversion, isolated PDF-table extraction, and prose polishing.

HanaAgent-specific positives include visible-paper verification, uploaded full-text verification, state resumption, and reopening a source remembered from a prior session.

## Result

- Passed: **20/20**
- False positives: **0**
- False negatives: **0**

## Interpretation limit

This is a single-pass model simulation using clearly labeled positive and negative cases. It is not a measurement of the production HanaAgent router and should not be reported as a general 100% trigger accuracy. Future boundary tests should include ambiguous middle cases such as summarizing one visible paper, finding a few references without synthesis, or asking for a concept definition that may or may not expand into research.
