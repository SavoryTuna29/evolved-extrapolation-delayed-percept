*Note added after red-team review 2: the reading below was written before we knew that the static-field delay is
inert in this simulator and that the type map has no spatial correlation. It is superseded by the dated corrections
C1-C3 in `b1b_deviations.md` and by paper 5 §5c. The table of numbers is unaffected.*

# Addendum B results: fixed-s controls for paper 5 (scored 20:59 PIT clock, 2026-12-02)

Frozen at bf5f268 (commit 20:14:04); all 9 hashes re-checked OK before scoring. 40 runs, 0 failed, 0 extinct:
16 on PIT (amd-3, 20:14:19-~20:40), 24 on nucbox/laptop (amd-1/amd-2, 20:14:21-20:55:52). Two pool jobs ran at the
freeze commit and 22 at the later commit 83f50c6; j2b5.py, sim2_b5.py, sim2.py and b1_score.py are identical at
both (git diff empty). Scorer: `python b1b_score.py` unchanged -> runs/b1b_score.json.

| ID | Contrast (illness, paired over 10 seeds) | Result [95% CI], seeds > 0 | Verdict |
|---|---|---|---|
| **B-1 (primary)** | sd4s − sd4s_f0 > 0 | +0.0786 [0.0735, 0.0841], 10/10 | **HIT** |
| B-2 | sd4s_f0 − sd0s > 0 | −0.0014 [−0.0043, +0.0014], 3/10 | miss |
| B-3 | sd2s − sd2s_f0 > 0 | +0.0437 [0.0395, 0.0480], 10/10 | HIT |
| B-4 | sd2v_fv − sd2v_f0 within ±0.01 | −0.0024 [−0.0044, −0.0003] | HIT |
| B-5 | sd4v_f0 − sd2v_fv > 0 | +0.0046 [0.0034, 0.0059], 10/10 | HIT |
| B-6 | sd2v − sd2v_fv > 0 | +0.0033 [0.0013, 0.0055], 9/10 | HIT |
| X-1 (exploratory) | sd4s_f0 − sd4v_fv | −0.0119 [−0.0150, −0.0084], 0/10 | — |

Illness means: sd0s 0.148, sd4s_f0 0.147, sd4s 0.226, sd2s_f0 0.147, sd2s 0.191, sd2v_f0 0.296, sd2v_fv 0.294,
sd2v 0.297, sd4v_f0 0.298, sd4v_fv 0.159.

## Reading (by the registered reading rules)
- **B-1 HIT with B-2 ≈ 0: the static-field excess is spread load, not staleness.** A 4-step-stale percept of a static
  field costs nothing (s fixed at 0: 0.147, the no-delay level 0.148). The evolvable s, spread around a correct mean
  of about 0, costs 0.079. At k = 2 the same load is 0.044 (B-3). This confirms the paper 5 §4.2 hypothesis that a
  population spread around a correct mean pays a large illness cost.
- **The k = 2 plateau holds (B-4), but its cost is not half of k = 4's.** Fixed s = 0 and s = 0.25 at k = 2 with drift
  cost the same (0.296 and 0.294) and nearly as much as k = 4 with s = 0 (0.298; B-5 is significant but only 0.005).
  So the geometric argument in paper 5 §4.3 (mean percept error 0.5 cell, so about half the cost) is wrong in its
  size: half-time misreading by one cell costs almost as much as always misreading by one cell. *Hypothesis:* what
  matters is whether the percept is wrong often, not by how much. Spread adds little at k = 2 under drift (B-6,
  +0.003), because the plateau is already at nearly the full cost.
- X-1: a stale static field (0.147) is slightly less costly than an exactly compensated drifting field (0.159).
