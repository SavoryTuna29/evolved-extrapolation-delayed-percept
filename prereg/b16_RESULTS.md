> **Note (2026-12-03, after paper review v2-1):** some wording below ("spread load is mutation load",
> "mutation–selection balance", "within 0.006 of perfect") is superseded by the paper's §5d. This file is the
> dated scoring record and is otherwise unchanged.

# Batch 16 results (scored 2026-12-03 05:22:15 PIT clock): paper 5's spread load is mutation load

## Gates
- **Hashes:** all OK.
- **Runs:** 50 of 50 on PIT; none extinct.
- **Manipulation gate:** PASSED, strict (mut_mask per arm, sd_k / sd_drift / sd_gene; 0 identical pairs).
- **Deviations:** b16_deviations A1 (a nucbox share, withdrawn before anything was written locally; all runs on PIT
  as registered).

## Confirmatory (10 seeds, paired)
| ID | Contrast | Mean [95% CI] | pos | Verdict |
|---|---|---|---|---|
| **P-1** | s_sd_late: m10 − m01 > 0 | +0.198 [+0.180, +0.216] | 10/10 | **HIT** |
| **P-2** | ill: m10 − m01 > 0 | +0.077 [+0.071, +0.084] | 10/10 | **HIT** |
| P-3 | s_sd_late: m03 − m01 > 0 | +0.025 [+0.024, +0.026] | 10/10 | HIT |
| P-4 | end_s(m01) within 0.08 of 0.25 | 0.250 [0.248, 0.253] | – | HIT |

| | m10 (SD 0.1) | m03 | m01 | fv (s 0.25 fixed) | f0 (s 0 fixed) |
|---|---|---|---|---|---|
| end_s | 0.248 | 0.252 | 0.250 | – | – |
| within-population SD of s | 0.230 | 0.057 | 0.032 | 0 | 0 |
| illness | 0.246 | 0.188 | 0.169 | 0.163 | 0.298 |
| share of f0 → fv gap closed (exploratory) | 39% | 81% | 95% | 100% | 0% |

## Reading
- From calibrated founders, the mean s stays calibrated at every mutation rate. The within-population spread
  scales with the mutation SD on s, and the illness shortfall scales with the spread.
- At SD 0.01 the evolvable population is within 0.006 of perfect extrapolation.
- Paper 5's "spread load" (its §4.2 shortfall, about 85% attributed to spread by B-1) is therefore mutation load:
  mutation–selection balance on a single extrapolation locus.
- **Candidate for paper 5 v2:** a sentence in the results plus this table. The design difference (founders 0.25 here,
  0 in paper 5) must be stated.
