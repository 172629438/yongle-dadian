# hats-guide

Companion to `technique-six-hats.md`. What belongs in each hat, what is banned, one worked line per hat, and the leakage patterns that quietly ruin a run.

The whole method rests on one discipline: **one dimension at a time, under its own heading, never blended.** Everything below serves that.

---

## White — facts only

**In scope.** Numbers you could point to. Named sources. What was measured, when, with what instrument. Explicit gaps: "nobody has measured X" is a White-hat statement.

**Banned.** "I think", "probably", "in my experience", any adjective that carries judgement ("clean", "fragile", "promising"). A percentage without a denominator. A memory dressed as a measurement.

**Worked line.** *"Three of the eleven deployments logged p95 latency above 400 ms; the other eight never exceeded 180 ms. The three were all on the 2024 hardware, but we have no per-host breakdown to confirm the correlation."*

The last clause is the one people drop. Naming what you *can't* see is half the hat's value.

**Coverage test.** Could a stranger check every sentence against a source? If not, it is not White.

---

## Red — gut reactions

**In scope.** One line per feeling. No justification. Contradictions allowed and welcome — especially the feeling that resists the obvious answer.

**Banned.** Explanation of *why* the feeling exists (that turns it into Black or Yellow). Hedged feelings ("I'm somewhat concerned") — say the thing or drop it. Manufactured discomfort — if nothing genuinely surfaced, say so.

**Worked line.** *"Reluctant to ship this, and I can't defend the reluctance. Also relieved that it's finally a decision and not another study."*

Two feelings, opposite directions, no defence. That is a complete Red hat.

**Honesty test.** If every feeling agrees with the emerging conclusion, you are running motivated reasoning. Write the tell out loud: `Red hat is suspiciously aligned.`

---

## Black — risks and failure modes

**In scope.** A mechanism per risk — the specific path from "as designed" to "goes wrong". Trigger condition, what breaks, what the damage looks like.

**Banned.** Vibe risks ("this feels risky"), unnamed actors ("something could go wrong"), risks that are really Red feelings wearing a lab coat. Also banned: listing every imaginable risk with no severity ranking — that is coverage theatre, not analysis.

**Worked line.** *"If the retry budget is shared across tenants, one tenant's outage consumes everyone's retries within about ninety seconds, and the recovery path itself becomes the failure."*

One mechanism, one trigger, one damage shape. A reader can now attack it.

**Ranking test.** Order the Black points by "how bad if it lands × how easily it lands". If you can't order them, you haven't understood them.

---

## Yellow — benefits and best-case

**In scope.** Same discipline as Black, opposite sign. Mechanism per benefit: what improves, through what causal path, by roughly how much.

**Banned.** Enthusiasm ("this would be a big win"), benefit with no mechanism, benefits that only exist if everything else goes right and nothing addresses that dependency.

**Worked line.** *"Because the config step disappears entirely, first-run setup drops from two commands to one, which is the step where most of our support tickets originate."*

Now it's a claim someone can check against the ticket log.

**Symmetry test.** Yellow points should be as specific as Black points. If your Yellow column is shorter and vaguer, you're doing risk analysis and calling it a review.

---

## Green — alternatives and modifications

**In scope.** Minimum three options. At least one must **abandon the premise** rather than tune it — not "same thing, cheaper" but "different thing entirely".

**Banned.** Variations dressed as alternatives ("option A with a different colour"). More options with no distinguishing axis — say what makes each *different in kind*. Solutions that smuggle in a Black-hat objection you already raised.

**Worked line.** *"A: run it as designed. B: run it for one tenant only, as a controlled experiment. C: don't decide at all — build the measurement first and revisit when the data lands. D: abandon the product decision and change the constraint that created it."*

Four options, four different kinds. C and D are the ones people skip.

**Premise test.** Which option would still exist if the original question were wrong? If none, you only have three variations.

---

## Blue — synthesis

**In scope.** What the five hats disagreed about. Which piece of missing information would flip the answer. A recommendation with a **stated confidence level**. The strongest unresolved tension, in plain words.

**Banned.** New material. A fact appearing for the first time in Blue means an earlier hat was run lazily — go back and re-run it. False consensus. Confidence without a number or a stated condition.

**Worked line.** *"White says the sample is too small to separate hardware from workload; Black and Yellow both depend on which it is. Recommendation: option B, confidence low-to-medium, flipping to A if the per-host breakdown shows latency tracking hardware age. The unresolved tension is that the cheapest path (A) is also the one that damages trust if it fails publicly."*

**Discipline test.** Every sentence in Blue should point backwards at a hat. Nothing should point outward at new evidence.

---

## Leakage patterns between neighbouring hats

The pairs most likely to blur, and how to catch it:

| Leak | Looks like | Fix |
|---|---|---|
| **White ← Black** | "The system has no rate limit" stated as fact rather than as a risk mechanism | Is this measured or inferred? If inferred, it belongs in Black with a trigger. |
| **Red ← Black** | "I'm worried the queue is unbounded" | The worry is Red; the unbounded queue is Black. Split into two lines. |
| **Yellow ← Green** | "We could add caching, which would cut latency" | Benefit belongs in Yellow, the option belongs in Green. Green states the option; Yellow prices it. |
| **Green ← Black** | "Option B, as long as we fix the retry budget" | That's a Black objection in an option's clothing. Options stand alone; constraints go in Black. |
| **Blue ← everything** | A synthesised paragraph that introduces a consideration nobody raised | Blue may only recombine. Send it back to the hat it belongs to. |

---

## Pre-flight checklist

Before you deliver six hats, confirm:

- [ ] Each hat has its own heading and nothing from another hat leaked in
- [ ] White names at least one thing nobody has measured
- [ ] Red contains at least one feeling that contradicts the emerging answer, or the tell is written out
- [ ] Black points are ranked and each carries a mechanism
- [ ] Yellow is as specific as Black (mechanism, not enthusiasm)
- [ ] Green has ≥3 options and ≥1 abandons the premise
- [ ] Blue adds no new material and states a confidence level
- [ ] The strongest unresolved tension is named, not smoothed

A run that passes eight of nine is usually a run that smoothed something. Find which one.
