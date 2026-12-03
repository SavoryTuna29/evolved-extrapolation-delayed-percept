# Red-team review: "Evolving foragers with a delayed food percept …" (paper.md, draft 1, 2026-12-02)

Scope: paper.md checked against prereg/ (b1_batch1.md §1, b1a_k8_addendum.md, b1_deviations.md), the shipped
CSVs (repro/runs/j2live, 100 main + 200 addendum runs) and the simulator source (read only, never run).
Re-derivation: `rederive.py` (stdlib csv + numpy, does not import the authors' scorers; own bootstrap, seed 2026).
`reproduce_numbers.py` was run on a scratch copy of repro/ + prereg/, because it writes `numbers.json` and
`runs/*.json` into the package. Its output is byte-identical to the shipped `repro/numbers.txt`. All registered
hashes (prereg .md files, b1_score.py, b1a_score.py, readout_guard.py, sim2.py, j2live.py) match the shipped files.

## 0. Re-derivation summary (Task 1)

Every headline mean and verdict re-derives exactly. CIs differ only by Monte-Carlo noise (±0.001–0.003), because I
used a different bootstrap seed.

| Quantity | Paper / numbers.txt | Re-derived | OK |
|---|---|---|---|
| SD-1..SD-7 | MISS, HIT, MISS, HIT, MISS, HIT, HIT | same | ✓ |
| end_s sd0v / sd0s | −0.075 / 0.188 | −0.0749 / 0.1883 | ✓ |
| end_s sd2v / sd2s | 0.300 / −0.001 | 0.3004 / −0.0008 | ✓ |
| end_s sd4v | 0.264 [0.242, 0.294] | 0.2641 [0.2417, 0.2932] | ✓ |
| end_s sd4s | 0.008 | 0.0076 | ✓ |
| end_s sd8v | 0.184 [−0.06, 0.42] | 0.1840 [−0.062, 0.422] | ✓ |
| end_s sd8s | 0.105 | 0.1054 | ✓ |
| SD-5 errors (mean of per-seed abs error) | 0.26, 0.03, 0.33 | 0.2609, 0.0299, 0.3260 | ✓ |
| SD-6 | +0.139 [0.137, 0.141] | 0.1392 [0.1372, 0.1413] | ✓ |
| SD-7 | +0.138 [0.136, 0.140] | 0.1378 [0.1359, 0.1400] | ✓ |
| Recovery share | 34% (27–40%), per seed 8–44% | 0.3383 [0.267, 0.396], per seed 0.083–0.444 | ✓ |
| s_sd late: sd4v / sd0v / sd0s / sd2s / sd4s / sd2v / sd8v / sd8s | 0.26 / 0.68 / 0.71 / 0.17 / 0.20 / 0.64 / 0.59 / 0.51 | 0.2607 / 0.6823 / 0.7106 / 0.1721 / 0.2029 / 0.6400 / 0.5876 / 0.5092 | ✓ |
| A-1 sd8v (new seeds) | 0.227 [0.148, 0.307], SD 0.41, 28% | 0.2271 [0.147, 0.305], SD 0.4096, 0.28 | ✓ RESOLVED POSITIVE |
| A-2 v − s | 0.200 [0.089, 0.307] | 0.2000 [0.094, 0.308] | ✓ HIT |
| sd8s (new) | 0.027 [−0.039, 0.097], SD 0.35, 14% | 0.0271 [−0.039, 0.096], 0.3483, 0.14 | ✓ |
| Pooled sd8v (n 110) | 0.223 [0.146, 0.299] | 0.2232 [0.147, 0.299] | ✓ |
| Extinct (main / addendum) | 0 / 0 | 0 / 0 | ✓ |

The numbers in the addendum prereg's motivation section also match: sd4v SD 0.045 (0.0446) and sd8s SD 0.30 (0.2948).

**No numeric mismatch was found.** The problems below concern methods, framing and interpretation.

---

## MAJOR

**M1. Post-hoc results appear under a "pre-registered" heading and in the title.** (Title; Abstract bullets 1 and 3; §4.1; §4.2)
- The Abstract says "**Results** (pre-registered; 10 seeds per cell)". It then lists:
  - the 34% recovery share and its CI;
  - the within-population SD of s (0.26);
  - "rises … within the first quarter of the run".
- All three come from `analysis/sd_paper_extra.py`, which its own docstring describes as "written after scoring;
  NOT part of any frozen scorer". None of them appears in b1_batch1.md.
- The title's second claim ("recover only a third of the delay's cost") rests entirely on this post-hoc ratio.
- This also departs from a registered reporting rule. b1a_k8_addendum.md §4 says "Paper 5's headline stays
  SD-6/SD-7". The headline is now SD-2 plus the post-hoc recovery share. The departure is not listed as a deviation.
- *Fix:*
  - Split the Abstract into "Pre-registered" (SD-1..7, A-1/A-2) and "Exploratory (post hoc)" (recovery share,
    s spread, trajectory).
  - Put "exploratory" next to every X.* number in §4.
  - Record the headline change as a dated deviation in b1_deviations.md, or move the title's emphasis back to
    registered results. For example: "…tune an extrapolation gene to the field speed at a 4-step delay; an
    exploratory analysis suggests they recover about a third of the cost".

**M2. The k = 2 design property does not explain the SD-5 miss or the SD-3 miss.** (Abstract bullet 4; §4.3)
- The Abstract says two predictions missed, "one of them because of a design property … at k = 2 no single s is
  right". That is a logical error.
- SD-5 requires the error to fall strictly over k = 2, 4, 8. The errors are 0.261 > 0.030 < 0.326, so the
  k = 2 → 4 step **satisfies** the prediction. The miss comes only from k = 8 > k = 4.
- The addendum does not rescue SD-5. With 100 new seeds the k = 8 mean |end_s − v| is 0.315, still far above 0.030.
  This error metric mostly measures the spread across seeds, so SD-5 would miss at any sample size.
- SD-3 missed on the static k = 8 cell (0.105). k = 2 is not part of SD-3.
- *Fix:* State that SD-5 failed because the k = 8 error exceeds the k = 4 error, and SD-3 because of static k = 8.
  Present the k = 2 property as a separate observation about the k = 2 cell.

**M3. The k = 2 explanation is presented as established, does not account for the size of the k = 2 cost, and
leaves out a positive result.** (§4.3 "k = 2: a design property"; §6 bullet 3: "which explains the k = 2 result")
- The geometry is correct. I checked `sim2.py`: drift occurs at t % 4 == 0, and the history keeps hist[0] = t − k.
  Over a 2-step delay the field has moved 0 or 1 cell, each half the time.
- But the implied fitness landscape is a **flat plateau**, not "no single s is right". The percept error is
  |d − 2s| with d ∈ {0, 1} equally likely, so the mean error is 0.5 cells for every s in [0, 0.5].
- That predicts:
  - **Weak selection inside the plateau.** Only 6 of 10 seeds end inside it; per-seed end_s ranges from −0.17 to
    1.15.
  - **A drift cost about half the size of k = 4 with s = 0.** In the plateau the error is 0.5 cells on average,
    against 1 cell at k = 4 with s = 0.
- The observed sd2v illness is 0.2968, the same as sd4v_f0 (0.2981; paired difference −0.0013 [−0.0026, 0.000]).
  The geometry alone does not explain this. The wide spread of s (0.64, which puts individuals ±1.3 cells off) is a
  likelier contributor, and that is the same spread-load mechanism as in §4.2.
- The paper also does not say that sd2v's mean s is clearly positive: 0.300 [0.096, 0.535], the CI excludes 0.
  |mean − v| is 0.050 at k = 2, smaller than at k = 8 (0.066).
- *Fix:*
  - Call the explanation a hypothesis in §6.
  - Describe the plateau correctly.
  - Report sd2v's positive mean.
  - Say what continuous drift (or a k = 2 run with fixed s = 0 or 0.25) would test.

**M4. The run length is misstated, and the arms run for very different numbers of steps.** (§2 "100 generations
(40,000 steps)"; §4.1 "within the first quarter of the run")
- 40,000 is only the `--steps` cap. j2live stops when the mean generation reaches 100 (`j2live.py:450`).
- Shipped runs end at t = 4,371–12,112 steps (generation 100.0–100.18).
- Arm means differ about twofold. For example:

  | Arm | Mean steps |
  |---|---|
  | sd4v_f0 | 4,612 |
  | sd4v_fv | 9,956 |
  | sd2v | 4,680 |
  | sd0s | 11,144 |

- So the "late half" covers different absolute windows and different numbers of map redraws (st_T 150): about 15
  late-half redraws in sd4v_f0 against about 33 in sd4v_fv.
- The SD-6/SD-7 and recovery contrasts are therefore matched by generation, not by time.
- This follows the prereg's `--gens 100`, so it is not a deviation. But §2 is factually wrong, and readers need the
  timing to read "a quarter of the run" (about 1,800 steps, 25 generations).
- *Fix:* Replace "(40,000 steps)" with "(runs stop at mean generation 100: 4,400–12,100 steps; 40,000 is a cap)".
  Note that the illness contrasts compare generation-matched windows.

**M5. The static arms contradict a reading of "by construction" that the paper leaves open, and show a large
spread load that the paper does not report.** (§4.2 paragraph 2; §6 bullet 4)
- The argument for SD-6 is correct as code. In sd4v_fv the shift is dsh = 0.25 × 4 = 1.0, so floor = 1 and the
  interpolation fraction is 0. The agent reads plane(t − 4) at x − 1, which equals plane(t) apart from 4 steps of
  eating and regrowth.
- A consequence the paper should state: **SD-6 and SD-7 differ by exactly ill(sd0v) − ill(fv) = 0.0014.** They are
  near-duplicate tests. "Four of seven hit" counts the same fact twice.
- Static k = 4 with mean s ≈ 0 (sd4s, s = 0.008) has the same staleness as fv: 4 steps of eating and regrowth,
  zero displacement. Yet its illness is 0.2256 against fv's 0.1589. The paired difference is +0.067
  [0.062, 0.071]. sd4s is also +0.077 above sd0s.
- So one of two things holds:
  - the eating and regrowth residual is *not* small, in which case fv ≈ sd0v is unexplained; or
  - the within-population spread of s (SD 0.20, about 0.8 cells of misreading) costs about 0.07 illness even when
    the mean is exactly right.
- The second reading is the paper's own untested §4.2 "mechanism hypothesis", and the data already support it.
  Per seed in sd4v, recovery share and late s_sd correlate at r = −0.94. That correlation is driven largely by seed
  2, which has s_sd 0.50 and 8% recovery.
- Without a static fixed-s = 0 arm, the "cost of the delay" cannot be separated from the "load of an evolvable s".
- A smaller point: fv is *below* sd0v with a paired CI that excludes 0 ([−0.0027, −0.0001]). "Close to true by
  construction" predicts fv ≥ sd0v. Worth one sentence.
- *Fix:*
  - Report the sd4s − fv and sd2s − sd0s (+0.042) contrasts as exploratory evidence for spread load.
  - State that SD-6 ≈ SD-7 algebraically.
  - List the missing static fixed-s control as a limitation.

**M6. An unfinished section and unverifiable provenance claims.** (Epistemic status; §5b; Epistemic status
"red-teamed … (`reviews/`)")
- §5b is a `[PENDING …]` placeholder. The epistemic-status box refers to it as if it existed.
- The "two AMD hosts … byte-identical" claim cannot be checked from the package. `config.json` records no host,
  and no per-run host list is shipped.
- `reviews/` holds only a literature check, not a red-team report.
- *Fix:*
  - Remove §5b, or finish it before circulating.
  - Ship a run→host manifest, or soften the claim to "run on the AMD class per the queue logs (not shipped)".
  - Include this review, or drop "red-teamed".

## MINOR

**m1. The Abstract swaps a registered static cell for an unregistered one.** (Abstract bullet 1)
- "In static fields at k = 2 and k = 4 … s stays near 0" cites k = 2, which SD-3 did not cover.
- It leaves out static k = 8 (0.105), which SD-3 did cover and which caused the miss.
- *Fix:* Say "at k = 2 and 4 (not k = 8: 0.105, SD-3 MISS)".

**m2. The SD-5 metric is ambiguous.** (Table SD-5; §4.3 "|end_s − 0.25| was 0.26 …")
- The registered metric, which the scorer also uses, is the *mean of per-seed* |end_s − v|.
- Readers will read the formula as |mean end_s − v|, which is 0.050 / 0.014 / 0.066 (also not monotone).
- *Fix:* Write "mean over seeds of |end_s − 0.25|".

**m3. The title and Abstract generalise from one delay.** "Tune an extrapolation gene to the speed": this holds at
k = 4. At k = 8 only the mean is tuned:
- within-population s_sd is 0.565 in the addendum, the same as static (0.542);
- illness at k = 8 is unchanged in sd8v (main 0.293, at the level of k = 4 with s = 0, and higher than static,
  addendum v − s ill +0.016 [0.014, 0.017]).
"The shift is selected there too" (Abstract) should add "in the population mean, with no detectable reduction in
illness".

**m4. The pilot informed SD-2.** (§3)
- The 30-generation pilot at the chosen drift speed already showed k = 4 s at 0.18–0.20 (prereg §0). SD-2 (p 0.45,
  tolerance ±0.08) was written after seeing this.
- The chosen speed (one cell per 4 steps) also produced the integer compensation at k = 4 and 8 and the k = 2
  artefact.
- *Fix:* Say so in §3, so SD-2 is not read as a risky prediction.

**m5. The lead's ruling in b1_deviations.md overclaims.** The ruling reads "Evolvable extrapolation removes the
whole illness cost of the delay". That statement is about the *fixed* s = v arm, not the evolved one. The paper
correctly does not repeat it. Add a note in deviations, or point to §4.2, so the shipped prereg folder does not
carry an uncorrected claim.

**m6. "Illness stays at 0.293, the level of an unshifted percept".** (§4.3) There is no k = 8 fixed-s = 0 arm. The
comparison is with k = 4, s = 0 (0.298). Say "close to k = 4 with s = 0". Also, in the main study sd8v illness is
*higher* than sd8s (0.293 against 0.276).

**m7. Readout bookkeeping.** A late-half "mean illness" is an unweighted mean of per-200-step window rates (from
`sl_ill`, reset each log row), not onsets per agent-step pooled over the window. It is fine as registered, but §2
should describe it exactly.

## NIT (labels, Task 4)

- [F.SD7] is attached to the levels "0.160 to 0.298", and [F.SD6] to "0.159". Those keys hold the *differences*
  (0.138, 0.139). The levels are F.ill.sd0v, F.ill.sd4v_f0 and F.ill.sd4v_fv.
- [F.extinct] is not a key. The keys are F.extinct.<arm>. [A.new.sd8v.frac_near_v] is a field of A.new.sd8v, not a
  key.
- These numbers in the text carry no label:

  | Location | Number | Key it should cite |
  |---|---|---|
  | §4.2 | 0.159 | X.arms.sd4v_fv.ill_late |
  | §4.3 | 0.297 (sd2v illness) | F.ill.sd2v |
  | §4.3 | 0.293 (sd8v illness) | F.ill.sd8v |
  | §4.3 | "about 400" (sd8v population) | F.pop.sd8v |
  | §4.3 | "(0.17)" (sd2s s_sd) | X.arms.sd2s.s_sd_late |
  | Abstract | "SD 0.41" | A.new.sd8v (sd) |
  | §5 | "none extinct" | A.new.*.extinct |
  | §4.3 | "close to the static k = 8 arm (0.51)" | labelled; fine |

- "Within ±0.1 of v" is the same as the registered [0.15, 0.35]. Fine, but quote the registered interval.
- §8 lists "the 200 addendum runs (`log.csv`, `diag.csv`, `config.json` each)". Correct. Final-state dumps are not
  kept, which the README already says.

## References (Task 5)

I spot-checked five of the seven. All five exist and match the paper's description:

| Reference | Check |
|---|---|
| Nijhawan 1994 | Nature 370:256–257, doi 10.1038/370256b0 ✓. Contested (Whitney & Murakami 1998; Khurana & Nijhawan 1995); "one account" is appropriately hedged. |
| Khoei, Masson & Perrinet 2017 | PLOS Comput Biol 13(1):e1005068 ✓ |
| Burkitt & Hogendoorn 2021 | J Neurosci 41(20):4428–4438, doi 10.1523/JNEUROSCI.2017-20.2021 ✓. STDP extrapolation, no evolution ✓ |
| Lim & Choe 2006 | GECCO pp. 167–174, doi 10.1145/1143997.1144027 ✓. Neuroevolution, 2D pole balancing with input delays ✓. Add pages. |
| Mann & Choe 2010 | BMC Neurosci 11(Suppl 1):P62, poster ✓. Title and claim (more reliance on next-state prediction as delay grows) ✓ |

Not checked: Hogendoorn 2020 and Hogendoorn & Burkitt 2019 (eNeuro 6(2), ENEURO.0412-18.2019, PMC6506824 appeared
in the search results and is consistent).

## Overall verdict

**The numbers are sound and reproducible.** Every mean, verdict and addendum outcome re-derives exactly from the raw
CSVs, and all frozen hashes match. The frozen verdicts (SD-1 MISS, 4/7 hits, A-1 positive, A-2 hit) are reported
faithfully, and SD-1 is correctly kept as a MISS.

**The paper is not ready.** Main changes needed:
1. Its title and Abstract lead with post-hoc quantities under a "pre-registered" heading (M1).
2. It attributes the SD-5 miss to the k = 2 artefact, which is logically wrong (M2), and presents that artefact's
   explanation as established (M3).
3. It misstates run length (M4).
4. It leaves out the static-arm evidence that is the strongest, if exploratory, support for its own spread-load
   hypothesis, and that bears on "close to true by construction" (M5).
5. It ships a PENDING section (M6).

**Recommendation: major revision.** All the fixes are text and labelling. None needs new runs, except optionally a
static fixed-s = 0 control and a continuous-drift k = 2 run, which should be pre-registered if done.
