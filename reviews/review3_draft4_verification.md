# Red-team review 3: verification of draft 4 (paper.md, 2026-12-02)

**How I checked it.** I ran `reproduce_numbers.py` on a scratch copy. Its output is byte-identical to the shipped `repro/numbers.txt`.

Scripts of my own on the shipped CSVs re-checked these claims:
- 60/60 Intel runs have the same number of rows as their AMD twins. The only columns that differ are E, eta and etaH, by at most 2.3e-7 relative.
- `sd4s_f0` and `sd2s_f0` are byte-identical in log.csv and diag.csv for all 10 seeds.
- The three `determinism_check` reruns are byte-identical (log.csv and diag.csv, full length) to their originals: two ran on amd-1 and one on amd-2. Only `minutes` and `peak_ram_gb` differ in config.json.
- `run_hosts.csv` has 403 rows:
  - main study: amd-1 55, amd-2 45
  - addendum A: amd-1 122, amd-2 78
  - addendum B: amd-3 16 (seeds 1, 3, 6 and 8 only), amd-1 13, amd-2 11
  - intel-1: 60
  - amd-3 reruns: 3
  - Its non-Intel run names equal the `runs/j2live` directories.
- All 9 registered addendum B hashes match, including the 3 queue files that are now shipped. sim2.py and j2live.py match `b1_batch1.sha256`.

I read `sim2_b5.py` (`_sense`, `_sd_food`, `_sd_drift`, type-map init, `io_lastbite`) and `j2b5.py` (`M_SD`, fixed-s arms) but ran no simulator.

## 1. Review-2 items

| Item | Status | Where |
|---|---|---|
| M1 (inert static delay) | **Fixed** | §2 l.82–90. Abstract l.54–57. §4.2 l.159–165 ("exact by construction"; −0.0014 = the same set-up difference as B-2). §4.2 l.179–181. §5c (i) and X-1. §6. Correction C1. |
| M2 (cells-of-error framing) | **Fixed** | §4.3 table l.198–202. The new label [X.sd4v_f0_minus_sd2v_f0_ill] l.209–210. The hypothesis is restated and marked post hoc. The k = 8 text is replaced (l.220–223). Correction C2. |
| M3 (registered rules) | **Fixed** (quote nit below) | §5c l.295–312: the registered rules and their outcomes are given, then a separately labelled post hoc reading. Abstract: "*Exploratory:*" l.58. B-4 is printed as −0.0024 [−0.0044, −0.0003], 2/10. Correction C3. |
| m1–m6 | Fixed | m1: note added to responses_review1. m2: §6 l.322–324. m3: §5b l.273–274. m4: READMEs, run_hosts, queues, TIMELINE. m5: D.amd3_files_identical. m6: §4.2 l.181–184. |
| Nits | Fixed | X-1 levels now cite B.ill.\*. Labels added for 0.077, 0.005/0.003 and 0.0014. C.runs is split. |
| (M3 / m4 residue) `prereg/b1b_RESULTS.md` | **Not fixed** | Still headed "Reading (by the registered reading rules)". Still says "A 4-step-stale percept of a static field costs nothing", "half-time misreading by one cell", and "stale static field" for X-1. Review 2 M3 named this file. Nothing in it points to the corrections, and `prereg/README.md` lists it without comment. |

## 2. Findings

### MATERIAL
None.

### MINOR
1. **Garbled duplicate sentence in §4.2 (l.184–186).** The text reads "…lowering the mutation SD. the mutational supply on s (SD 0.1 per birth) keeps the population spread wider than the illness cost can trim. We did not test this, for example by lowering the mutation SD." This is a leftover from the rewrite. Delete the second copy.
2. **The §4.2 mechanism formula is wrong for its context.** The text says "percept shift k·(s − v) under half a cell". It appears in the static-field paragraph, and the paper defines v = 0.25 throughout. Read literally, the formula says that individuals with s ≈ 0 misread in a static field, which is the opposite of the claim. Write k·s for the static field. The general form is k·s − (cells drifted in k steps), which equals k·(s − v) only at k = 4 and k = 8 under drift. The arithmetic is otherwise right: |s| < 0.125 at k = 4, so with a within-population SD of 0.20 about half the individuals fall outside if s is roughly normal. The §4.3 numbers (0.125 and 0.0625, against mutation SD 0.1 = `M_SD`) are correct.
3. **The §2 percept description leaves out an undelayed food-type input.** The configs set `io_lastbite` with `eat_here`. Each agent therefore gets the current type sign (+1/−1) of the plant it bit on the previous step (`sim2_b5.py` l.2072–2074, input l.1323). The paper says "Everything else (energy, illness, other agents) is current", which does not mention it. The §4.3 "at chance" cells describe only the delayed channel. Mention this input in §2. In §4.3 say "the delayed cue is at chance". It may also bear on why cue regimes that differ this much cost about the same.
4. **`b1b_RESULTS.md` is uncorrected** (row above). Add a dated pointer at its top to `b1b_deviations.md` C1–C3, or note the problem in `prereg/README.md`.
5. **The sd2v CI does not match its label.** §4.3 l.204 prints "0.300 [0.095, 0.539] [X.sd2v_end_s]". numbers.txt gives [0.093, 0.542], and F.end_s.sd2v gives [0.096, 0.544]. The printed interval is a stale draft-2 value.
6. **`TIMELINE.md` overstates what the shipped files let a reader check.** It says the shipped hash and queue files let a reader check that "the scored code and arms are the registered ones". That holds only for addendum B. The registered `b1_queue.py` and `b1a_queue.py` are not shipped, so the arms of the main study and addendum A cannot be checked this way. `reproduce_numbers.py` also does not check the queue, sim2.py or j2live.py hashes; I checked them by hand and they match. In addition, the clocks are mixed: TIMELINE uses "US Central, dispatching machine", while b1b_RESULTS uses the "PIT clock".

### NIT
- **The §5c rule quotes are not word for word.** Rule 1 leaves out "in paper 5 §4.2" ("the static k = 4 excess ~~in paper 5 §4.2~~ is mainly spread load") with no ellipsis. Rule 2 matches the prereg exactly. C3 in `b1b_deviations.md` paraphrases rule 2 inside quotation marks ("B-4, B-5 and B-6 HIT → …").
- **Two §5c CI bounds are rounded wrongly.** B-3 lower bound: 0.0395 prints as 0.039, not 0.040. B-6 upper bound: 0.00549 prints as 0.005, not 0.006.
- **"Plateau" is no longer defined.** §4.3 l.213 ("Continuous drift would remove the plateau") and §5c l.308 use it, but draft 4 removed the cells-of-error definition. Either define it in cue terms (for every s in [0, 0.5] the k = 2 cue is never exact) or drop the word.
- **The §2 type-map wording is slightly loose.** "never changes" should say "fixed in static arms; rolled with the field under drift". The delayed channel 8 (`qual`, which carries plant amount) is also delayed. No agent reads it, because no eye_qual parts can arise (`p_innov` 0, `newsense_at` −1). So "eating and regrowth do not enter the percept" is true in effect.
- **Two "exact" statements need softening.** §5c "equals the cost of drift itself" would be better as "matches": the values are 0.01191 and 0.01187. §4.2 "gives the same −0.0014" is the same kind of match (B-2 −0.00143 against −0.00139).
- **The version line is out of date.** "draft 4 … adds §5b and addendum B": these were added in draft 3.
- **One label does not support its number** (this predates draft 4). §4.1 "All 10 seeds end between 0.22 and 0.37 [F.end_s.sd4v]" should cite X.arms.sd4v.end_s_per_seed.
- **The header's amd-3 determinism claim applies to j2live, not j2b5.** The amd-3 check used addendum A (j2live) jobs. No shipped run pair compares j2b5 on amd-3 with j2b5 on another host. The prereg's j2b5 = j2live claim covers this, but the wording "for this simulator" goes slightly further than the evidence.

## 3. Checks that passed
- **§2 percept:** st_mask sets `F[0] = 1 − 2·ptype_map` with no amount. fog zeroes `Bf[0]`. The type map gets 0 smoothing passes with st_mask. Drift rolls plant, plantN, cap, ptype_map and quality by +1 in x when t % 4 = 0, before sensing; `st_good` does not move. The delayed planes are sampled at x − s·k with linear interpolation, and s is clamped to [−1, 2].
- **Cue regimes in the §4.3 table:**
  - k = 4: exactly one drift step falls in every 4-step window, so s = 0 reads a neighbour and s = v is exact.
  - k = 2, s = 0: the field has moved 0 or 1 cells, half the time each, so the agent reads its own cell or a neighbour; right about 75% of the time.
  - k = 2, s = 0.25: the agent reads 0.5·own + 0.5·neighbour on every step, in both drift phases. That is never the wrong sign, and 0 when the two differ (about half the cells).
  - k = 8, s = v: exact.
- **Labels:** all 80 bracketed labels exist in numbers.txt. Every number in the rewritten passages matches its label, apart from minor 5 and the nits above.
- **Verdicts:** no frozen verdict (SD-1..7, A-1, A-2, B-1..6) changes.

**Verdict: nothing MATERIAL remains (no).** Draft 4 fixes M1–M3 and m1–m6 correctly. What remains is minor text cleanup: the duplicate sentence and the k·(s − v) formula in §4.2, the §2 input left out, b1b_RESULTS.md, and one stale CI.
