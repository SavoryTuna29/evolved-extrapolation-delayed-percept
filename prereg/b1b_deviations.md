# Addendum B: dated corrections (2026-12-02, after red-team review 2 of paper 5)

These do not change any registered verdict (B-1..B-6 as scored by the frozen b1b_score.py).

**C1. Question 1 rested on a misdescription of the percept.** The registration asked whether the static-field excess
of the evolvable arms is "the cost of a stale percept itself, or the load of a spread-out evolvable s". With the
settings used (st_mask, fog), the plant percept is the fixed, spatially uncorrelated type-sign map with no amounts;
in a static field it never changes, so a delay with s = 0 is inert. The static k = 4 and k = 2 fixed-s arms are
byte-identical runs in all 10 seeds. Staleness could therefore never cost anything; B-2 is read as the control for
the set-up difference (evolvable vs fixed s), and B-1 as the spread load.

**C2. The k = 2 hypothesis was phrased in cells of percept error.** The type map has no spatial correlation, so a
misplaced percept reads an unrelated cell; the k = 2 arms differ in cue reliability (wrong vs blank), not in distance.

**C3. Reading by magnitude.** The registered rule "B-4 HIT with B-5 HIT and B-6 HIT → the k = 2 cost is plateau plus
spread, as hypothesised" applies formally (all three HIT). The paper also reports, labelled post hoc, that B-5 (0.005) and B-6
(0.003) are small, i.e. nearly all of the k = 2 cost is present with s fixed in the plateau and spread adds little.
The paper says "mainly spread load" for B-1/B-2, as the rule does, not "the whole excess".
