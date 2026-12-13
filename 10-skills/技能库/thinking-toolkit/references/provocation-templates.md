# provocation-templates

Companion to `technique-provocation.md`. Five operations, each with fill-in templates and one worked line.

A provocation is not a proposal. It is a statement deliberately built to be **wrong in an interesting direction**. If a reader's first reaction is "that's obviously false", the provocation is doing its job. If the reaction is "that's reasonable", you have written a recommendation and mislabelled it.

Every template below produces a statement, not a question. That matters: questions invite the answer you already know, statements force a defence or a demolition.

---

## 1 · Escape

*Name an assumption everyone treats as a law, then write the world where it does not hold.*

**Template.** `We assume ______ must be ______. Provocation: it is not, and instead ______.`

**Worked line.** *"We assume a user must be identified before they can act. Provocation: identity arrives after the action, attached retroactively, and most actions never need one."*

**Bite test.** Did the assumption you escaped actually constrain the design, or was it decoration? Escaping a constraint nobody was obeying produces nothing.

**Common failure.** Escaping an assumption that is a physical or legal fact. "We assume money must be conserved" is not an assumption, it is a boundary.

---

## 2 · Reversal

*Swap the direction of an action, a dependency, or a flow of value.*

**Template.** `Normally ______ goes from ______ to ______. Provocation: it runs ______ to ______, and the consequence is ______.`

**Worked line.** *"Normally the server asks the client what it needs. Provocation: the client publishes what it has, and the server subscribes. The consequence: the server can no longer control load shape, only load ceiling."*

**Bite test.** Name the *new* failure mode created by the reversal. A reversal with no cost is just the original design described backwards.

**Common failure.** Reversing something symmetric, where the reversal is the same system. Check whether swapping actually changes the causal path.

---

## 3 · Exaggeration

*Scale one parameter until the design's hidden assumptions snap.*

**Template.** `Provocation: ______ becomes ______× larger/smaller/faster/slower than today. The first thing that breaks is ______, because ______.`

**Worked line.** *"Provocation: the number of tenants goes from 40 to 40,000. The first thing that breaks is not the database — it's the weekly human review of exceptions, which becomes a full-time team of eleven."*

**Bite test.** Did you name the *first* thing to break, with a mechanism? "Everything breaks" is a shrug.

**Common failure.** Exaggerating a parameter the system has already been stress-tested on. Pick the parameter nobody has pushed.

---

## 4 · Distortion

*Keep all the parts, change their relationship — the order, the proportion, the ownership, the timescale.*

**Template.** `Provocation: keep ______ and ______, but make ______ happen ______ instead of ______. Consequence: ______.`

**Worked line.** *"Provocation: keep the audit and the deploy, but make the audit happen after the deploy rather than before, with an automatic rollback window. Consequence: review becomes incident response with a two-hour fuse."*

**Bite test.** A distortion must preserve all components. If you removed something, you ran Eliminate, not Distortion.

**Common failure.** Distorting proportion only ("make it 20% bigger") — that's a parameter tweak, not a relationship change.

---

## 5 · Wishful thinking

*State the impossible wish plainly, then ask what would have to become true.*

**Template.** `Provocation: it would be ideal if ______ happened with no ______ at all. For that to be possible, ______ would have to be true.`

**Worked line.** *"Provocation: ideal if any engineer could deploy to production with no review at all. For that to be possible, the test suite would have to make review redundant — which means every incident class in the last two years would need a test that would have caught it."*

**Bite test.** The second clause is the payload. The wish is bait; the condition is the finding. A wish with no condition is daydreaming.

**Common failure.** Writing the wish as a goal ("it would be ideal to be faster") instead of an impossibility that names what it removes.

---

## Harvesting rules

After generating five to eight provocations:

1. **Keep the ones that produced a mechanism, not the ones that produced a laugh.** Humour is a signal of surprise, not of value.
2. **Mark abandoned provocations explicitly.** "Provocation 3 produced nothing usable — the constraint it escaped was legal, not conventional." Recording the dead end is what makes the batch trustworthy.
3. **Convert at most two into proposals.** A provocation is a probe. Turning all of them into recommendations is how a provocation session quietly becomes a bad design review.
4. **For each survivor, name the first thing that would have to change.** If you cannot name it, the provocation has not yet been connected to reality.

A batch where every provocation produced a usable idea is a batch that was not provocative enough.
