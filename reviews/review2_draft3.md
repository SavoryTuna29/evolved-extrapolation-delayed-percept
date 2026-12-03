# Red-team review 2: "Evolving foragers with a delayed food percept …" (paper.md, draft 3, 2026-12-02)

Scope: the parts of draft 3 that nobody has reviewed yet. These are §5b (the Intel cross-class re-run), §5c (addendum B),
the rewritten §4.2 and §4.3, the abstract, the epistemic-status box, and whether `responses_review1.md` matches the text.

Method:
- `rederive.py` (in this directory) re-derives the numbers. It uses only stdlib csv and numpy, reads only
  `repro/runs/**/log.csv`, `diag.csv` and `config.json`, and imports none of the authors' code. Its bootstrap seed is
  2027, so its CIs differ from the paper's by Monte-Carlo noise only.
- I ran `reproduce_numbers.py` on a scratch copy of `repro/` and `prereg/`. Its output is byte-identical to the
  shipped `repro/numbers.txt`.
- I read the simulator source (`repro/sim/sim2_b5.py`, `j2b5.py`) but never ran it, and ran no simulation.
- Nothing under `repo/` was modified.

## 0. Re-derivation (Task 1)

**Every B.\* and Y.\* number re-derives exactly**, and every verdict matches.

| Quantity | Paper / numbers.txt | Re-derived (rederive.py) | OK |
|---|---|---|---|
| B-1 sd4s − sd4s_f0 | +0.0786 [0.0735, 0.0841], 10/10, HIT | +0.07861 [0.0735, 0.0843], 10/10, HIT | ✓ |
| B-2 sd4s_f0 − sd0s | −0.0014 [−0.0043, +0.0014], 3/10, miss | −0.00143 [−0.0044, +0.0013], 3/10, miss | ✓ |
| B-3 sd2s − sd2s_f0 | +0.0437 [0.0395, 0.0480], 10/10, HIT | +0.04373 [0.0394, 0.0480], 10/10, HIT | ✓ |
| B-4 sd2v_fv − sd2v_f0 | −0.0024 [−0.0044, −0.0003], HIT | −0.00244 [−0.0044, −0.0003], 2/10 > 0, HIT | ✓ |
| B-5 sd4v_f0 − sd2v_fv | +0.0046 [0.0034, 0.0059], 10/10, HIT | +0.00456 [0.0034, 0.0059], 10/10, HIT | ✓ |
| B-6 sd2v − sd2v_fv | +0.0033 [0.0013, 0.0055], 9/10, HIT | +0.00327 [0.0013, 0.0055], 9/10, HIT | ✓ |
| X-1 sd4s_f0 − sd4v_fv | −0.0119 [−0.0150, −0.0084], 0/10 | −0.01191 [−0.0150, −0.0084], 0/10 | ✓ |
| Illness levels | sd0s 0.148, sd4s_f0 0.147, sd4s 0.226, sd2s_f0 0.147, sd2s 0.191, sd2v_f0 0.296, sd2v_fv 0.294, sd2v 0.297, sd4v_f0 0.298, sd4v_fv 0.159 | 0.1484, 0.1470, 0.2256, 0.1470, 0.1907, 0.2960, 0.2936, 0.2968, 0.2981, 0.1589 | ✓ |
| Extinct, B arms and their comparison arms | 0 | 0 in all 12 arms checked | ✓ |
| Fixed arms really fixed | — | s_sd = 0 in every row; end_s exactly 0 (f0) or 0.25 (fv) | ✓ |
| Y verdicts | SD-1 MISS; SD-2, SD-4, SD-6, SD-7 HIT | same | ✓ |
| Y end_s sd0v / sd4v / sd4s / sd8v | −0.075 / 0.264 / 0.008 / 0.184 | −0.07492 / 0.26411 [0.241, 0.294] / 0.00757 / 0.18399 [−0.060, 0.420] | ✓ |
| Y SD6 / SD7 | +0.139 / +0.138 | +0.13924 / +0.13784 | ✓ |
| Y recovery share / s_sd late sd4v | 34% / 0.26 | 0.33833 / 0.26066 | ✓ |
| Y extinct | 0 | 0 | ✓ |
| Y vs AMD | 60 of 60 same row count; max rel. diff 2.3 × 10⁻⁷ | 60/60; 2.325 × 10⁻⁷ (sd4v_f0_b1s1, column etaH, t = 1200) | ✓ |

Notes on the Intel comparison. These are stronger than the paper states, and they support it:
- No Intel log.csv is byte-identical to its AMD twin (0 of 60).
- The only columns that ever differ are `E`, `eta` and `etaH`. All of t, n, gen, s, s_sd and ill are bit-identical.
- So every Y readout is **bit-identical** to the AMD value: max |Δ ill| = 0 and max |Δ end_s| = 0. This is stronger
  than "agrees to the precision printed".

Other checks:
- **Hashes.** All registered hashes match the shipped files: `prereg/b1b_fixed_s_controls.md` (32b6a2…),
  `b1b_score.py`, `b1_score.py`, `readout_guard.py`, `sim/j2b5.py`, `sim/sim2_b5.py`, and the earlier sim2.py and
  j2live.py.
- **The queue files (`runs/b1b_queue*.json`) are not shipped**, so 3 of the 9 registered hashes cannot be checked.
- **Code identity.** Diffs show `j2b5.py` = `j2live.py` + new arms + `import sim2_b5`, and `sim2_b5.py` = `sim2.py`
  + a sleep window that is inert at its −1 defaults. That makes the prereg's claim "j2b5 reproduces j2live for these
  arms" plausible from the code.

**No numeric mismatch was found.** The problems below are about what the numbers mean.

---

## MAJOR

### M1. In a static field the sensory delay does nothing in this simulator. B-2 ("a stale percept costs nothing") is true by construction, not a finding, and the staleness-vs-spread framing in §4.2, §5c and the abstract does not hold. (MATERIAL)

**Location:**
- Abstract, addendum B bullet 1: "while a stale percept by itself costs nothing (−0.001 …; B-2 miss)".
- §4.2, lines 150–156: "up to the eating and regrowth of the last 4 steps … a 4-step-stale percept should, if
  anything, be slightly worse. We have no explanation".
- §4.2, lines 165–172: "the percept is as stale as in the s = v arm (4 steps of eating and regrowth) … Addendum B …
  settles it: … a 4-step-stale percept costs nothing, and the whole excess is spread load".
- §5c Reading: "a 4-step-stale percept costs nothing by itself", and the X-1 sentence.
- §6 bullet 3.
- prereg Q1.

**Evidence.**
1. **The k = 2 and k = 4 static fixed-s arms are the same simulation.** For all 10 seeds, `sd4s_f0_b1s*` and
   `sd2s_f0_b1s*` have byte-identical `log.csv` **and** `diag.csv`. Their configs differ only in `sd_k` (4 vs 2) and
   the world name. This is why B.ill.sd4s_f0 = B.ill.sd2s_f0 = 0.14699518100136047 to every digit. The pair for
   seed 0 ran on different hosts (amd-2 and amd-1), so the identity is not a copying artefact of one machine.
2. **Why, from the source** (`sim2_b5.py` `_sense`, about lines 1233–1290; `__init__`, about line 419). The
   configs have `stephens = st_mask = fog = True`. With these settings:
   - the near/own plant reading `F[0]` is the **plant-type sign map** `1 − 2·ptype_map`, with no amount ("near/own
     plant reading = cell type sign only");
   - `ptype_map` is drawn once and is "fixed";
   - the far plant amount `Bf[0]` is zeroed by fog;
   - the remaining delayed channel (8, `qual`, read only by an eye_qual sensor) evidently feeds nothing. If it did,
     k = 2 and k = 4 would diverge as plants are eaten.

   So **the delayed food percept contains no eating or regrowth**. In a static field it never changes, and a k-step
   delay with s = 0 is an exact no-op. Under drift the only thing the delay does is displace a fixed type map.
3. **Consequences that can be checked in the shipped numbers:**
   - **sd4v_fv sees exactly the current percept, not "close to true".** At k = 4 exactly one drift step falls in
     every 4-step window, so a one-cell shift of the t − 4 type map reproduces the current type map exactly. The
     paper's −0.0014 "unexplained" gap between s = v and no delay [X.fv_minus_sd0v_ill] is the same size as B-2
     (−0.0014). Both compare an exact-percept arm with s fixed against an exact-percept arm with an evolvable s that
     does nothing (k = 0 or static). It is an arm-level difference (different mutation mask and RNG stream), not
     staleness. The paper's "we have no explanation" therefore has one, and it needs no staleness at all.
   - **X-1 is the cost of drift itself, not "stale vs compensated".** Both of its arms see an exact percept. Its
     size matches the no-delay drift cost exactly: X-1 = −0.0119 [−0.0150, −0.0084], against sd0v − sd0s = +0.0119
     [0.0093, 0.0148] (rederive.py `x.sd0v-sd0s`). The §5c sentence "a stale static field with s = 0 is slightly
     less costly than an exactly compensated drifting field" describes something else.
   - **The registered question was ill-posed.** Question 1 asked whether the sd4s excess "is the cost of a stale
     percept itself, or the load of a spread-out evolvable s". In this model the first option is impossible by
     construction. Addendum B therefore did not "settle" a choice between two hypotheses, and B-2's prior of 0.6
     for a staleness cost was a prior on something the code rules out.
4. **What survives.** B-1 is a valid and useful measurement: an evolvable s whose mean is about 0 (per-seed end_s
   from −0.018 to +0.034) costs +0.079 illness, against an otherwise identical exact percept. B-2 is best re-read
   as the control for "evolvable mask vs fixed mask". It shows that the set-up difference alone is about 0.001.
   So B-1's 0.079 is attributable to s displacing the percept. That is, the spread-load conclusion stands and is
   if anything cleaner than the paper says.

**Fix:**
- §2: state that with st_mask the delayed plant percept is the fixed type-sign map (no amounts; far amount fogged).
  In static fields the delay is therefore inert, and under drift it only displaces the map.
- Delete "stale percept costs nothing" as a finding (abstract, §4.2, §5c). Replace it with: "in a static field the
  delayed percept is identical to the current one (sd4s_f0 and sd2s_f0 are byte-identical runs), so B-2 measures
  only the evolvable-vs-fixed set-up difference (−0.001)".
- Replace "close to true by construction" and "up to the eating and regrowth" with "exact by construction". Explain
  the −0.0014 as the same arm-level difference as B-2.
- Re-describe X-1 as the cost of drift at an exact percept, equal to sd0v − sd0s.
- Say plainly that addendum B's question 1 rested on a misdescription of the percept.

### M2. The k = 2 and k = 8 reasoning measures percept error in cells, but the type map has no spatial correlation, so a one-cell misread is a cue at chance. The abstract's k = 2 claim cites a contrast that does not test it. (MATERIAL)

**Location:**
- Abstract, addendum B bullet 2: "At k = 2 the alternating one-cell error costs nearly as much as a constant one
  (B-4, B-5)".
- §4.3 k = 2 paragraph: "percept error is |d − 2s| cells … mean 0.5 cells"; *Hypothesis:* "how often the percept
  is wrong, not by how far; misreading by one cell half the time is nearly as bad as always".
- §4.3 k = 8 paragraph: "an 8-step-old percept of a field that is also being eaten and regrowing carries little
  usable information".
- §6 bullet 3.

**Evidence.**
- With `st_mask = True` the type map gets **zero** smoothing passes: `for _ in range(0 if cfg.st_mask else 4)`, then
  `ptype_map = (z > 0)` on i.i.d. normal z (`sim2_b5.py` about lines 415–419). Neighbouring cells' types are
  independent, so reading the cell one step away gives a cue that carries **no information** about the current
  cell. "How far" has no meaning beyond about half a cell. The "how often, not how far" hypothesis restates the
  design rather than explaining anything.
- The three arms have qualitatively different cues. The interpolated read is `(1 − fr)·plane[x − f0] +
  fr·plane[x − f0 − 1]`.

  | Arm | What the agent reads | Cue quality |
  |---|---|---|
  | sd4v_f0 (k = 4, s = 0) | a neighbour's sign | right 50%, wrong 50% (chance) |
  | sd2v_f0 (k = 2, s = 0) | exact half the time, a neighbour otherwise | about 75% right, 25% wrong |
  | sd2v_fv (k = 2, s = 0.25, shift 0.5) | 50/50 blend of the right cell and its neighbour, every step | correct sign when the two cells agree, **0** when they differ; never the wrong sign, blank on about half the cells |

  sd2v_fv is not "misread by one cell half the time". It is a cue that is never wrong but often blank.
- **B-5 (sd4v_f0 − sd2v_fv) is therefore not the "alternating vs constant" comparison** that the abstract cites it
  for. The alternating arm is sd2v_f0, and its contrast with sd4v_f0 is not registered and not printed:
  +0.0021 [0.0005, 0.0039], 7/10 (rederive.py `x.sd4v_f0-sd2v_f0`).
- The striking result is that a never-wrong but half-blank cue (0.294) costs almost as much as a cue at chance
  (0.298). This **contradicts** the paper's own hypothesis that what matters is how often the percept is *wrong*.
- **k = 8:** with s = v the k = 8 percept is exact: two drift steps in every 8-step window, so a two-cell shift is
  exact. The percept also contains no eating or regrowth (M1). So "carries little usable information" is wrong for
  this model. A hypothesis that fits the code: the sign is read correctly only if |k(s − v)| < 0.5. That window is
  |s − v| < 0.125 at k = 4 but < 0.0625 at k = 8, and the latter is narrower than one mutation step (SD 0.1). Under
  this hypothesis selection on individuals is much weaker at k = 8 than at k = 4.

**Fix:**
- Describe the type map as i.i.d. per cell and the three cue regimes as above.
- Drop the cells-of-error framing, or say that it does not apply here.
- Cite the correct (exploratory) contrast for alternating vs constant error, and give it a label.
- Restate the hypothesis as "any substantial loss of cue reliability, whether wrong or blank, costs nearly the full
  amount". Mark it as post hoc.
- Replace the k = 8 mechanism text.
- In §6, keep "explains" out (see m2).

### M3. The §5c "Reading (by the registered rules)" does not apply the registered rules, and post-hoc magnitude readings are presented as pre-registered results.

**Location:** §5c Reading; abstract addendum B bullets; §4.2 "settles it … the whole excess".

**Evidence.**
- The frozen reading rules (`prereg/b1b_fixed_s_controls.md`) say:
  - "B-1 HIT with B-2 small → … **mainly** spread load". The paper says "the **whole** excess is spread load" and
    "settles it".
  - "B-4 HIT with B-5 HIT and B-6 HIT → the k = 2 cost is plateau plus spread, **as hypothesised**." All three are
    HIT, so the registered reading is that the k = 2 hypothesis is confirmed. The paper (and b1b_RESULTS.md)
    instead reads the result as showing that "the geometric argument … is wrong in its size". That reading rests
    on the *sizes* of B-5 (0.005) and B-6 (0.003), which no rule registered.
- I think the authors' reading is the scientifically better one. But it overrides a registered rule, so it must be
  labelled as a post-hoc deviation from the registered reading, not "by the registered rules".
- B-5 was registered as directional ("costs less than k = 4 unshifted") and it HIT. "Nearly as much" is a post-hoc
  claim about magnitude, yet the abstract presents it under the pre-registered addendum B heading.
- B-4: "cost the same" passes the registered equivalence margin (CI inside ±0.01). But the CI excludes 0: s = 0.25
  is lower by 0.0024 [−0.0044, −0.0003], with 8 of 10 seeds lower. "Equal within ±0.01 (the registered margin)" is
  the accurate wording.
- Abstract "which fits the evolved population's shortfall at k = 4": this links a static-field contrast (B-1, 0.079)
  to a drift-field gap (sd4v − sd4v_fv = 0.092, so B-1 is 85% of it). That link is exploratory and should say so.

**Fix:**
- Retitle the paragraph "Reading". Quote each registered rule and its outcome. Then add a separately marked
  "post-hoc reading" for the magnitude argument.
- Record the departure from the B-4/B-5/B-6 rule in a dated deviation note.
- In the abstract, mark the k = 2 magnitude bullet and the "fits the shortfall" clause as exploratory.

---

## MINOR

**m1. `responses_review1.md` does not match draft 3.**
- It is headed "draft 1 → draft 2" and has no entries for §5b, §5c or the §4.2/§4.3 rewrites.
- Its M3 row says "the plateau explains about half the observed cost". The paper now says the opposite (B-5, B-6).
- Its M3 row also says "limitations no longer say 'explains'", but §6 bullet 3 reads "That property **explains**
  the k = 2 result together with the finding …".
- The other review-1 items **are** fixed in the text: M1, M2, M4, M5, M6 (§5b filled, run_hosts.csv shipped,
  review shipped), m1–m7, the label nits and the Lim & Choe pages. The m5 dated note is in `b1_deviations.md`.
- *Fix:* add a draft 2 → 3 section, correct the M3 row, and fix §6 (see m2).

**m2. §6 bullet 3 overclaims.** "That property explains the k = 2 result" reinstates the wording review 1 M3 asked
to remove. The explanation is now also undercut by M2. *Fix:* "is consistent with … (hypothesis)".

**m3. §5b's conclusion is broader than the check.** "this check shows they do not depend on it" covers only 6 of 10
main arms and the verdicts SD-1, 2, 4, 6 and 7. SD-3 and SD-5 (sd2v, sd8s and sd2s were not re-run), addendum A
and addendum B were not re-run on Intel. *Fix:* "… the verdicts these six arms carry do not depend on it". Also say
the stronger fact: only E, eta and etaH differ, and every scored readout is bit-identical.

**m4. Provenance files are stale or incomplete.**
- `prereg/README.md` says "`PIT` is a machine that ran nothing for this paper". PIT is amd-3, which ran 16 of the
  40 addendum B runs. The README also does not list `b1b_fixed_s_controls.*` or `b1b_RESULTS.md`.
- `repro/README.md` still describes only "batch 1 SD + k = 8 addendum". It does not mention j2b5/sim2_b5,
  b1b_score.py, analysis/sd_xclass.py or runs/xclass_intel1.
- `run_hosts.csv` (340 rows) does not include the 60 intel-1 runs.
- The three registered queue files (`runs/b1b_queue*.json`) are not shipped.
- The freeze-before-runs order is consistent:
  - freeze commit 20:14:04, first runs at 20:14:19 (PIT) and 20:14:21 (pool), scored at 20:59;
  - the run minutes in config.json fit the windows: PIT 64.9 run-min at cap 3 in about 26 min;
  - every run starts after the freeze.

  But the freeze itself (git commits bf5f268 and 83f50c6) cannot be verified from the package. Neither can the
  claim that 22 pool jobs ran at a later commit with identical simulator files.

**m5. The amd-3 determinism claim is not checkable from the package.**
- The header says the three AMD hosts are byte-identical "(checked on the same jobs)". The prereg says amd-3 was
  checked on 3 k = 8 jobs, which are not shipped.
- amd-3 ran exactly seeds 1, 3, 6 and 8 of every addendum B arm, so no shipped run pair compares amd-3 with amd-1
  or amd-2.
- The verdicts do not depend on it, since every run is a valid realisation, but the claim should cite where the
  check is.

**m6. The §4.2 mechanism hypothesis can now be made concrete.** Given M2, an individual reads the correct sign only
when |k·(s − mean)| < 0.5. With s_sd 0.20 at static k = 4, roughly half the individuals have a near-chance cue.
That is a testable, quantitative form of "spread load". It is optional, but much stronger than the current wording.

## NIT (labels, Task 5)

- All 74 bracketed labels in paper.md resolve to keys of `repro/numbers.txt`. Two bracket groups use ";" as a
  separator, and both of their parts exist.
- [B.X1_exploratory] is attached to the *levels* 0.147 and 0.159 in §5c, but that key holds the difference
  (−0.0119). The levels are B.ill.sd4s_f0 and B.ill.sd4v_fv. Review 1 flagged the same issue for [F.SD7].
- Numbers in new or edited text without a label:

  | Location | Number | Key it should cite |
  |---|---|---|
  | §5c Reading | "0.077 excess" | X.sd4s_minus_sd0s_ill |
  | §6 bullet 4 | "(0.005 and 0.003)" | B.contrasts.B-5, B.contrasts.B-6 |
  | Abstract stakes bullet | "they differ by 0.0014" | X.fv_minus_sd0v_ill |

- §5c table: the B-4 row omits "seeds > 0" (2/10). "−0.000" should be printed as −0.0003.
- `C.runs.b1` is now 140, because the 40 addendum B runs share the `_b1s` tags. The name suggests the batch 1
  count. Rename it or split it.
- The §4.3 claim "6 of 10 seeds end inside the plateau" is covered by X.sd2v_end_s (`n_in_plateau`: 6). It
  re-derives: sd2v per-seed end_s are 0.368, 0.165, −0.131, 0.305, 0.400, 0.258, 0.574, 1.153, −0.169 and 0.083.
- References are unchanged since review 1, which checked 5 of 7. No new citations were added, so none needed
  re-checking.

## Overall verdict

**Numbers.** Every B.\* and Y.\* number, level, extinct count and verdict re-derives exactly from the raw CSVs. All
registered hashes match, and `reproduce_numbers.py` reproduces `numbers.txt` byte for byte. The Intel re-run is
cleaner than claimed: every scored readout is bit-identical to AMD. No frozen verdict (SD-1..7, A-1, A-2, B-1..B-6)
changes.

**Is anything MATERIAL? Yes.** M1 and M2 change claims, though not verdicts:
- The "stale percept costs nothing" result (abstract, §4.2, §5c) is true by construction. In this simulator the
  delayed food percept is a fixed, spatially uncorrelated type-sign map, and the two static fixed-s arms are
  byte-identical runs.
- The §4.2 explanations ("eating and regrowth", "no explanation" for −0.0014) and the X-1 reading are wrong for the
  same reason.
- The abstract's k = 2 claim cites a contrast (B-5) that does not compare alternating with constant error.
- The k = 2 and k = 8 mechanism text measures error in cells, which does not fit a map with no spatial correlation.
- Separately (M3), the §5c reading departs from the registered reading rules while saying it applies them.

**What survives.** The spread-load result (B-1, B-3) stands and is arguably cleaner than the paper says, with B-2 as
its set-up control. The k = 4 calibration, the SD verdicts and addendum A are unaffected.

**Not ready to publish.** Recommendation: **minor-to-major revision of text only; no new runs are needed.**
1. Correct the description of the percept in §2 and the readings in §4.2, §4.3, §5c, §6 and the abstract.
2. Label the post-hoc readings of addendum B as such.
3. Update `responses_review1.md` and the READMEs.
