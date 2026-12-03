# Batch 16: does lower mutation on s shrink paper 5's spread load? PRE-REGISTRATION
(written from 02:35:36 PIT clock, 2026-12-03; freeze time = the git commit that adds designs/b16_spread_mutation.sha256)

Lead's queue item 3. Paper 5 (k 4, drift):
- the evolved mean s is calibrated (0.264) but individuals spread around it (within-population SD 0.26);
- populations with more spread recover less of the illness gap (r −0.94);
- B-1: spread load is real (85% of the shortfall).
The spread comes from mutation (SD 0.1 per birth on s). If spread load is mutation load, lowering that SD should shrink
both the spread and the illness shortfall.

**Design choice (stated before running).** All evolvable arms start from calibrated founders (s = 0.25). From
founders 0 (paper 5), an arm with SD 0.01 could not move the mean to 0.25 within 100 generations, which would
confound "less spread" with "mean still lagging". So the question here is the equilibrium spread around a
calibrated mean.

**Disclosure.** A 1200-step smoke run (one seed, tag _smk) showed s_sd 0.23 (m10) vs 0.025 (m01), and illness 0.258
vs 0.203 (fv 0.194). It was used for the manipulation check and a scorer load test. The priors below were written
after it.

## G25
Not a new idea: a mechanism test inside paper 5 (mutation–selection balance; Lande 1975 style mutation load on a
quantitative trait).

## Launcher and arms
j2b8.py = j2b7.py (frozen in batch 10b) + cfg_guard.install (strict config) + three arms. Everything else is sd4v
(k 4, drift +1 cell / 4 steps).
- sd4v_s25m10 / sd4v_s25m03 / sd4v_s25m01: s evolvable, founders 0.25, mutation SD on s 0.1 / 0.03 / 0.01.
- sd4v_fv (s fixed 0.25) and sd4v_f0 (s fixed 0): paper 5's controls.

Verified before freezing: j2b8 sd4v_fv is byte-identical to j2b7 (1200 steps); m10 ≠ m01 ≠ fv; config mut_mask
records each arm's SD on s.

## Runs
- 10 seeds (_b16s0.._b16s9) × 5 arms = 50 runs, 40000 steps / 100 generations, as paper 5.
- **Host:** PIT (amd-3), pinned (runs/b16_queue_pit.json). If moved to nucbox (same verified j2 class), a nucbox
  job is re-run on PIT and byte-compared before scoring.

## Predictions (scorer b16_score.py; paired bootstrap over seeds, B 10000, seed 12345)
| ID | Contrast | Meaning | Prior |
|---|---|---|---|
| **P-1 (primary)** | s_sd_late: m10 − m01 > 0 | spread shrinks with mutation SD | 0.95 |
| **P-2 (primary)** | ill: m10 − m01 > 0 | the illness shortfall shrinks too (spread load is mutation load) | 0.75 |
| P-3 | s_sd_late: m03 − m01 > 0 | monotonic at the low end | 0.8 |
| P-4 | end_s(m01) within 0.08 of 0.25 | the low-mutation mean stays calibrated | 0.8 |
- HIT for P-1 to P-3 = registered direction with the 95% CI excluding 0. P-4 is a test on the mean.
- Exploratory: the share of the f0 → fv illness gap closed by each evolvable arm.
- Readouts as in paper 5 (late = t ≥ t_end/2): end_s, s_sd_late, ill.
- No undefined state is registered; anything missing stops the scorer.

## Manipulation check (designs/mancheck_b16.json)
- **Smoke, before freezing** (m10, m01, fv): PASSED. Full mut_mask equal to the arm definition; sd_k 4, sd_drift 4,
  sd_gene; m10 vs m01 and m10 vs fv not identical.
- **Gate, before scoring:** the same on all 50 runs, strict. On FAIL, the failing contrast is invalid.
