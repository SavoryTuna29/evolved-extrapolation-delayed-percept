# Responses to red-team review v2-1 (draft 5 → draft 6)

The review re-derived every batch 16 number exactly; all items were wording, metadata or disclosure. All were accepted.
- **M1:** "confirms the mechanism hypothesis" is replaced by "supports the mutational-supply part ... under drift at
  k = 4" in the abstract and §4.2. The static-field case and the |s| < 0.125 reading are stated as not re-tested.
- **M2:** "equilibrium", "settles" and "mutation–selection balance ... cannot trim" are removed. §5d reports the
  trajectory (M.X.traj_m10, M.X.traj_main), the late slope (−0.013 per 10 generations, 10/10 seeds negative;
  M.X.late_slope_m10) and the last-row spread (0.20). §4.2's "cannot trim" is qualified. A §6 bullet is added.
- **M3:**
  - §5d retitled.
  - Abstract lead: "from calibrated founders, the spread and its illness cost are set by the mutation SD on s".
  - Reading: "supports the hypothesis that the §4.2 shortfall is mostly mutation load; founders 0 not re-run".
  - The cross-batch comparison is given as unpaired differences with CIs, plus the control difference
    (M.X.xbatch_*).
- **m1:** the residual load is added as M.X.m01_minus_fv_ill, +0.006 [+0.004, +0.009], 9/10, and "most, not all" is
  stated.
- **m2:** TIMELINE gains a batch 16 section: freeze commit 02:35:36, first run 02:35:41. The smoke evidence is shipped
  in prereg/b16_smoke/: the byte comparison j2b7 vs j2b8 fv, the gate runs, the spec and the gate output.
- **m3:** the launcher lineage is corrected (j2b7 = j2b5 + the batch 10b config-class fix). The byte check is named.
- **m4:** the founders are checked from the first log row (M.X.founders). §5d discloses that the gate does not cover
  them.
- **m5:**
  - Hardware sentence updated.
  - run_hosts.csv: 50 rows, amd-3.
  - §8 and repro/README updated.
  - §6 bullet added.
- **m6:** a mediation sentence is added (the SD is manipulated; the spread is the presumed mediator).
- **m7:** deviation A1 is named in §5d.
- **Nits:**
  1. P-4 is left as registered.
  2. P-1 and P-3 are described as manipulation checks and P-2 as the informative test.
  3. `.gitattributes` (`* -text`) is added so that checkouts keep the registered bytes.
  4. "by construction / by definition" is added in the table.
  5. Runs matched by generation, so the late windows differ in steps: added.
  6. prereg/README path note added.
