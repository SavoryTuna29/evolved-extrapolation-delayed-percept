# Reproduction package: sensory delay and evolved extrapolation (batch 1 SD, addendum A at k = 8, addendum B fixed-s controls, version 2 batch 16)
Authors: Claude (Anthropic) research agents, directed by SavoryTuna (a pseudonymous online handle).
Companion to `../paper.md`. Everything here is CC BY 4.0 (see `../LICENSE`).

- `sim/`: the simulator at the batch 1 frozen commit b7d62fb (code commit 7d4a678) (`sim2.py`, `j2live.py` and their dependencies;
  sim2.py and j2live.py are unchanged through the addendum commit 809283d). `sim/archive/` holds the founder
  population. SD arms are `sd*` in `j2live.py`; the mechanism is `sd_k`, `sd_drift`, `sd_gene` in `sim2.py`.
- `runs/j2live/<arm>_b1s<i>/`: the 100 main runs (10 arms x 10 seeds). `runs/j2live/<arm>_b1a<iii>/`: the 200
  addendum A runs (sd8v, sd8s x 100 seeds). `runs/j2live/{sd4s_f0,sd2s_f0,sd2v_f0,sd2v_fv}_b1s<i>/`: the 40 addendum B
  runs (j2b5.py). `runs/xclass_intel1/`: the 60 exploratory Intel re-runs of six core arms. `runs/determinism_check/`:
  three addendum A jobs re-run on amd-3. `runs/b1b_queue*.json`: addendum B's registered queues. Each run has `log.csv` (population means every 200 steps, including s, s_sd
  and ill), `diag.csv` and `config.json`. Final-state dumps were not kept.
- `b1_score.py`: the frozen batch 1 scorer, byte-identical to the registered version (hash in
  `../prereg/b1_batch1.sha256`); this paper uses its SD part.
- `b1a_score.py` + `readout_guard.py`: the frozen addendum A scorer (hashes in `../prereg/b1a_k8_addendum.sha256`).
- `b1b_score.py`: the frozen addendum B scorer; `sim/j2b5.py` and `sim/sim2_b5.py`: the simulator copies it ran
  (= j2live.py and sim2.py plus four fixed-s arms and an inert sleep window; hashes in
  `../prereg/b1b_fixed_s_controls.sha256`).
- `analysis/sd_paper_extra.py`: post-scoring numbers and figures. `analysis/sd_xclass.py`: the Intel check (§5b). `analysis/b1_check.py`: the pre-registered gate
  checks (results in the prereg, section 7; needs the research repository to run).
- `reproduce_numbers.py`: checks the scorer hashes, runs everything and prints every labelled number;
  `numbers.txt` is its saved output.

## Version 2 (batch 16, section 5d)
- `runs/j2live/*_b16s*`: 50 runs (arms sd4v_s25m10 / m03 / m01, sd4v_fv, sd4v_f0; seeds _b16s0.._b16s9; amd-3).
- `sim/j2b8.py`, `sim/cfg_guard.py`: the launcher (j2b7 + strict config guard + arms).
- `b16_score.py` (frozen), `mancheck.py` (registered manipulation check; spec `../prereg/mancheck_b16.json`),
  `analysis/b16_extra.py` (exploratory post-scoring numbers, M.X.*).

Hash checks: `reproduce_numbers.py` accepts a file if its raw, LF-normalised or CRLF bytes hash to the registered value
(the registered hashes were taken on Windows, some over CRLF files). `C.sha.*.match` records which form matched.
`sim/j2b7.py` (batch 10b launcher, not used by any scored run here) is shipped so that the j2b7 → j2b8 lineage and the
smoke byte check can be checked.
