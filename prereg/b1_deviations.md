# Batch 1: deviations from the frozen prereg (b1_batch1.md, frozen b7d62fb)

Dated notes, written after the scored runs. The frozen files (b1_batch1.md, b1_score.py, the code and the queue
script, hashed in b1_batch1.sha256) are not edited. Rulings from the research lead, 12-02.

## D1 (12-02, 3 pm): MS2 scored on a missing readout
**What happened.** MS2 needs `ill` for the arms g0dM, g0dM_av{15,30,45,60} and g4dM. j2live.py only writes the ill
column for arms with the X flag, and those six arms do not have it. b1_score.py therefore read no ill values: every
MS2 ill cell is NaN (n = 0). The matched p fell to av15 only because `min` over NaN distances returns the first
element.

**Frozen result: INVALID.** MS2-0 (scored miss) and MS2-1 (scored HIT) are both invalid. They are reported as
"frozen scorer: NaN / invalid" and never as a confirmatory result. MS2-2 does not use ill; its frozen HIT stands
(Spearman of dlog(eta*H) over p < 0).

**Post-hoc, exploratory (`b1_ms2_posthoc.py`, runs/b1_ms2_posthoc.json).** These runs wrote diag.csv, which has a
windowed `ill_rate` (illness onsets per agent-step in sampled windows). It is a different estimator from the log ill
column. For example, on sd0v_b1s0 the last log ill is 0.157 and the last diag windows are 0.130 to 0.139, so absolute
values are not comparable to SD/RS ill. Within MS2 every arm uses the same estimator: the mean ill_rate over windows
with t0 >= half the last t1, matched by the same rule as written.
- Illness falls strictly over p: g0dM 0.152, av15 0.141, av30 0.125, av45 0.108, av60 0.095 (MS2-0 holds).
- g4dM ill is 0.115, so the matched p is 45.
- dlog(eta*H): av45 is 0.311 and g4dM is 0.026. The gap is +0.285, unpaired 95% CI [0.239, 0.327], above the
  registered +0.15. That is MS2-1's rule, met post hoc.
- **Label in every write-up:** "post-hoc exploratory hit (readout recovered from diag.csv after the frozen scorer
  returned NaN)". It needs a fresh preregistered replication before it can carry a claim.

**Fix for future designs.**
- `score_guard.py`: every scorer calls `require(...)` for each readout a prediction uses, and stops with an error if
  any finished, non-extinct run lacks it.
- Before freezing, the gate runs the scorer on a smoke run of every arm.
- Arms that need ill set X=True.

## Reporting rulings (lead, 12-02)
- SD-1 and RS-1 are MISSES in every write-up.
- SD headline: SD-6/SD-7. Evolvable extrapolation removes the whole illness cost of the delay: fixed s = 0 gives
  0.298, s = 0.25 gives 0.159, and no delay gives 0.160. The evolved s at k = 4 (0.264) matches the field speed
  (SD-2). k = 8 is called underpowered (CI [-0.06, 0.42]).
- RS: this design replays only the reward-learning (RW) update. It is a narrow test of "sleep" and is not
  generalised beyond replay of that one update.

## Note added 2026-12-02 (paper 5, after red-team review 1, m5)
The ruling above that "evolvable extrapolation removes the whole illness cost of the delay" describes the FIXED
s = v arm (sd4v_fv), not the evolved arm. The evolved k = 4 population closes about a third of the gap (exploratory,
post hoc; paper 5 section 4.2). The paper does not use the original wording.
