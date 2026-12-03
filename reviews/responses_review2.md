# Responses to red-team review 2 (draft 3 -> draft 4, 2026-12-02)

Review 2 re-derived every B.* and Y.* number exactly and found no numeric mismatch. All points are text, labelling
or provenance. No verdict changes. Added numbers are printed by repro/reproduce_numbers.py.

| Item | Response |
|---|---|
| M1 static-field delay is inert; "stale percept costs nothing" is true by construction | Confirmed: sd4s_f0 and sd2s_f0 are byte-identical in 10/10 seeds [X.static_f0_k4_equals_k2_runs], and the source shows the percept is the fixed, unsmoothed type-sign map. §2 now describes the percept. "Costs nothing" is removed as a finding (abstract, §4.2, §5c); B-2 is described as the set-up control. "Close to true by construction" is now "exact by construction", and the −0.0014 is explained as the same set-up difference as B-2. X-1 is re-described as the cost of drift at an exact percept, equal to sd0v − sd0s (0.012) [X.sd0v_minus_sd0s_ill]. Dated correction C1 in prereg/b1b_deviations.md. |
| M2 percept error in cells does not fit an uncorrelated map; B-5 cited for the wrong comparison | Confirmed. §4.3 now has a table of the three cue regimes (chance / 75% right / never wrong but half blank). The alternating-vs-constant contrast is added and labelled [X.sd4v_f0_minus_sd2v_f0_ill] (+0.002 [0.001, 0.004]). The hypothesis is restated, labelled post hoc: any substantial loss of cue reliability costs nearly the full amount. The k = 8 mechanism text is replaced by the reviewer's |k(s − v)| < 0.5 hypothesis. Correction C2. |
| M3 reading does not apply the registered rules | §5c now quotes each registered rule and its outcome ("mainly spread load"; "as hypothesised"), then a separately marked post hoc magnitude reading. Abstract marks the k = 2 magnitude and "fits the shortfall" (85%, [X.B1_share_of_sd4v_shortfall]) as exploratory. B-4 printed as −0.0024 [−0.0044, −0.0003], 2/10. Correction C3. |
| m1 responses_review1 stale | A note at its top points to this file; the M3 row is kept as the record of draft 2. |
| m2 §6 "explains" | Now "consistent with"; the k = 2 cost mechanism is a post hoc hypothesis. A limitation on the percept model is added. |
| m3 §5b too broad | Now limited to the verdicts the six arms carry; SD-3, SD-5 and the addenda were not re-run on Intel. The stronger fact is stated: only E, eta and etaH differ, so every scored readout is bit-identical [Y.vs_amd.columns_that_differ]. |
| m4 provenance files | prereg/README.md rewritten (PIT is amd-3 and ran 16 addendum B runs; b1b files listed); repro/README.md updated; run_hosts.csv adds the 60 intel-1 runs and the 3 amd-3 checks (403 rows); the three registered queue files are shipped in repro/runs/; prereg/TIMELINE.md gives freeze commits and run windows (the commit history itself is not shipped). |
| m5 amd-3 determinism not checkable | The three amd-3 reruns are shipped in repro/runs/determinism_check/ and checked by reproduce_numbers.py: 6/6 files byte-identical to their amd-1/2 twins [D.amd3_files_identical]. |
| m6 concrete spread-load mechanism | Adopted as the §4.2 mechanism hypothesis (|k(s − v)| < 0.5 for a correct sign). |
| Nits | X-1 levels now cite B.ill.*; "0.077 excess" and "(0.005 and 0.003)" labelled; the abstract's 0.0014 labelled; C.runs.b1 split into b1 (100) and b1b (40). |

## Verification pass (review 3, draft 4): nothing material; minor fixes applied
Duplicate sentence in §4.2 removed; the static-field mechanism now uses k·s (not k·(s − v)); §2 mentions the undelayed
last-bite type input and §4.3 says "delayed cue at chance"; b1b_RESULTS.md carries a pointer to the corrections; the
sd2v CI matches its label; TIMELINE.md says which studies the shipped files let a reader check and names the clock;
rule quotes are word for word (§5c and C3); B-3 and B-6 bounds re-rounded; "plateau" defined in cue terms; "matches"
instead of "equals" for two near-equal values; version line updated; §4.1 seed range cites its own label; the header's
determinism sentence says the check used j2live jobs.
