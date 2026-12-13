# worked-example

One decision, seven techniques, run in sequence. This file is referenced by `technique-six-hats.md`, `technique-scamper.md`, `technique-random-stimulus.md`, `technique-provocation.md`, `technique-inversion.md`, `technique-concept-fan.md` and `technique-worst-idea.md`, so it covers all of them — including the parts that produced nothing.

The decision is real and ordinary: **"Re-upload the entire local asset tree to the remote snapshot repository tonight, or upload only what changed?"**

Watch for four things as you read: a **dead mechanism** (Black point that dissolved on inspection), an **abandoned stimulus** (random stimulus that produced no link and was dropped), a **pruned branch** (concept fan branch removed as cosmetic), and a **disqualified idea** (worst idea that turned out to be worth keeping). Those four are the parts most write-ups delete, and deleting them is what makes a method look cleaner than it is.

---

## Pass 1 · Six hats

**White — facts.**
Remote snapshot holds 17,753 files / 1,570 MB, last pushed twenty days ago. Local tree eligible for sync: 69,905 files / 12,424 MB. 8,773 files exist on both sides with different byte sizes. Of those, 8,720 are text-like; 8,620 of them (98.9%) differ by exactly their CRLF count, leaving 100 files with genuine content differences. Nobody has measured capable upload throughput on this link. Nobody has counted how many of the 52,872 local-only files are backup directories that should never be synced.

**Red — gut.**
*Reluctant to upload anything tonight — the last attempt died mid-transfer and I don't want to repeat it.* Also: *relieved that the difference turned out to be mostly line endings, because the first number I saw was 8,773 files changed.* And honestly: *wanting to do the full upload purely so the number stops being a question.*

That last feeling is uncomfortable and it is the most useful one in the hat.

**Black — risks, ranked.**
1. **A single oversized file kills the whole push.** Mechanism: the transport returns 408 above roughly 20 MB per object on this link; one 60 MB plugin asset aborts the batch and leaves a half-written ref. Happens on the first attempt with near-certainty.
2. **"What changed" is computed wrong and silently under-syncs.** Mechanism: byte-size comparison flags 8,620 unchanged files as changed and, worse, misses any edit that preserved size — an inverted number that looks like progress.
3. **Direction of truth is ambiguous.** Mechanism: if remote is treated as authoritative for any path, a local improvement made during the last twenty days gets reverted, and the revert is silent because "sync completed".
4. **The local-only count is mostly garbage.** Mechanism: 41.7% is `config-backups/`. Uploading it buries the meaningful diff and inflates the repository by an order of magnitude.

**Yellow — benefits, same discipline.**
1. **One clean push removes the twenty-day gap**, because after it the diff is small enough to hold in one comparison instead of three.
2. **A measured throughput number makes every future push planable**, because batches can be sized against a real ceiling rather than a guess.
3. **Recording exclusions turns "52,872 new files" into "N files that matter"**, because the scary number decomposes into directories with a policy each.

**Green — options.**
- **A** Full upload of everything eligible.
- **B** Upload only the 100 genuine content differences plus local-only files minus exclusions.
- **C** Push one small verifiable batch first, measure the real ceiling, then decide A or B with data.
- **D** Abandon the remote snapshot entirely and keep a local archive — the constraint being abandoned is "a remote snapshot must exist".

**Blue — synthesis.**
White and Black agree that the 8,773 figure is an artefact and the real question is the 52,872. Red says the motivation for a full push is partly emotional. Recommendation: **C, with B as the destination** — confidence **medium-high**, flipping to A only if the measured ceiling turns out to be above 200 MB per batch. Strongest unresolved tension: the cheapest path (B) requires trusting the diff computation, which is the very thing that produced the wrong 8,773 number in the first place.

Note what Blue did *not* do: it introduced no new facts. Every sentence points back at a hat.

---

## Pass 2 · Inversion — "what would make this fail with certainty?"

The decision is "upload tonight". Invert: **what design guarantees the upload is worthless even if it completes?**

Three flips, one dead:

- **Flip: make the remote authoritative for every path.** Consequence: local work from the last twenty days is reverted and the repository looks *more* complete than it is. Real, and it's exactly Black-3.
- **Flip: sync the backup directories first.** Consequence: 41.7% of the transfer is regenerable garbage, the meaningful diff is invisible in the commit list, and the next diff is even noisier. Real, and worse than Black-4 assumed.
- **Flip: record no exclusions at all.** Consequence: every future comparison reproduces tonight's 52,872 number. Real — and this is the flip that actually changed the plan.

**Dead flip:** *"invert so the upload runs from remote to local"* — this is not an inversion of the decision, it is a different task (restore). Discarded, recorded here so the next run doesn't rediscover it.

---

## Pass 3 · Concept fan — climbing above "what should we upload"

The stated problem is a method question. Climb once: **why does a remote snapshot exist at all?** Answer: so that this asset tree survives the loss of this machine, and so a second instance can absorb it.

Climb again: **what does "survive" actually require?** Answer: the parts that cannot be regenerated. Backups of backups are not survival, they are noise.

Fan at the top level — three branches:

- **B1 · Survival of irreplaceables.** Skills, experience, rules, identity, design systems. Small, high value, changes daily.
- **B2 · Reproducible environment.** Plugin installations, model catalogs, node_modules. Large, low value, regenerable from a manifest.
- **B3 · Run artefacts.** Session logs, caches, generated media. Large, medium value, retention-limited.

**Pruned branch:** a fourth branch was drafted — *"B4 · historical backups, for rollback"*. Pruned as **cosmetic**: it looks like resilience but duplicates what local `config-backups/` already provides, and pushing it makes B1 harder to see. The pruning is the finding, not the branch.

Mapping back: tonight's upload should be **B1 complete, B2 as manifest only, B3 by policy**. That is a smaller job than either A or B, and it came from climbing, not from listing.

---

## Pass 4 · SCAMPER — four operations, one empty

- **S · Substitute** the trigger: instead of "upload tonight", make it "upload whenever the accumulated B1 diff exceeds a threshold". Produced a usable idea: the schedule should be diff-driven, not calendar-driven.
- **E · Eliminate** the repository's completeness claim. If the README stopped promising "the full asset tree" and said "the irreplaceable subset", three quarters of tonight's work disappears. Kept.
- **M · Magnify** the file count 10×. First thing to break is not storage but the human ability to review a commit — which argues for many small commits over one large one.
- **R · Reverse** the ownership of the diff: let the *remote* compute what's missing and request it. Interesting, but it requires a remote-side process that does not exist. Parked.
- **C · Combine** — **empty operation.** Combining the upload with the nightly session-close hook produced nothing: the hook runs on a different cadence and would either block or be dropped. Recorded as empty rather than forced.

---

## Pass 5 · Random stimulus — three kept, one abandoned

Drawn cold from `stimulus-pools.md`, labelled by pool:

| Pool + entry | Forced link |
|---|---|
| **C · percolation threshold** | Sync completeness may be a step function: below some fraction of B1 files present, the snapshot is worthless for a second instance; above it, useful. That means the goal is "cross the threshold fast", not "maximise coverage". **Kept** — it changed the target. |
| **F · leap second** | A correction inserted so two clocks agree. The CRLF mass-difference is exactly this: a corrective adjustment that creates the appearance of change. **Kept** as a naming device for the diff report. |
| **G · tare weight** | Measure the container before the contents. Exclusion rules are the tare: compute them first, subtract, then count. **Kept.** |
| **A · coral growth** | "Weakest at the base." No usable link — the base here is the oldest files, and they are not structurally weaker. **Abandoned** after five seconds, recorded rather than forced. |

Three of four produced something. The abandoned one is not a failure; forcing it would have been.

---

## Pass 6 · Provocation — two survived, two died

- **Escape:** *"We assume a snapshot must be complete to be useful. Provocation: it is useful at 30% coverage if the 30% is the right 30%."* → Survived, and it independently reproduced the concept-fan conclusion. Two techniques landing on the same place is a confidence signal.
- **Reversal:** *"Normally the machine pushes to the repository. Provocation: the repository pulls from the machine on a schedule."* → **Dead.** It requires the same trust and the same credentials, only inverts who initiates; no mechanism changed.
- **Exaggeration:** *"Provocation: the asset tree grows 100×. The first thing to break is the diff computation, which already lies at today's size."* → Survived. Confirms that diff reliability is the load-bearing component, not transfer capacity.
- **Distortion:** *"Keep the files and the commits, but make every commit contain exactly one file."* → **Dead.** It preserves all parts but produces 8,700 commits; the distortion destroyed the reviewability it was meant to improve.

Half the provocations died. That is the correct ratio.

---

## Pass 7 · Worst idea — one that turned out worth keeping

**Worst idea:** *"A system where changing a single character requires re-uploading the entire tree, and the upload always takes four hours."*

This is genuinely terrible, and the dissection produced two mechanisms:

1. **The four hours is not the cost — the reluctance is.** A four-hour operation is one nobody starts, so it happens quarterly, so every run is a large risky run. The cycle length is the defect, not the duration.
2. **Full-tree upload makes the diff unreviewable**, because everything is new every time, so nobody checks anything.

**Disqualified, then partially reinstated:** the idea itself stays dead. But mechanism 1 generalises into a counter-intuitive rule that survived into the plan — *make the routine operation fast and boring, and never let the "big clean run" be the only path*. That is the disqualified idea contributing something without being adopted.

---

## What this run demonstrates

- **Eight techniques, one decision.** No technique was run for completeness; each was entered because the previous one stalled.
- **The useful output concentrates in three places:** concept-fan's climb (which shrank the job), percolation threshold (which changed the target from coverage to threshold), and the worst-idea mechanism (which reframed cost as cadence).
- **Everything else did its job by disagreeing.** Inversion killed a flip, SCAMPER produced one empty operation, provocation killed two of four, random stimulus abandoned one of four, concept-fan pruned a branch, worst-idea disqualified an idea that still contributed.
- **The confidence level was stated and stayed honest.** Medium-high, with the named flip condition. Not "high" because the diff computation is untrusted, which is the same defect that produced the original 8,773 number.

If a future run of these techniques produces no abandoned stimulus, no empty operation and no pruned branch, the run was too polite. The discards are the evidence that the batch was actually drawn rather than composed.
