# Responses to red-team review 1 (draft 1 -> draft 2, 2026-12-02)

*Note added for draft 4:* the M3 row below describes draft 2. Addendum B later showed that the plateau does not
explain "about half" of the k = 2 cost, and review 2 showed that the cells-of-error framing does not fit this model;
see `responses_review2.md`.

No numeric mismatch was found; every response below is a change of text, labels or added exploratory numbers.
All added numbers are printed by repro/reproduce_numbers.py (analysis/sd_paper_extra.py, labels X.*).

| Item | Response |
|---|---|
| M1 post hoc under "pre-registered" | Abstract split into "Pre-registered results" (SD-1..7, A-1/A-2) and "Exploratory (post hoc)". Title no longer carries the post-hoc recovery share; it now claims only the registered result (population mean tuned). §4.1 and §4.2 mark the exploratory parts. Registered headline (SD-6/SD-7 stakes) leads the abstract again, as b1a_k8_addendum.md §4 requires. |
| M2 SD-5 / SD-3 attribution | Fixed in the abstract and §3: SD-3 missed on static k = 8; SD-5 missed because k = 8 error > k = 4 error, the k = 2 → 4 step went the predicted way; the per-seed error mostly measures spread (addendum k = 8 error 0.315 [X.addendum_sd8v_abs_err]). |
| M3 k = 2 explanation | §4.3 rewritten: flat plateau (mean error 0.5 cell for s in [0, 0.5]), sd2v mean s 0.300 [0.095, 0.539] reported, 6/10 seeds in the plateau, the plateau explains about half the observed cost, spread load named as a hypothesis; limitations no longer say "explains". Tests (continuous drift, fixed-s k = 2 arms) named. |
| M4 run length | §2: runs stop at mean generation 100, 4,371-12,112 steps [X.t_end_all]; example arm means; contrasts are generation-matched. "A quarter of the run" now gives generations and steps. |
| M5 static arms / by construction | §3 and §4.2 state that SD-6 and SD-7 differ by −0.0014 [X.fv_minus_sd0v_ill] and count nearly the same fact; the s = v arm being slightly below no-delay is stated as unexplained. Exploratory spread-load evidence added: sd4s − fv +0.067, sd4s − sd0s +0.077, sd2s − sd0s +0.042, recovery vs spread r = −0.94 (−0.90 without the most spread seed; the reviewer's "driven largely by seed 2" is softened by this). Missing static fixed-s arm added to limitations. |
| M6 PENDING / provenance | §5b is filled when the intel-1 runs land (before the draft goes to the lead). prereg/run_hosts.csv (from the queue logs: 300 runs, amd-1 177, amd-2 123) shipped; limitation added that config.json records no host. This review and these responses are in reviews/. |
| m1 static cells | Abstract now says static k = 4 stayed near 0 and static k = 8 ended at 0.105 (SD-3 MISS). |
| m2 SD-5 metric | "mean over seeds of \|end_s − 0.25\|" in the table and §4.3. |
| m3 k = 8 only the mean | Abstract and §5: illness 0.016 higher with drift at k = 8 [X.addendum_v_minus_s_ill]; spread equals static (0.56 vs 0.54). |
| m4 pilot informed SD-2 | Stated in §3. |
| m5 deviations ruling | Dated note appended to prereg/b1_deviations.md. |
| m6 0.293 "unshifted percept" | Now "close to k = 4 with s = 0 (no k = 8 fixed-s arm)", and higher than static k = 8 (0.276). |
| m7 ill bookkeeping | §2 describes the readout exactly (unweighted mean of per-row 200-step rates). |
| Nits (labels) | Levels now cite F.ill.*; [F.extinct.*]; frac_near_v cited via A.new.*; unlabelled numbers labelled (F.ill.sd2v, F.ill.sd8v, F.pop.sd8v, X.arms.sd2s.s_sd_late, X.arms.sd4v_fv.ill_late); the registered band [0.15, 0.35] quoted. |
| References | Lim & Choe pages added. |
