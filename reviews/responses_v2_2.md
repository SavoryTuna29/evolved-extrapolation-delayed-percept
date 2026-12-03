# Responses to red-team review v2-2 (draft 6 → draft 7)

- **MAJ-1:** accepted.
  - The `.gitattributes` "fix" was wrong and is removed.
  - `reproduce_numbers.py` now accepts a file whose raw, LF-normalised or CRLF bytes match the registered hash, and
    records the form in `C.sha.*.match`; repro/README explains this.
  - Verified by running the script on a clean `git archive` export of the release commit.
- **MAJ-2:** the disclosure now states that the smoke (one seed, about 15 generations) already showed both the spread
  and the illness falling with the SD. P-2 is described as testing that direction on 10 fresh seeds and 100
  generations.
- **MAJ-3:** paper.pdf is rebuilt from draft 7.
- **m-1:** M.X.traj_m01 and M.X.r_ssd_ill_within added and cited (r = 0.94 within SD 0.1).
- **m-2:** the illness slope (M.X.late_slope_ill_m10) is added in §5d. §6 says both spread and illness are still
  declining.
- **m-3:** the abstract no longer states mediation ("both fall as the SD is lowered").
- **m-4:** the control-offset CI is given, with the sentence that the unpaired comparison cannot resolve differences
  of that size.
- **m-5:** §5d now says "according to the authors' repository and the PIT runner log", and that writing, hashing and
  committing were one scripted command. The runner logs are shipped (`prereg/runner_logs_v2/`). The smoke gate
  output is marked as regenerated.
- **m-6:** b16_RESULTS.md has a dated superseded-wording note.
- **m-7:** top-level README, prereg/README, repro/README, the epistemic box ("fourth pre-registration", amd-3 only,
  the version 2 reviews) and the version line (draft 7) are all updated.
- **m-8:** `sim/j2b7.py` is shipped, as are both reviewers' scripts (`reviews/review_v2_1_rederive.py`,
  `reviews/review_v2_2_check.py`).
- **Nits:**
  1. §4.2 is edited directly.
  2. The smoke seed is stated in b16_smoke/README.
  3. The smoke gate's arm coverage is stated in §5d and the README.
  4. "As expected from calibrated founders" added.
  5. §5d retitled to "illness shortfall".
