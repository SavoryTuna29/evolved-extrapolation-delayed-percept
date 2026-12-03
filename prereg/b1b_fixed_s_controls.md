# Batch 1 addendum B: fixed-s controls for paper 5. PRE-REGISTRATION (written 2026-12-02 from 20:13 PIT clock;
freeze time = the git commit that adds designs/b1b_fixed_s_controls.sha256)

Lead request 12-02 (after paper 5 red-team review 1, M3 and M5): add the two controls the reviewer asked for.
Pre-registered after the main study, the k = 8 addendum and the review were known. Reported in paper 5 as a
separate addendum; it changes no frozen verdict of the main study or of addendum A.

## Questions
1. **Spread load vs staleness (M5).** In a static field at k = 4 with evolvable s (sd4s), mean s is about 0, yet
   illness is 0.077 above no delay (sd0s) and 0.067 above the drifting s = v arm. Is that the cost of a stale percept
   itself, or the load of a spread-out evolvable s (within-population SD 0.20)? A static k = 4 arm with s FIXED at 0
   (sd4s_f0) separates the two. Same at k = 2 (sd2s_f0).
2. **The k = 2 plateau (M3).** With discrete drift (one cell per 4 steps) and k = 2, the mean percept error is 0.5
   cells for every s in [0, 0.5]. Fixed s = 0 and s = 0.25 at k = 2 with drift (sd2v_f0, sd2v_fv) should then cost the
   same, and less than k = 4 with s = 0 (1 cell of error). If evolved sd2v is worse than fixed sd2v_fv, the extra
   is spread load.

## Simulator and arms
`j2b5.py` (= frozen j2live.py + arms; imports sim2_b5.py, which equals sim2.py with the b5 replay window unset).
For these arms j2b5 reproduces j2live byte for byte (checked on sd4v_fv, 2 generations, log.csv and diag.csv). The
new arms are defined exactly like the main study's fixed-s arms (s gene not mutated; founders S0):

| Arm | k | Field | s |
|---|---|---|---|
| sd4s_f0 | 4 | static | fixed 0 |
| sd2s_f0 | 2 | static | fixed 0 |
| sd2v_f0 | 2 | drift (1 cell / 4 steps) | fixed 0 |
| sd2v_fv | 2 | drift | fixed 0.25 |

Seeds: the main study's tags _b1s0.._b1s9 (paired with its existing runs: same tag = same world and map draws).
Same args as batch 1 (`--gens 100 --steps 40000 --worlds 1 --cost-h 1 --diag 1 --no-end-dump 1`). 40 runs.
Comparison arms (existing, batch 1, amd-1/amd-2): sd0s, sd4s, sd2s, sd2v, sd4v_f0, sd4v_fv.

## Host
The j2live AMD determinism class: nucbox (amd-1), laptop (amd-2) via remote_pool, and PIT (amd-3) via pit_run.sh
(pit_reserve, 6 GB floor, cap 3 while games run). PIT byte-matched amd-1 and amd-2 on 3 k = 8 jobs (12-02).

## Predictions (frozen). Readout ill = illness onsets per agent-step, mean over the second half (batch 1 loader).
Paired bootstrap over the 10 tags, B 10000, seed 12345. HIT = mean > 0 and CI lower bound > 0 unless stated.
| ID | Contrast | Meaning | Prior |
|---|---|---|---|
| **B-1 (primary)** | ill(sd4s) − ill(sd4s_f0) > 0 | an evolvable, spread-out s costs illness even when its mean is right (spread load) | 0.7 |
| B-2 | ill(sd4s_f0) − ill(sd0s) > 0 | a 4-step-stale percept costs illness by itself in a static field | 0.6 |
| B-3 | ill(sd2s) − ill(sd2s_f0) > 0 | spread load at k = 2 | 0.65 |
| B-4 | ill(sd2v_fv) − ill(sd2v_f0): 95% CI inside [−0.01, +0.01] | the k = 2 plateau: s = 0 and s = 0.25 cost the same | 0.45 |
| B-5 | ill(sd4v_f0) − ill(sd2v_fv) > 0 | a fixed s inside the k = 2 plateau costs less than k = 4 unshifted | 0.6 |
| B-6 | ill(sd2v) − ill(sd2v_fv) > 0 | evolved k = 2 is worse than fixed s = 0.25 (spread load under drift) | 0.6 |
| X-1 (exploratory, no verdict) | ill(sd4s_f0) − ill(sd4v_fv) | static stale vs drifting exactly-compensated | — |

Reading: B-1 HIT with B-2 small → the static k = 4 excess in paper 5 §4.2 is mainly spread load. B-1 MISS with B-2
HIT → staleness. B-4 HIT with B-5 HIT and B-6 HIT → the k = 2 cost is plateau plus spread, as hypothesised.

## Undefined and missing (readout_guard v2)
Registered undefined state: extinct run (batch 1 definition), excluded and counted. Anything else missing stops the
scorer. A contrast with fewer than 8 of 10 paired seeds is UNRESOLVED. No pilot: the arms reuse fixed-s machinery
already run in batch 1 (smoke runs of 2 generations only, for crashes).

## Scoring
`python b1b_score.py` (frozen with this file). Results in designs/b1b_RESULTS.md.
