# Red-team review: paper 5, version 2 (draft 5), first pass on the batch 16 additions

Scope: §5d, the "Version 2" abstract paragraph, the version 2 sentence in the epistemic-status box, the edited end of the
§4.2 mechanism hypothesis, and how they connect to the rest of the paper. Version 1 material was reviewed only where
batch 16 touches it.

What I did (hard rules kept: no simulator run, `reproduce_numbers.py` not run, `./repo` not modified):
- `rederive.py` (this directory) re-derives batch 16 from `repro/runs/j2live/*_b16s*/log.csv` and `config.json`
  without importing the authors' scorer. It uses the readouts in `prereg/b16_spread_mutation.md` ("as paper 5":
  late = t ≥ t_end/2, end_s = last-row s, s_sd_late = late mean of s_sd, ill = late mean of ill). It also checks
  founders, masks and pairing for each run, and runs the extra checks quoted below. Run it with
  `python rederive.py repo`.
- From a copy of `repro/` in my scratch directory I ran `mancheck.py prereg/mancheck_b16.json --root runs/j2live`
  and `b16_score.py`.
- I read `sim/j2b8.py` (diffed against `j2b5.py`) and the mutation code in `sim/sim2_b5.py`
  (`_mask_and_marker`), and I hashed every file listed in `prereg/b16_spread_mutation.sha256`.

## Summary of verification (no numerical defects)

- **Task 1: re-derivation.** Every `M.*` key in `repro/numbers.txt` matches my independent computation to 1e-12:
  P-1..P-4, the per-arm cells (end_s, s_sd_late, ill) and their CIs, the gap shares and the extinction counts. CIs
  match exactly when I use the registered bootstrap convention (default_rng(12345), registered draw order). With my
  own RNG they agree to the third decimal. Examples: P-1 +0.1979 [0.1806, 0.2159]; P-2 +0.0769 [0.0708, 0.0836];
  P-3 +0.0250 [0.0243, 0.0258]; P-4 0.2504 [0.2474, 0.2533]. Gap shares are 0.3870, 0.8126 and 0.9537. All four
  verdicts are HIT, every contrast is positive in 10/10 seeds, and no run went extinct. The authors' scorer, run from
  a copy, gives a JSON identical to the shipped `runs/b16_score.json`. **No mismatches.**
- **Task 2: run configs.** All 50 runs come from the 50 jobs in `b16_queue_pit.json` (j2b8.py, host `pit`,
  `--gens 100 --steps 40000`). Each tag uses the same seed in all five arms. The mutation SD on s
  (`hebb2[2,10,5]`) is 0.1, 0.03 and 0.01 in m10, m03 and m01; the fv and f0 arms have no s mutation. Their
  s_sd is 0 throughout, end_s is 0.25 for fv and 0 for f0. Founders read from log row 0: s = 0.25 in all
  evolvable and fv runs, s = 0 in f0. This matches `ARMS[...]["S0"]` in j2b8.py. The mutation code applies
  `sd·N(0,1)` per birth, so "SD per birth" is accurate. The manipulation gate re-runs as PASSED. The ten files in
  the .sha256 all match, after allowing for line endings (nit 3).

The verdicts and numbers are sound. The problems are interpretive, and they sit in the headline places: the abstract,
the §5d title and Reading, and the §4.2 edit.

---

## MAJOR

### M1. §4.2 edit and abstract: "confirms the mechanism hypothesis of §4.2" claims a test of a hypothesis that batch 16 did not test
- **Location:** paper.md line 197 ("Version 2 does, and confirms it (§5d)") and line 60 ("This confirms the mechanism
  hypothesis of §4.2").
- **Problem:** The §4.2 mechanism hypothesis (lines 193–196) is about the **static field**. It says that at k = 4 an
  individual reads the right sign only if |s| < 0.125. With a spread of 0.20, "about half the individuals read a
  delayed cue at chance". Mutational supply (SD 0.1) keeps the spread wide. It explains the static-arm excess
  (sd4s − sd0s = 0.077, and B-1 = 0.079). Batch 16 ran **no static arms**: all five are sd4v (k = 4 with drift). It
  also never tests the |s| < 0.125 threshold or the "half at chance" claim. What it does show is the mutational-supply
  link, under drift, from calibrated founders. In addition, "confirms" is stronger than a 10-seed directional test
  supports, and it conflicts with the epistemic box's own rule: "Statements about mechanism are hypotheses" (line 22).
- **Evidence:** `prereg/b16_spread_mutation.md` "Launcher and arms": "Everything else is sd4v (k 4, drift +1 cell / 4
  steps)". Every config has `sd_drift: 4`, and there are no `sd4s*_b16s*` runs.
- **Fix:** Line 197: "Version 2 tests its mutational-supply part under drift at k = 4, from calibrated founders: lowering
  the mutation SD on s shrinks both the spread and the illness (§5d). The static-field case and the |s| < 0.125
  reading were not re-tested." Abstract: replace "This confirms the mechanism hypothesis of §4.2" with "This supports
  the mutational-supply hypothesis of §4.2 (tested under drift, k = 4, calibrated founders)."

### M2. "Equilibrium", "settles at", "mutation–selection balance" and "cannot trim" are not supported at SD 0.1: the spread is still shrinking at generation 100
- **Location:** §5d design bullet ("tests the equilibrium spread around a calibrated mean"), the first result bullet
  ("settles at a spread (0.23)"), the Reading bullet ("mutation–selection balance … at SD 0.1 per birth it cannot trim
  the spread that mutation keeps supplying"), and §4.2's version 1 wording ("keeps the spread wider than the illness
  cost can trim"), which v2 now calls confirmed.
- **Problem:** The m10 spread is not stationary. It rises from 0 (identical founders) to about 0.30 by generations
  20–50, then falls steadily until the run ends. So the 0.230 is a late-half average of a transient, not an
  equilibrium. Selection *is* trimming the spread, just slowly. Illness is also still falling. The main study's sd4v
  follows the same course. The low-SD arms look stationary (m01 is flat at 0.032), so the direction of P-1 and P-2
  holds up. But "balance" and "cannot trim" describe a state these runs do not reach.
- **Evidence** (`rederive.py` and the trajectory script). Mean s_sd by 10-generation bin, gens 0–100:
  - m10: 0.144, 0.263, 0.306, 0.298, 0.304, 0.285, 0.245, 0.232, 0.213, 0.215, 0.197
  - m03: 0.045 … 0.056
  - m01: 0.017, 0.030, 0.032, …, 0.033
  - Main sd4v: 0.147, 0.299, …, 0.233

  Late-half slope of m10 s_sd: −0.013 per 10 generations, negative in **10/10** seeds. It falls from 0.273 at the
  first late row to 0.197 at the last row. Main sd4v slope is negative in 9/10 seeds. m10 illness by bin falls from
  0.265 to 0.237, and fv falls from 0.209 to 0.162 (other loci keep adapting).
- **Fix:** Drop "equilibrium" and "settles". Say: "At generation 100, with SD 0.1, the spread (0.23 late-half mean,
  still declining: 0.20 in the last row) and its illness cost remain large. With SD 0.01 the spread is stationary at
  0.03." Change "cannot trim" to "had not trimmed within 100 generations". Call the mutation–selection-balance reading
  a hypothesis that fits the low-SD arms. Add one line to §6: the SD 0.1 load is measured on a transient, and its
  long-run value is unknown.

### M3. Transfer to the main study (founders 0) is asserted in the Reading but listed as not shown two lines later
- **Location:** §5d Reading ("the shortfall in §4.2 is mutation–selection balance on a single extrapolation locus"),
  the §5d title and the abstract lead ("the spread is mutation load"), against §5d's own last bullet ("What this does
  not show: whether the same holds from founders 0").
- **Problem:** The §4.2 shortfall *is* the founders-0 population. So the Reading claims exactly what the last bullet
  says was not shown. The only bridge is an unpaired, cross-batch comparison of m10 with main sd4v ("close to"). That
  comparison is weak in three ways:
  - It cannot exclude a sizeable extra spread in the founders-0 population.
  - The main study's most spread seed (s_sd 0.498, recovery 8%), which drives part of the v1 r = −0.94, has no
    counterpart in batch 16. Spread left over from the climb from 0 is not tested at all.
  - The two batches' s = v controls differ.

  Whether comparing a calibrated-founder SD 0.1 arm with an evolved founders-0 population is fair is the real
  question. The trajectories (M2) suggest the two converge after about generation 20, which is mild support. It is
  not a test.
- **Evidence** (`rederive.py`, unpaired bootstrap):
  - Spread: m10 − main sd4v = −0.030 [−0.093, +0.016].
  - Illness: −0.005 [−0.018, +0.006].
  - end_s: −0.016 [−0.048, +0.011].
  - fv control: b16 0.1627 vs main 0.1589, difference +0.0038 [+0.0008, +0.0069].
  - Shortfall against each batch's own fv: b16 m10 0.083, main sd4v 0.092.
  - Main per-seed s_sd: 0.224, 0.207, **0.498**, 0.216, …
- **Fix:**
  - Retitle §5d: "Version 2: lowering mutation on s removes most of the spread load (from calibrated founders)".
  - Abstract lead: replace "the spread is mutation load" with "from calibrated founders, the spread and its illness
    cost are set by the mutation SD on s".
  - Reading: "This supports the hypothesis that the §4.2 shortfall is mostly mutation load. The founders-0 population
    was not re-run at lower mutation SD."
  - Give the cross-batch comparison as a difference with its CI, and note that the controls differ by 0.004.

---

## MINOR

### m1. Unlabelled number: "within 0.006 of perfect extrapolation in illness" (§5d), and the residual load is significant
- No key in `numbers.txt` gives m01 − fv. It is the difference of two cell means, 0.1689 − 0.1627 = 0.0063. Paired
  over seeds it is +0.0063 [+0.0035, +0.0086], positive in 9/10. So SD 0.01 leaves a small but clearly non-zero load
  (gap share 95%, not 100%).
- **Fix:** Add a key such as `M.X.m01_minus_fv_ill` with its CI and cite it. "Removes nearly all of it" is fine.

### m2. "Frozen before its runs" cannot be checked from the shipped files
- The prereg defines the freeze as "the git commit that adds designs/b16_spread_mutation.sha256". No git history is
  shipped. `prereg/TIMELINE.md` has no batch 16 row; it covers only 2026-12-02. The only times shipped are: written
  from 02:35:36, deviation 03:59:53, scored 05:22:15.
- The smoke-run mancheck output is not shipped, and neither is the "j2b8 sd4v_fv byte-identical to j2b7" check.
  j2b7 itself is not shipped either.
- The hashes do show that the scored scorer, launcher, mancheck spec and queue are the registered ones.
- **Fix:** Add a batch 16 row to TIMELINE.md (freeze commit time and first-run start from the runner log). Ship or
  quote the smoke mancheck output and the 1200-step byte-comparison log. Otherwise, soften §5d to "hashed before
  scoring; freeze time from the authors' repository".

### m3. Launcher description is inaccurate
- §5d says "j2b8.py = the addendum B launcher plus a strict-config guard and the three arms", and that its fixed-s
  control is "byte-identical to the earlier launcher's".
- In fact j2b8 = **j2b7** (batch 10b) + cfg_guard + arms. The diff against the shipped addendum B launcher `j2b5.py`
  also contains the b10b `expR.Config2 = sim2_b5.Config2` fix. The byte-identity check was against j2b7, not j2b5.
- The dumped config.json of b16 fv and main fv differ only in seed (and island name, peak RAM and minutes), so this
  is probably harmless.
- **Fix:** Name j2b7 and the b10b fix, and say which launcher the byte check used.

### m4. Manipulation-check spec misses two manipulations that the design relies on
- `mancheck_b16.json` checks mut_mask only for the three evolvable arms. It does not check founders (S0 is not
  written to config.json at all), the fv/f0 masks, or a differ pair fv ≠ f0.
- I verified these from log row 0 and s_sd (all correct). The registered gate, though, could not have caught a
  founder error, and founders are exactly the design difference §5d asks readers to keep in mind.
- **Fix:** Disclose this in §5d. In future, record S0 in config.json and add it to the spec.

### m5. Metadata not updated for version 2
- The epistemic-box hardware sentence still says "every confirmatory number (main study and both addenda)".
- `prereg/run_hosts.csv` has **no** b16 rows. The only host evidence is the queue's `hosts: ["pit"]` and the
  prereg's "PIT (amd-3)".
- §8 Data and code still lists "the three pre-registrations" and only the 100, 200 and 40 runs. It omits the 50 b16
  runs, j2b8.py, cfg_guard.py, mancheck.py, `mancheck_b16.json` and the b16 notes. `repro/README.md` has no b16
  entry.
- §6 Limitations has no batch 16 item: founders 0.25, k = 4 only, transient at SD 0.1, priors written after the smoke
  run.
- **Fix:** Update all of these.

### m6. Mediation is inferred, not tested
- The illness effect is attributed to the spread ("the spread costs illness"), but one knob moves both. The pooled
  correlation across the 30 evolvable runs (r = +0.986) is mostly the design: three clusters.
- Within arms the pattern is mixed: r(s_sd, ill) = +0.94 (m10), +0.89 (m03), −0.13 (m01).
- The within-m10 correlation does support the link. B-1 already showed that spread carries a cost in the static
  field.
- **Fix:** One sentence noting that the mutation SD is the manipulated variable and spread is the presumed mediator.

### m7. Deviation A1 is not mentioned in §5d
- The deviation is harmless. It was withdrawn 36 s after being written and before scoring. The one nucbox job was
  killed unfinished and nothing was fetched. nucbox and PIT are the same verified j2 class, so even a nucbox output
  would have been byte-identical. All 50 runs are in the PIT queue, with seeds paired across arms.
- It should still be named, as §5c does for its deviations.
- **Fix:** Add "Deviation A1 (a host share, withdrawn before anything was written; `prereg/b16_deviations.md`)" to
  the §5d Runs bullet.

---

## NITS

1. The P-4 tolerance (±0.08) is loose relative to the effects. Per-seed m10 end_s ranges from 0.197 to 0.276, and
   m01 lies within ±0.008. The verdict is not affected.
2. The priors for P-1 and P-3 (0.95 and 0.8) were written after a smoke run that already showed s_sd 0.23 vs 0.025.
   This is disclosed, but P-1 was close to known. Consider saying in §5d that P-1 and P-3 serve mainly as
   manipulation checks, and that P-2 is the informative test.
3. Line endings. In this checkout, 6 of the 10 files in `b16_spread_mutation.sha256` match only after CRLF→LF
   normalisation: b16_score.py, j2b8.py, cfg_guard.py, sim2_b5.py, readout_guard.py and the prereg. expR.py and
   mancheck.py match only as raw bytes, and the queue and spec JSON have no CRs. `numbers.txt` records the registered
   hashes, so the authors' own repository has mixed line endings.
   `reproduce_numbers.py`'s raw-byte check would therefore abort on a Windows/autocrlf checkout. Ship a
   `.gitattributes` (`* -text`) or hash LF-normalised bytes.
4. Table: the s_sd "0" for the fixed arms and the 100% and 0% gap shares have no key. They are definitional, so say
   "by construction".
5. Late windows differ in steps between arms (t_end about 7,400 for m10, 9,600 for m01, 4,500 for f0), because runs
   are matched by generation. This is already a v1 limitation; one clause in §5d would help.
6. Paths in the prereg say `designs/…` while the shipped files are in `prereg/…`. Add a note in prereg/README.

## Labels (task 4)

- Every bracketed label in the version 2 text exists in `numbers.txt` and supports its number after rounding:
  - `M.contrasts.P-1..P-4`
  - `M.cells.s_sd_late.sd4v_s25m10` / `.sd4v_s25m01` (0.2303 / 0.0324)
  - `M.cells.ill.sd4v_s25m10` / `.sd4v_s25m01` / `.sd4v_fv` (0.2458 / 0.1689 / 0.1627)
  - `M.cells.end_s.*` (0.248 / 0.252 / 0.250)
  - `M.mancheck` (passed: true)
  - `M.gap_share_exploratory.*` (0.387 / 0.813 / 0.954)
  - `X.arms.sd4v.s_sd_late` (0.261) and `X.arms.sd4v.ill_late` (0.251)
- `M.cells.s_sd_late.*` has keys only for the three evolvable arms. The table's fixed-arm zeros are unlabelled
  (nit 4).
- Unlabelled numbers:
  - "0.006" (m1).
  - "50 runs" (it exists as `C.runs.b16` but is not cited).
  - "SD 0.1 / 0.03 / 0.01" (config values; acceptable).
  - The smoke figures, which appear only in the prereg.

## Version 1 claims affected (task 5)

- **Title, the v1 abstract bullets, §3, §4.1, §4.3 (k = 2 and k = 8) and §5–§5c:** not contradicted. Batch 16 says
  nothing about k = 2, k = 8 or the static field.
- **§4.2, v1 wording "keeps the spread wider than the illness cost can trim":** needs qualification. The main sd4v
  spread and illness are still falling at generation 100 (spread slope negative in 9/10 seeds), as in b16 m10.
  The v1 snapshot figures (34% recovery, spread 0.26) are therefore 100-generation values of a load that is still
  shrinking slowly. See M2.
- **The epistemic box ("Statements about mechanism are hypotheses"):** contradicted by v2's "confirms" (M1). Fix the
  v2 wording, not the box.
- **§6 and §8:** stale (m5).

## Overall verdict

**MATERIAL: yes, in wording, not in data.** All batch 16 numbers, verdicts, hashes, run configs, founders and the
manipulation gate check out exactly. The withdrawn host move (A1) is harmless. But three overclaims sit in the
headline positions, and each would mislead a reader about what was shown:
- M1: "confirms the mechanism hypothesis of §4.2", which is a static-field hypothesis, tested here only under drift.
- M2: "equilibrium" / "mutation–selection balance" / "cannot trim", while the SD 0.1 spread is still falling in
  10/10 seeds.
- M3: "the spread is mutation load" and "the §4.2 shortfall is mutation–selection balance", applied to the founders-0
  population that §5d itself says was not tested.

**Version 2 is not ready to publish as written.** It becomes ready once M1–M3 are rewritten as proposed. No new runs
are needed for that. The minor items (m1–m7), especially the missing TIMELINE row, run_hosts rows and §6/§8 updates,
should be fixed in the same pass.
