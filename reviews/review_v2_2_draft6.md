# Red-team review: paper 5, version 2, second (final) pass

Scope: the draft that responds to `reviews/review_v2_1_draft5.md` (paper.md still labels itself "Version 2 (draft 5)").
I covered the version 2 text (abstract "Version 2" paragraph, epistemic box, §4.2 edit, §5d, §6, §8), the
batch 16 provenance and the response to every item of the first v2 review.

**Hard rules kept.** I ran no simulator and did not run `reproduce_numbers.py`. I did not modify `./repo`. From a copy
of `repro/` + `prereg/` in my scratch directory I ran:
- `mancheck.py ../prereg/mancheck_b16.json --root runs/j2live`: PASSED, the same 4 differ lines as `M.mancheck`.
- `mancheck.py prereg/b16_smoke/smoke_spec.json --root prereg/b16_smoke/gate_root`: PASSED.
- `b16_score.py`: its JSON is identical to the shipped `runs/b16_score.json`.
- `analysis/b16_extra.py`: its JSON is identical to the shipped `runs/b16_extra.json`.

`check_v2.py` (in this directory; `python check_v2.py repo`) re-derives the §5d numbers from `log.csv` alone,
without importing the authors' code. It uses its own bootstrap RNG.

---

## MAJOR

### MAJ-1. The shipped package fails its own hash check: `reproduce_numbers.py` aborts before printing any number, and the nit-3 fix is wrong

- **Location:**
  - `.gitattributes` (`* -text`).
  - `repro/mancheck.py`, `repro/sim/expR.py`, `prereg/mancheck_b16.json`, `repro/runs/b16_queue_pit.json`.
  - `repro/numbers.txt` line 10 (`C.sha.mancheck.py`).
  - `reviews/responses_v2_1.md`, nit 3.
  - Epistemic box ("Every number is printed by `repro/reproduce_numbers.py` from the shipped run outputs").
- **Problem:** Every file in this checkout uses LF line endings. The registered hashes of 4 of the 10 files in
  `b16_spread_mutation.sha256` were taken over CRLF bytes, so those 4 files no longer match their raw-byte hashes.
  `reproduce_numbers.py` checks `mancheck.py` by raw bytes (lines 27–31, 61–66) and calls `SystemExit("mancheck.py
  does not match its registered hash")` before any scorer runs. A reader therefore gets no numbers at all, for v1
  either.
- **Evidence:**
  - Raw sha256 of the shipped `repro/mancheck.py` is `7769e03c…2960`. The registered value, which `numbers.txt`
    records with `matches_registered: true`, is `405d864a…927f`.
  - The 6 files b16_score.py, j2b8.py, cfg_guard.py, sim2_b5.py, readout_guard.py and the prereg match their
    registered hashes as raw bytes.
  - expR.py, mancheck.py, mancheck_b16.json and b16_queue_pit.json match only when I convert the shipped LF bytes to
    CRLF.
  - So after LF normalisation all 10 files have the registered content, and the science is not affected. But the
    response "`.gitattributes` (`* -text`) is added so that checkouts keep the registered bytes" is false for these 4
    files: the bytes committed for them are not the registered bytes. All v1 entries in `REG` match raw.
- **Fix (either one):**
  - (a) Commit those 4 files with their original CRLF bytes, as `* -text` would then preserve them.
  - (b) Make `reproduce_numbers.py` compare LF-normalised hashes and say so in `repro/README.md`, and regenerate
    `numbers.txt` so its `C.sha.*` values are the hashes of the shipped files.

  Then run the script on a clean checkout of the release, not on the working copy.

### MAJ-2. "P-2 (illness) is the informative test": the paper omits that the pre-freeze smoke already showed the P-2 direction

- **Location:** §5d Design, "Disclosure" bullet (lines 360–362). This is the response to nit 2.
- **Problem:** The paper says the smoke "already showed the spread falling with the SD", so P-1 and P-3 are
  manipulation checks and P-2 is the informative test. The registered prereg discloses more than that. The smoke also
  showed "illness 0.258 vs 0.203 (fv 0.194)": m10 was 0.055 worse than m01, which is exactly P-2's contrast. P-2's
  prior of 0.75 was written after seeing that. The new sentence therefore presents the one "informative" confirmatory
  test as less anticipated than it was.
- **Evidence:**
  - `prereg/b16_spread_mutation.md`, Disclosure.
  - My re-computation from `prereg/b16_smoke/gate_root/*/log.csv` (late half of 1200 steps): s_sd 0.234 / 0.025,
    illness 0.258 (m10) / 0.203 (m01) / 0.194 (fv).
  - The smoke covered about 14–16 generations, not the checklist's "2–3 generations" (PREREG_CHECKLIST item 4).
- **Fix:** "A 1200-step smoke (one seed, about 15 generations) already showed both the spread (0.23 vs 0.03) and the
  illness (0.258 vs 0.203) falling with the SD, and the priors were written after it. P-1 and P-3 are mainly
  manipulation checks. P-2 tests on 10 fresh seeds and 100 generations a direction already seen on one smoke seed."
  The abstract needs no change.

### MAJ-3. The shipped `paper.pdf` is version 1

- **Location:** `paper.pdf`, and top-level `README.md` ("`paper.md` / `paper.pdf`: the paper").
- **Problem / evidence:** `pdftotext paper.pdf` shows "Version: draft 4, 2026-12-02". There is no §5d, no "Version 2"
  abstract paragraph and no v2 epistemic sentence. Anyone who reads the PDF gets version 1.
- **Fix:** Rebuild the PDF with `build/md2html.py` from the final paper.md before release.

---

## MINOR

### m-1. Two unlabelled numbers in §5d (both correct)
- **"At SD 0.01 the spread is flat at 0.03 from generation 20 on" (line 389).** There is no `traj_m01` key. I get
  0.017, 0.030, 0.032, 0.033, …, 0.033 by 10-generation bin. The late-half slope is −0.0002 per 10 generations
  [−0.0005, +0.0001], so it is indeed flat.
- **"Within the SD 0.1 arm the two go together across seeds" (line 381).** No key. I get r(s_sd_late, ill) = +0.94
  (m10), +0.89 (m03) and −0.13 (m01).
- **Fix:** Add `M.X.traj_m01` and `M.X.r_ssd_ill_within` to `b16_extra.py` and cite them. Optionally quote r = 0.94
  on 10 seeds.

### m-2. Illness at SD 0.1 is also still falling, but only the spread is flagged as a transient
- **Location:** §5d ("At SD 0.1 the spread is not at equilibrium") and §6 ("its load is measured on a spread still
  declining").
- **Evidence:** The m10 late-half illness slope is −0.0038 per 10 generations [−0.0049, −0.0028], negative in 10/10
  seeds (`check_v2.py`). P-2's 0.077 and the 39% gap share are therefore also 100-generation snapshots of a declining
  load.
- **Fix:** §6: "the spread and the illness are both still declining at generation 100". One clause in §5d.

### m-3. Abstract states mediation as fact; §5d calls it presumed
- **Location:** Abstract, line 57: "the spread and its illness cost are set by the mutation SD on s". Against §5d,
  line 381: "the spread is the presumed mediator".
- **Fix:** "the spread and the illness both fall as the mutation SD on s is lowered".

### m-4. Cross-batch comparison: the control offset is as large as the effect being called "close"
- **Location:** §5d, "Comparison with the main study".
- **Evidence:**
  - The s = v control differs between batches by +0.0038 [+0.0008, +0.0069] (`M.X.xbatch_ill_fv`; I get +0.0038
    [+0.0008, +0.0070]). Its CI excludes 0, but the text gives no CI.
  - The m10 − main sd4v illness difference is −0.005 [−0.018, +0.006].
  - The spread difference CI reaches −0.09, so "close to" holds only within a wide band.
  - The shortfalls against each batch's own control are 0.083 (b16 m10) and 0.092 (main).
- **Fix:** Give the control CI. Add: "the batches' controls already differ by about as much as the m10–main illness
  difference, so the unpaired comparison cannot resolve differences of that size."

### m-5. Batch 16 provenance (TIMELINE) rests on files that are not shipped; the smoke gate output is regenerated
- **Problem:** The TIMELINE batch 16 rows cite "git commit times and the PIT runner log". No runner log (`*.out`) or
  commit history is shipped anywhere in the repository, so the rows cannot be checked against runner logs. §5d states
  the freeze time and first-run time as fact.
- **What I could check:**
  - The rows are consistent with every shipped time stamp: prereg header 02:35:36, deviation A1 03:59:53 and
    withdrawn 04:00:29, results note scored 05:22:15.
  - Plausibility from `config.json` `minutes`: the 50 jobs sum to 181.4 job-minutes, in a 165.4-minute window
    (02:35:41–05:21:07). That needs slight overlap of jobs; it is plausible, but cannot be verified.
  - In queue order the jobs for seeds 8–9 start about 145 job-minutes in. This fits A1's statement that PIT had not
    reached them at 03:59.
- **Freeze timing:** The freeze commit falls in the same second as the prereg's "written from" time (02:35:36), and
  the first run starts 5 s later. That is possible only if the prereg was written and committed by one scripted
  command. Say so, or the timing looks wrong.
- **Smoke gate output:** `prereg/b16_smoke/README.md` says `mancheck_smoke_output.txt` was "regenerated from these
  files" after the review. It is therefore not the contemporaneous pre-freeze output that §5d's "It passed on the
  smoke runs" implies. (I regenerated it too, and it passes.)
- **Fix:**
  - Ship the PIT runner log lines (start and end per job) and `git log` for 8c2d6f0..f43081d, or phrase §5d as
    "freeze commit 02:35:36 per the authors' repository (not shipped)".
  - Mark the smoke output as regenerated in §5d.

### m-6. The batch 16 results note still carries the claims the paper withdrew
- **Location:** `prereg/b16_RESULTS.md`:
  - "paper 5's spread load is mutation load"
  - "mutation–selection balance on a single extrapolation locus"
  - "within 0.006 of perfect extrapolation"
- **Problem:** §8 points readers to the results notes. That is fine as a dated record, but it is unannotated.
- **Fix:** Add a dated note at the top: "superseded in wording by paper §5d after review v2-1 (M2, M3, m1)".

### m-7. Remaining stale metadata (m5 of the first review only partly done)
- **Top-level `README.md`:** still lists "the three pre-registrations" and has no version 2 or batch 16 entry.
- **`prereg/README.md`:** "TIMELINE.md: … the main study and both addenda". The batch 16 files (prereg, .sha256,
  deviations, results, `mancheck_b16.json`, `b16_smoke/`, `PREREG_CHECKLIST.md`) are not listed. Only a path note was
  added.
- **`repro/README.md`:** the title still lists only batch 1, addendum A and addendum B.
- **Epistemic box:**
  - "red-teamed twice … (review1, review2)" omits the two version 2 reviews and the verification pass.
  - "adds a third pre-registered test" conflicts with §8's "four pre-registrations"; say "a fourth pre-registration".
  - Say explicitly that batch 16 ran only on amd-3.
- **Version line:** says "draft 5", but this is the post-review draft (draft 6 per the responses).
- **Fix:** Update all of these.

### m-8. The launcher lineage and byte check depend on a file that is not shipped
- **What checks out:**
  - The j2b5 → j2b8 diff contains exactly the b10b `expR.Config2` fix, the `cfg_guard.install` call and the three
    arms. So the corrected description is accurate.
  - `b7_fv/log.csv` and `b8_fv/log.csv` are byte-identical (I ran `cmp` myself), and so is `gate_root/sd4v_fv`.
- **What cannot be checked:** `j2b7.py` itself is not shipped. A reader therefore cannot regenerate the b7 side or
  confirm "j2b7 = j2b5 + fix". Likewise, the first v2 review's `rederive.py` is cited ("this directory") but is not in
  `reviews/`.
- **Fix:** Ship `sim/j2b7.py` (unused by any scored run) and `reviews/review_v2_1_rederive.py`.

---

## NITS

1. §4.2, line 202: "so 'cannot trim' should read 'had not trimmed by generation 100'" is a meta-instruction left in
   the text, and the v1 sentence it refers to says "wider than the illness cost can trim", not "cannot trim". Edit
   line 198 directly: "…keeps the spread wider than the illness cost had trimmed by generation 100".
2. The smoke gate directories are named `*_b16s0`, but they used the `_smk` seed: 350278882, against 920332526 for the
   scored `_b16s0`. So there is no overlap with the scored runs. State this in `b16_smoke/README.md` to avoid the
   impression that scored seed 0 was previewed.
3. The smoke gate covered m10, m01 and fv only. PREREG_CHECKLIST item 4 asks for every manipulated arm and its
   control, which would add m03 and f0. The registered gate covers all five, so this is harmless, but it is a
   checklist deviation worth one clause.
4. P-4 and "the mean s stays calibrated at every mutation rate" are nearly guaranteed when founders start at 0.25 and
   SD 0.01 cannot move the mean far. The abstract could say "stays calibrated (as expected from calibrated founders)".
5. The §5d title "removes most of the spread load" is better as "…most of the illness shortfall". The spread
   attribution is the presumed mediation (m-3).

---

## Task 1: status of each first-review item

| Item | Status |
|---|---|
| M1 "confirms" | **Fixed correctly.** Abstract and §4.2 say "supports the mutational-supply part … under drift at k = 4", and the static-field case and the \|s\| < 0.125 reading are listed as untested. |
| M2 equilibrium / balance | **Fixed** in paper.md: no "equilibrium", "balance" or "settles" left except "not at equilibrium"; trajectory, slope and last row are reported; §6 bullet added. Not complete: the illness transient is not flagged (m-2), and §4.2 has a clumsy meta-sentence (nit 1). Still present in `b16_RESULTS.md` (m-6). |
| M3 transfer | **Fixed.** §5d retitled, abstract lead qualified, Reading says founders 0 were not re-run, cross-batch differences given with CIs. The control-offset CI is missing (m-4). |
| m1 residual load | **Fixed and correct:** `M.X.m01_minus_fv_ill` = +0.0063 [+0.0035, +0.0086], 9/10 (mine: +0.0063 [+0.0035, +0.0086], 9/10). |
| m2 frozen-before-runs | **Partly.** TIMELINE row and smoke files added. Runner log and commit history still not shipped, and the smoke output is regenerated (m-5). |
| m3 launcher | **Fixed and correct** (diff verified). j2b7 not shipped (m-8). |
| m4 founders not gated | **Fixed:** disclosed, and `M.X.founders` verified (s 0.25 / 0.25 / 0.25 / 0.25 / 0, s_sd 0). |
| m5 metadata | **Partly:** hardware sentence, run_hosts (50 rows, amd-3), §8, repro/README section and §6 done. Top-level README, prereg/README, box review list and version line are stale, and the PDF is v1 (MAJ-3, m-7). |
| m6 mediation | **Fixed in §5d.** Abstract still asserts it (m-3). |
| m7 deviation A1 | **Fixed.** |
| Nit 1 (P-4 tolerance) | Left as registered: acceptable. |
| Nit 2 (P-1/P-3 as checks) | **Fixed wrongly / incompletely:** P-2 is called "the informative test" without saying the smoke also showed it (MAJ-2). |
| Nit 3 (line endings) | **Fixed wrongly:** `.gitattributes` added, but 4 files are committed with non-registered (LF) bytes, which breaks `reproduce_numbers.py` (MAJ-1). |
| Nits 4, 5, 6 | **Fixed.** |

## Task 3: labels

- **Every bracketed label in the v2 text exists in `repro/numbers.txt`** (which agrees key-for-key with
  `numbers.json`) and supports its rounded number:
  - `D.amd3_files_identical`
  - `M.cells.{s_sd_late,ill,end_s}.*`
  - `C.runs.b16`
  - `M.mancheck`
  - `M.X.founders`
  - `M.contrasts.P-1..P-4`
  - `M.gap_share_exploratory.*`
  - `M.X.traj_m10`, `M.X.traj_main`, `M.X.late_slope_m10`, `M.X.last_row_s_sd_m10`
  - `M.X.m01_minus_fv_ill`
  - `M.X.xbatch_s_sd`, `M.X.xbatch_ill`, `M.X.xbatch_ill_fv`
- **Spot-checked from the logs with `check_v2.py`** (independent code and RNG; all agree to the printed precision):

  | Number | My value |
  |---|---|
  | P-1 | +0.1979 [0.1804, 0.2160], 10/10 |
  | P-2 | +0.0769 [0.0707, 0.0836], 10/10 |
  | P-3 | +0.0250 [0.0243, 0.0258], 10/10 |
  | P-4 | 0.2504 [0.2474, 0.2532] |
  | end_s | 0.2477 / 0.2515 / 0.2504 |
  | s_sd_late | 0.2303 / 0.0574 / 0.0324 |
  | ill | 0.2458 / 0.1881 / 0.1689 / 0.1627 / 0.2983 |
  | gap shares | 0.387 / 0.813 / 0.954 |
  | m01 − fv | +0.0063 [0.0035, 0.0086], 9/10 |
  | founders | as `M.X.founders` |
  | traj_m10 | 0.144 … 0.310 … 0.197, identical by bin |
  | traj_main | identical by bin |
  | late slope m10 | −0.0130, 10/10 negative |
  | last row m10 | 0.1973 |
  | xbatch spread | −0.0303 [−0.092, +0.016] |
  | xbatch ill | −0.0052 [−0.017, +0.006] |
  | xbatch fv | +0.0038 [+0.0008, +0.0070] |

- **Unlabelled numbers:**
  - "flat at 0.03 from generation 20 on" and the within-arm co-variation (m-1).
  - SD 0.1 / 0.03 / 0.01 (config values, acceptable).
  - "1200-step" (prereg).

## Task 4: provenance

- **Hashes:** all 10 files in `b16_spread_mutation.sha256` match after LF normalisation: 6 as raw bytes, 4 only via
  their CRLF form. The raw-byte mismatch of 4 files is MAJ-1.
- **run_hosts.csv:** 50 b16 rows, all amd-3. This agrees with `hosts: ["pit"]` in all 50 queue jobs and with the
  registered host.
- **TIMELINE:** internally consistent with the prereg, deviation and results-note time stamps and plausible from job
  minutes. It cannot be checked against runner logs, because none are shipped (m-5).
- **Smoke evidence:**
  - The byte identity of b7 vs b8 fv is confirmed.
  - The smoke gate re-runs as PASSED.
  - The smoke figures quoted in the prereg are reproduced from the shipped smoke logs.

---

## Verdict

**The science and the M1–M3 wording are now right.** Every batch 16 number, verdict, label and gate re-derives
exactly. The overclaims of the first v2 review ("confirms", "equilibrium", "mutation–selection balance", transfer to
founders 0) are gone from paper.md, and the remaining caveats are honest.

**MATERIAL items remain: yes, three, none of which needs new runs.**
1. **MAJ-1.** As shipped, the release cannot reproduce its numbers: `reproduce_numbers.py` aborts on the
   `mancheck.py` hash. This was caused by the line-ending "fix".
2. **MAJ-2.** The new disclosure calls P-2 "the informative test" but leaves out that the pre-freeze smoke already
   showed P-2's direction.
3. **MAJ-3.** The shipped PDF is version 1.

**Version 2 is not ready to publish as shipped.** It becomes ready once MAJ-1 to MAJ-3 are fixed. Those fixes are
mechanical (restore bytes or normalise the hash check, one disclosure sentence, rebuild the PDF), and they should be
checked on a clean checkout of the release. The minor items (m-1 to m-8), especially the stale READMEs, the
unlabelled numbers and the illness transient, should be fixed in the same pass but do not block publication on
their own.
