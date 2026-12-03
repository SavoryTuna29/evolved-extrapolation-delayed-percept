# Batch 1 addendum A: k = 8 sensory delay on 100 new seeds. PRE-REGISTRATION (dated 2026-12-02)
Lead 12-02: "a pre-registered addendum (dated, separate file, frozen + hashed) adding seeds at k8 (enough to resolve
SD-1 either way) on AMD, nucbox+laptop. SD-1 stays a frozen MISS in the paper regardless; the addendum is reported
as an addendum."

Parent: designs/b1_batch1.md (FROZEN b7d62fb); deviations in designs/b1_deviations.md.
Code: the frozen batch 1 code (sim2.py, j2live.py) unchanged. Queue: b1a_queue.py. Scorer: b1a_score.py (reuses
b1_score.load; readouts through readout_guard.require). Hashes: designs/b1a_k8_addendum.sha256.

## 1. Why
SD-1 required end_s > 0.1 with CI lower bound > 0.05 at BOTH k = 4 and k = 8 with drift. On 10 seeds:
- k4 passed easily: sd4v 0.264 [0.242, 0.294], SD 0.045.
- k8 did not: sd8v 0.184 [−0.06, 0.42], SD 0.41, seed values −0.51 … +0.76.
- The static k8 arm is just as spread out: sd8s 0.105, SD 0.30.

So at k = 8 the locus is weakly selected, or drifts, and 10 seeds cannot tell which.

## 2. Design
- Arms: sd8v (delay 8, field drift 0.25 cells per step) and sd8s (delay 8, static field), exactly as frozen.
  - Same genome, mask, founders, 100 generations, 40,000 steps, 1 world per process.
- Tags: 100 NEW tags _b1a000.._b1a099. The seed comes from the tag, so these are new worlds. The same tag is the same
  world in both arms (paired).
- Hosts: nucbox + laptop. These are one determinism class for j2live (torch); this was re-verified in batch 1 by the
  byte-identical regression.
- Runs: 200 at about 3–4 min each, about 2 h of wall time.
- **Sizing.**
  - With SD 0.41, n = 100 gives a 95% CI half-width of about 0.08.
  - A true mean of 0.18 or more resolves positive, and a true mean of 0.02 or less resolves negative.
  - Between those it can stay unresolved. That band is stated in advance and is not a reason for more seeds.

## 3. Predictions (new seeds only; bootstrap 95% CI, B = 10000, seed 12345)
**A-1 (SD-1's k = 8 criterion, re-tested on independent seeds):**

| Outcome | Rule | Probability |
|---|---|---|
| RESOLVED POSITIVE | mean end_s(sd8v) > 0.1 AND CI lower bound > 0.05 | 0.45 |
| RESOLVED NEGATIVE | CI upper bound < 0.1 | 0.25 |
| UNRESOLVED | anything else | 0.30 |

**A-2 (selection vs drift at k = 8):** end_s(sd8v) − end_s(sd8s) paired > 0 with CI lower bound > 0.
Probability 0.45.
- A-1 POSITIVE with A-2 HIT: the k = 8 shift is selected by the moving field.
- A-1 POSITIVE with A-2 MISS: a positive mean that the static control matches. This reads as founder drift,
  not as prediction.

**Descriptive (no prediction):** SD of end_s in each arm; the share of seeds with end_s in [0.15, 0.35]; the
number of extinct runs.

**Secondary (not a test):** the same summaries pooled over the 10 original and 100 new seeds.

## 4. Reporting rules
- SD-1 is reported as the frozen MISS in every write-up. This addendum is reported separately as "pre-registered
  addendum, 100 new seeds", with all three A-1 outcomes possible.
- Paper 5's headline stays SD-6/SD-7 (lead 12-02). This addendum does not change it.
- If any end_s is missing, the scorer stops (readout guard v2; no undefined state is registered here).
- Extinct runs are dropped from a cell and counted, as in b1_score.

## 5. Gates
- The scorer was run on a synthetic root (batch 1 runs copied under the new tag names) to check the code path.
  That is not data, and it was deleted.
- No _b1a output exists at freeze.
- Code: batch 1 frozen commit, unchanged. Determinism class: AMD.
