# question-bank

Companion to `technique-scamper.md`. Seven operations, each with pointed questions. This is a **menu, not a form** — pull three or four per operation and answer only the ones that actually bite against your target. Unanswered questions are not a gap.

One rule before you start: an answer that could apply to any product in the category is not an answer. "We could make it faster" fails. "We could make the first screen paint before the network call returns" passes.

---

## S — Substitute

Replace a component, material, actor, or rule while keeping everything else fixed.

1. What is the one component nobody has ever questioned? Replace only that.
2. If the *user* performed this step instead of the system, what changes?
3. If the system performed this step instead of the user, what changes?
4. Substitute the delivery channel (email → in-app → CLI). What breaks first?
5. Replace the default with "no default" — force an explicit choice. Who suffers?
6. If the data source were a human typing it, which fields would disappear?
7. Substitute the unit of work: request → batch → session → project. Which becomes natural?
8. What is being substituted by convention rather than by need?

---

## C — Combine

Join two things that have never touched.

1. What adjacent step could be folded into this one so the handoff disappears?
2. Combine this with the thing users complain about right after using it.
3. Combine with a tool the user already has open. What would "no second window" require?
4. Merge two reports nobody reads into one nobody reads — then delete it. What did that teach you?
5. Combine setup and first use. Where would they fuse?
6. Combine with a failure path: what if the error message *were* the onboarding?
7. What two internal teams produce the same artefact with different names?

---

## A — Adapt

Borrow a solution from a different domain or an earlier era.

1. How would this be solved if latency were 100× worse? (Telegraph discipline.)
2. How would a hospital ward handle this queue?
3. How would a library catalogue handle these identifiers?
4. What did the pre-digital version of this workflow look like, and which of its constraints were load-bearing?
5. How does a different industry price this same uncertainty?
6. What would the version for a 10-person company look like, and what would the 10,000-person version add?
7. Which part of this already exists under a different name elsewhere in the codebase?

---

## M — Modify / Magnify / Minify

Change a parameter to an extreme and see what breaks or becomes possible.

1. Magnify the volume 100×. Which component fails first, and at what exact step?
2. Minify to one user, one record, one request. What machinery becomes absurd?
3. Magnify the time horizon to ten years. What is now obviously wrong?
4. Minify the time budget to one second. What must be precomputed?
5. Magnify the failure: if this fails completely and publicly, what did you wish you had built?
6. Change the frequency: once a decade → once a minute. What must become idempotent?
7. Modify the granularity: per-tenant → per-record. Where does the schema crack?
8. What is currently set to a round number that deserves a measured value?

---

## P — Put to other use

Find a different user, purpose, or context for the existing thing.

1. Who else has this exact problem but calls it something else?
2. What could this artefact do for someone who never asked for it?
3. If the output were free, who would repurpose it, and into what?
4. What does this become if the primary use is removed entirely?
5. Which part is a byproduct of the real goal, and what is that byproduct worth on its own?
6. Could this be a diagnostic rather than a product — read by machines instead of people?
7. What would an auditor do with this that you don't?

---

## E — Eliminate

Remove something and see whether it was needed.

1. Delete this step. Which downstream step silently absorbs it?
2. Delete the confirmation dialogue. What actually goes wrong, in what percentage of cases?
3. Delete the field. Who notices, and when?
4. Delete the feature but keep the data it produced. Is the data the real product?
5. Remove the abstraction layer. How many call sites break, honestly?
6. Eliminate the human approval. What is the worst single outcome, priced?
7. What exists only because a previous system required it?
8. If you could ship only three of these ten things, which three survive — and what does that say about the other seven?

---

## R — Reverse / Rearrange

Invert the order, the actor, or the direction.

1. Reverse the flow: start from the end state and work backwards. Where does it first become impossible?
2. Reverse the actor: the user configures the system instead of the system detecting. Which is cheaper?
3. Reverse the order of two steps that "must" happen in this sequence. Which constraint is real?
4. Reverse the default: opt-out instead of opt-in. What is the new adoption number, honestly?
5. Reverse the ownership: the consumer pays for the producer's mistakes. What changes?
6. Invert the success metric: what would you optimise if you wanted this to be used *less*?
7. Rearrange the hierarchy: if the rarely-used path were the primary path, what would the UI look like?

---

## How to use the bank without drowning

- **Pick by symptom, not by completeness.** If the target feels bloated, start at E. If it feels stale, start at A. If it feels fragile at scale, start at M.
- **Three or four per operation, maximum.** More than that and you are answering the form instead of the question.
- **Track empty operations.** An operation that produced nothing usable is a finding, not a failure — record it as empty in the worked example and move on. Forcing an answer into a dead operation is the main way SCAMPER produces noise.
- **Stop at the first idea that changes the shape of the problem.** You do not need to finish all seven.
