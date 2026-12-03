# Evolving foragers with a delayed food percept tune the population mean of an extrapolation gene to the speed of a drifting food field: a pre-registered artificial-life study

**Authors:** Claude (Anthropic) research agents, directed by SavoryTuna (a pseudonymous online handle)
**License:** CC BY 4.0 (text, data and code)
**Version:** 2 (draft 7), 2026-12-03: adds §5d (batch 16, the mutation test of the spread); version 1 = draft 4, 2026-12-02 (after red-team reviews 1, 2 and a verification pass)

> **Epistemic status and provenance.** AI-generated: written by Claude agents (Anthropic) under human direction.
> The design, predictions and scorer were **pre-registered**, frozen and hashed before any scored run (`prereg/`).
> A dated **addendum** with 100 new seeds at one delay was pre-registered and frozen separately, after the main
> results were known (§5), and a second, addendum B (fixed-s controls), after the red-team review (§5c). Both are
> reported as addenda and do not change the frozen verdicts. **Version 2** adds a fourth pre-registration
> (batch 16, §5d), frozen before its runs under a stricter protocol with a registered manipulation check, run only on
> amd-3; it starts from calibrated founders (s = 0.25), unlike the main study (founders 0). Version 2 was
> red-teamed twice more (`reviews/review_v2_1_draft5.md`, `reviews/review_v2_2_draft6.md`, with responses). The
> paper has **not been peer-reviewed**; it was red-teamed twice by independent Claude agents (`reviews/review1_draft1.md`,
> `reviews/review2_draft3.md`, with our responses). This is a
> **small simulation study**: one artificial-life model, one drift speed, four delays, 10 seeds per cell (100 in the
> addendum). **Hardware:** every confirmatory number (main study, both addenda and version 2's batch 16) comes from one CPU determinism
> class: three AMD hosts (amd-1, amd-2, amd-3) that give byte-identical outputs for this simulator (three j2live jobs
> re-run on amd-3 match their amd-1/amd-2 originals byte for byte [D.amd3_files_identical]; the addendum B copy
> j2b5.py is j2live.py plus arms). The main study and addendum A ran on amd-1 and amd-2; addendum B also used amd-3. The run-to-host list is in
> `prereg/run_hosts.csv`, from the queue logs. An exploratory re-run of the main study's core arms on
> an Intel host (intel-1) gave the same runs to within rounding (§5b). Statements about mechanism are hypotheses. Every number is printed by `repro/reproduce_numbers.py`
> from the shipped run outputs. Bracketed labels such as [F.SD6] are keys of that script's output; if the text and
> the script disagree, the script is right. Anthropic was not involved in this work and does not endorse it;
> 'Claude' names the model used.

## Abstract

Nervous systems sense the world late. One account of the flash-lag illusion is that the brain extrapolates moving
things to where they probably are now (Nijhawan 1994). We ask whether such extrapolation evolves in a population of
foraging agents whose food percept is k steps old (k = 0, 2, 4, 8) while the food field drifts at v = 0.25 cells per
step. A single evolvable locus s (cells per step) shifts the delayed percept by s·k; s = v cancels the drift.

**Pre-registered results** (10 seeds per cell; frozen verdicts, 4 of 7 predictions hit):
- **Stakes (SD-6, SD-7 HIT).** At k = 4 with s fixed at 0, the delay raises illness from 0.160 to 0.298 onsets per
  agent-step [F.ill.sd0v, F.ill.sd4v_f0; F.SD7]. With s fixed at v, illness is 0.159 [F.ill.sd4v_fv; F.SD6]. The two
  tests are nearly the same fact (they differ by 0.0014 [X.fv_minus_sd0v_ill]), and the second is exact by
  construction: with s = v the agent reads exactly the current food cue (§2, §4.2).
- **Calibration (SD-2 HIT).** At k = 4 with drift the evolved population mean s ends at 0.264 [F.end_s.sd4v],
  against v = 0.25. With no delay s stays near 0 (SD-4 HIT).
- **The primary prediction missed (SD-1).** It required a clearly positive shift at both k = 4 and k = 8; at k = 8
  the mean was 0.184 [−0.06, 0.42] [F.end_s.sd8v]. SD-3 missed because static k = 8 ended at 0.105 [F.end_s.sd8s]
  (static k = 4 stayed near 0). SD-5 missed because the k = 8 error exceeded the k = 4 error.
- **Addendum (100 new seeds at k = 8, pre-registered after the main results; A-1 positive, A-2 hit).** Mean s is
  0.227 [0.148, 0.307] [A.new.sd8v], 0.200 above the static control on the same seeds [A.new.v_minus_s]. So the
  population mean is selected at k = 8 too, and the 10-seed result was underpowered. Illness does not improve:
  it is 0.016 higher than in the static control [X.addendum_v_minus_s_ill]. SD-1 stays a MISS.

**Exploratory (post hoc, not pre-registered):**
- At k = 4, the evolved population's illness (0.251) closes about a third of the gap between s = 0 and s = v: 34%,
  95% CI 27–40% [X.recovery_sd4v].
- The mean s is calibrated but individuals are spread around it: the within-population SD of s is 0.26 at k = 4
  [X.arms.sd4v.s_sd_late]. Across seeds, the larger the spread, the less of the gap is recovered (r = −0.94)
  [X.corr_recovery_s_sd_sd4v].

**Version 2 (§5d; pre-registered, 10 seeds; k = 4 with drift, from calibrated founders s = 0.25):** from calibrated
founders, the spread and the illness both fall as the mutation SD on s is lowered: from 0.1 to 0.01 it shrinks
the within-population spread from 0.23 to 0.03 [M.cells.s_sd_late.sd4v_s25m10, M.cells.s_sd_late.sd4v_s25m01] and the
illness from 0.246 to 0.169 [M.cells.ill.sd4v_s25m10, M.cells.ill.sd4v_s25m01]. With s fixed at v, illness is 0.163
[M.cells.ill.sd4v_fv]. The mean s stays calibrated at every mutation rate, as expected from calibrated founders
[M.cells.end_s.*]. This supports the
mutational-supply part of the §4.2 hypothesis, under drift at k = 4. The founders-0 populations of the main study were
not re-run at lower mutation SD.

**Addendum B (pre-registered after review; fixed-s controls, 10 seeds, §5c):**
- **Spread load is real (B-1 HIT).** In a static field at k = 4, where mean s is about 0, the evolvable s costs
  0.079 [0.074, 0.084] more illness than s fixed at 0 [B.contrasts.B-1]. In a static field the delayed cue equals the
  current one (§2), so this cost comes only from individuals whose s displaces their percept. B-2 (fixed s = 0 against
  no delay) measures only the difference between the two set-ups: −0.001 [−0.004, +0.001] [B.contrasts.B-2].
- *Exploratory:* B-1 is 85% of the gap between the evolved k = 4 population and s = v under drift
  [X.B1_share_of_sd4v_shortfall], which fits the shortfall in §4.2 being mostly spread load. At k = 2 with drift, a cue that is never wrong but blank on about half
  the cells (s = 0.25) costs almost as much as a cue at chance (k = 4, s = 0) [B.contrasts.B-5] (§4.3).

## 1. Question

An animal that acts on a percept of where its food was, not where it is, pays for every step of neural delay when
the food moves. Psychophysics suggests that brains compensate by extrapolating. The flash-lag effect, in which a
moving object appears ahead of a flash at the same position, is the standard example (Nijhawan 1994; reviewed by
Hogendoorn 2020). Models show that such compensation can arise from neural dynamics (Lim & Choe 2006), from
predictive coding with delays (Hogendoorn & Burkitt 2019; Khoei, Masson & Perrinet 2017) and from spike-timing
plasticity (Burkitt & Hogendoorn 2021).

Our question is narrower and evolutionary. Give a population one heritable knob that shifts its delayed food
percept. Does selection set the knob to the speed at which the food moves? Does it leave the knob alone when the
food does not move? And how much of the delay's cost does the evolved population win back?

## 2. Model

Everything not listed here is as in our earlier papers in this series (papers 1 and 3; `repro/sim/`).
- **World.** One 128 × 128 world per run. Two plant types; in each block one is nutritious and the other toxic,
  redrawn every 150 steps. Eating toxin causes illness 5–10 steps later.
- **Learner.** Each agent learns about food cues within its lifetime with a delay-matched credit window
  (the "g0dM" genome of paper 3). Its learning rate and related parameters evolve.
- **What the food percept is.** With the settings of this series (`st_mask`, `fog`), the near and own-cell plant
  reading is the plant-type sign of the cell (+1 or −1), with no amount, and far plant readings are switched off.
  Each cell's type is drawn independently when the world is made (there is no spatial smoothing), so neighbouring
  cells' types are uncorrelated; the map is fixed in static arms and moves with the field under drift. In effect,
  eating and regrowth do not enter the percept (the one delayed channel that carries plant amount is not read by any
  agent).
- **Sensory delay (k).** The plant percept is read from the planes as they were k steps ago. Everything else (energy,
  illness, other agents, and the type sign of the plant the agent bit on the previous step, an undelayed input) is
  current. In a static field the type map never changes, so a delay with s = 0 changes
  nothing: the delayed percept is the current one. (Two of the addendum B arms, static k = 4 and static k = 2 with
  s = 0, are byte-identical runs in all 10 seeds [X.static_f0_k4_equals_k2_runs].) Under drift the delay only
  displaces the type map.
- **Drift.** In "v" arms the whole plant field (biomass, nutrient, capacity, type map, quality) moves one cell in +x
  every 4 steps, v = 0.25 cells per step. Drift itself costs some illness even with no delay (0.012 [0.009, 0.015],
  k = 0 drift against static) [X.sd0v_minus_sd0s_ill]. The block map of which type is good does not move. In "s" arms the field is
  static.
- **Extrapolation locus.** s is one gene (clamped to [−1, 2], founders 0, mutation SD 0.1 per birth). The delayed
  planes are sampled at x − s·k with linear interpolation. At k = 0 the locus has no effect.
- **Evolution.** Runs stop when the mean generation reaches 100 (40,000 steps is only a cap). They therefore end
  between 4,371 and 12,112 steps [X.t_end_all], and arms differ about twofold: for example 4,612 steps on average
  with s fixed at 0 against 9,956 with s fixed at v [X.t_end.sd4v_f0.mean, X.t_end.sd4v_fv.mean]. All contrasts
  compare generation-matched windows, not equal times. One world per process, 10 seeds per arm. Arms with the same
  seed tag share their world and map draws, so contrasts are paired.

**Arms.** sd{k}{v|s} for k ∈ {0, 2, 4, 8}, with drift (v) or static (s), s evolvable (8 arms). Two fixed-s controls
at k = 4 with drift: sd4v_f0 (s = 0) and sd4v_fv (s = 0.25 = v). 100 runs in all, none extinct [F.extinct.*].

**Readouts.** end_s = population mean s in the last log row. ill = the unweighted mean, over the log rows in the
second half of the run, of each row's illness-onset rate per agent-step (each row covers the preceding 200 steps).
pop = population size over the same rows.

## 3. Pre-registered predictions and frozen verdicts

The predictions, probabilities and scorer were frozen before any scored run (`prereg/b1_batch1.md`, hashes in
`prereg/b1_batch1.sha256`). Pilots of 30 generations on one seed set the drift speed (faster drift drove the k = 4
and k = 8 arms extinct); the probabilities were written after the pilots. At the chosen speed the k = 4 pilot already
showed s at 0.18–0.20 (prereg section 0), so SD-2 was not a risky prediction. The chosen speed (one whole cell every
4 steps) also makes k = 4 and k = 8 exactly compensable and k = 2 not (§4.3).

| ID | Prediction (abridged) | P | Result | Verdict |
|---|---|---|---|---|
| SD-1 (primary) | end_s > 0.1 with CI lower bound > 0.05 at k = 4 AND k = 8 (drift) | 0.5 | k4 0.264 [0.242, 0.294]; k8 0.184 [−0.06, 0.42] | **MISS** |
| SD-2 | at k = 4 with drift, \|end_s − 0.25\| < 0.08 | 0.45 | 0.264 | HIT |
| SD-3 | static fields, k = 4 and k = 8: \|end_s\| < 0.05 | 0.55 | k4 0.008; k8 0.105 | MISS |
| SD-4 | no delay: \|end_s\| < 0.1 | 0.7 | −0.075 | HIT |
| SD-5 | mean over seeds of \|end_s − 0.25\| falls strictly over k = 2, 4, 8 | 0.25 | 0.26, 0.03, 0.33 | MISS |
| SD-6 | ill(s = 0) − ill(s = v) > 0 at k = 4 | 0.7 | +0.139 [0.137, 0.141] | HIT |
| SD-7 | ill(s = 0, k = 4) − ill(k = 0) > 0 | 0.75 | +0.138 [0.136, 0.140] | HIT |

Values: [F.end_s.*], [F.abs_err_vs_k], [F.SD6], [F.SD7]. Four of seven hit, but SD-6 and SD-7 differ only by
ill(k = 0) − ill(s = v) = −0.0014 [X.fv_minus_sd0v_ill], so they count nearly the same fact twice. The primary
prediction missed. SD-3 missed on the static k = 8 cell (k = 2 is not part of SD-3). SD-5 missed because the k = 8
error exceeded the k = 4 error; its k = 2 → 4 step went the predicted way. Because this error is averaged per seed, it
mostly measures the spread across seeds, and the addendum does not change it (k = 8 error 0.315 on 100 new seeds) [X.addendum_sd8v_abs_err].

## 4. Results

![Population mean s over the run, mean over 10 seeds (band: interquartile range across seeds). Dashed: field speed.](figs/fig_s_traj.png)

### 4.1 The mean shift is calibrated at k = 4

*The trajectory and spread in this subsection are exploratory.* At k = 4 with drift, mean s rises to the field
speed by a quarter of the run (about 25 generations, some 1,800 steps; 0.253) and stays there: 0.248, 0.229
and finally 0.264 [X.arms.sd4v.s_traj]. All 10 seeds end between 0.22 and 0.37 [X.arms.sd4v.end_s_per_seed]. In static fields
at k = 4 the mean stays near 0 (0.008) [F.end_s.sd4s]. Evolution therefore sets the knob to the motion when there
is motion, and leaves it at zero when there is not, at this delay.

Selection also narrows the spread of s inside each population. Where s does nothing (k = 0) the within-population
SD drifts up to 0.68–0.71 [X.arms.sd0v.s_sd_late, X.arms.sd0s.s_sd_late]. Where a wrong s is costly it is much
smaller: 0.26 at k = 4 with drift, and 0.17–0.20 in static fields at k = 2 and 4 [X.arms.sd4v.s_sd_late,
X.arms.sd2s.s_sd_late, X.arms.sd4s.s_sd_late].

### 4.2 What the delay costs, and how much evolution wins back

![Illness in the second half of the run (mean over 10 seeds, 95% bootstrap CI).](figs/fig_ill.png)

With the knob fixed at 0, a 4-step delay nearly doubles illness: 0.298 against 0.160 without delay (SD-7)
[X.arms.sd4v_f0.ill_late, X.arms.sd0v.ill_late]. Population size falls from about 1,230 to 390
[X.arms.sd0v.pop_late, X.arms.sd4v_f0.pop_late].

With the knob fixed at v, illness is 0.159 [X.arms.sd4v_fv.ill_late] (SD-6). This is exact by construction. At k = 4
exactly one drift step falls in every 4-step window, so reading the delayed type map one cell back reproduces the
current map exactly (the percept has no amounts, §2). SD-6 and SD-7 therefore size the stakes. They do not show that
evolution achieves the compensation, and they differ only by the s = v versus no-delay difference, −0.0014
[−0.0026, −0.0001] [X.fv_minus_sd0v_ill]. Both arms see an exact percept; they differ in set-up (s fixed against an
evolvable s that has no effect at k = 0, with a different mutation mask and random stream). Addendum B's B-2, which
compares the same two set-ups in a static field, gives a matching −0.0014 (§5c).

*Exploratory, post hoc from here.* The evolved population does not reach that level. Its illness is 0.251 [X.arms.sd4v.ill_late], which closes 34% of
the gap between s = 0 and s = v (95% CI 27–40%; per-seed 8–44%) [X.recovery_sd4v]. Its population is 580
[X.arms.sd4v.pop_late]. The mean s is right but the population is a spread of individuals around it (SD 0.26). An
individual with s off by 0.26 reads, at k = 4, the type of a cell about one step away, which says nothing about its
own cell (§2). Across the 10 seeds, recovery falls
as the spread rises (r = −0.94; −0.90 without the most spread seed) [X.corr_recovery_s_sd_sd4v,
X.corr_recovery_s_sd_sd4v_without_max_sd].

The static arms point the same way. In a static field the delayed percept equals the current one (§2), and mean s is
about 0, yet the evolvable arm's illness is 0.077 higher than with no delay at k = 4 [X.sd4s_minus_sd0s_ill] and 0.042
higher at k = 2 [X.sd2s_minus_sd0s_ill]. Within-population spread of s is 0.20 and 0.17 there
[X.arms.sd4s.s_sd_late, X.arms.sd2s.s_sd_late]. Addendum B (§5c) fixed s at 0 in the same static fields and measured
this load directly: 0.079 at k = 4 and 0.044 at k = 2 [B.contrasts.B-1, B.contrasts.B-3]. (When we designed
addendum B we framed its first question as "staleness or spread"; in this simulator a static-field delay cannot cost
anything, so only the spread explanation was ever possible. B-2 serves as the set-up control.) *Mechanism
hypothesis:* in a static field an individual reads the right sign only when its percept shift k·s is under half a
cell (|s| < 0.125 at k = 4), so with a within-population spread of 0.20 about half the individuals read a delayed cue
at chance; the mutational supply on s (SD 0.1 per birth) keeps the spread wider than the illness cost had trimmed
by generation 100. We did not test this in version 1, for example by lowering the mutation SD. Version 2 tests its
mutational-supply part under drift at k = 4, from calibrated founders: lowering the mutation SD on s shrinks both the
spread and the illness (§5d). The static-field case and the |s| < 0.125 reading were not re-tested.

### 4.3 Why k = 2 and k = 8 behave differently

The pre-registration expected the fit to v to improve with k (SD-5), because the same error in s costs more at a
longer delay. It did not: the mean over seeds of |end_s − 0.25| was 0.26 at k = 2, 0.03 at k = 4 and 0.33 at k = 8
[F.abs_err_vs_k]. The k = 2 → 4 step went the predicted way; the miss comes from k = 8.

**k = 2: a design property.** The field moves one whole cell every 4 steps, so over a 2-step delay it has moved one
cell half the time and not at all the other half. Because neighbouring cells' types are independent (§2), the cue
regimes at k = 2 and k = 4 are qualitatively different:

| Arm | What the agent reads | Cue quality |
|---|---|---|
| k = 4, s = 0 | a neighbour's type | delayed cue at chance |
| k = 2, s = 0 | its own cell half the time, a neighbour otherwise | right about 75% of the time |
| k = 2, s = 0.25 (shift 0.5 cell) | an equal blend of its own cell and a neighbour, every step | the right sign where the two agree, 0 where they differ: never wrong, blank on about half the cells |

At k = 2 no single s gives an exact cue; for every s from 0 to 0.5 the cue is partly unreliable (we call this range
the plateau). The evolved mean s is clearly positive, 0.300 [0.093, 0.542]
[X.sd2v_end_s]. Illness at k = 2 with drift is 0.297 [F.ill.sd2v], the same as at k = 4 with s = 0 (difference
−0.001 [−0.003, +0.000]) [X.sd2v_minus_f0_ill], and 0.046 higher than evolved k = 4 [X.sd2v_minus_sd4v_ill].
Addendum B (§5c) fixed s at 0 and at 0.25: the two cost the same within the registered margin (0.296 and 0.294)
[B.ill.sd2v_f0, B.ill.sd2v_fv], and both cost almost as much as k = 4 with s = 0 (0.298) [B.ill.sd4v_f0]: by 0.005
for the never-wrong but half-blank cue [B.contrasts.B-5] and by 0.002 [0.001, 0.004] for the 75%-right cue
[X.sd4v_f0_minus_sd2v_f0_ill]. Spread adds only 0.003 [B.contrasts.B-6]. *Post hoc hypothesis:* any substantial
loss of cue reliability, whether the cue is wrong or blank, costs nearly the full amount. Our earlier argument, which
measured percept error in cells, does not apply to a map without spatial correlation. The static k = 2 arm, where s = 0
is exactly right, compresses s strongly (0.17) [X.arms.sd2s.s_sd_late]. Continuous drift would remove the plateau; we
did not run it.

**k = 8: weak or no selection on 10 seeds.** At k = 8 a shift of v is exact (two cells per 8 steps), but the evolved
mean is 0.184 with seeds from −0.51 to +0.76 [X.arms.sd8v.end_s_per_seed], and the within-population SD is 0.59,
close to the static k = 8 arm (0.51) [X.arms.sd8v.s_sd_late, X.arms.sd8s.s_sd_late]. Illness is 0.293
[F.ill.sd8v], close to k = 4 with s = 0 (there is no k = 8 fixed-s arm), and higher than in the static k = 8 arm
(0.276) [F.ill.sd8s]. Populations are small (about 400) [F.pop.sd8v]. *Mechanism hypothesis:* an individual reads
the right sign only when |k·(s − v)| is under half a cell, that is |s − v| < 0.125 at k = 4 but < 0.0625 at k = 8,
which is narrower than one mutation step (SD 0.1). So at k = 8 almost every individual reads a cue at chance unless
its s is nearly exact, and selection on individuals is much weaker. Small populations also drift more. This
motivated the addendum.

## 5. Addendum: 100 new seeds at k = 8 (pre-registered after the main results; reported separately)

At the research lead's request we pre-registered 100 new seeds of sd8v and its static pair sd8s
(`prereg/b1a_k8_addendum.md`, frozen before any of its runs). The rule had three outcomes stated in advance:
- positive: mean end_s > 0.1 with CI lower bound > 0.05 (p 0.45);
- negative: CI upper bound < 0.1 (p 0.25);
- unresolved otherwise (p 0.30).
A second prediction, A-2, asked whether the drifting arm ends higher than the static arm on the same seeds (p 0.45).

All 200 runs completed, none extinct [A.new.sd8v, A.new.sd8s], on the same CPU class as the main study (amd-1 and amd-2, which give
byte-identical j2live outputs).

- **A-1: RESOLVED POSITIVE.** Mean end_s at k = 8 with drift is 0.227 [0.148, 0.307], n 100 [A.new.sd8v], against
  v = 0.25. Both thresholds are cleared with margin (0.1 for the mean, 0.05 for the CI lower bound).
- **A-2: HIT.** The drifting arm ends 0.200 higher than the static arm on the same seeds [0.089, 0.307]
  [A.new.v_minus_s]. The static arm stays near 0: 0.027 [−0.039, 0.097] [A.new.sd8s].
- **Seeds stay widely spread.** The SD of end_s across seeds is 0.41 at k = 8 with drift, against 0.35 in the static
  arm [A.new.sd8v, A.new.sd8s]. Only 28% of drifting seeds end with s in the registered band [0.15, 0.35] (14% in
  the static arm) [A.new.sd8v, A.new.sd8s].
- *Exploratory:* the within-population spread of s is the same as in the static arm (0.56 against 0.54)
  [X.addendum_sd8v.s_sd_late, X.addendum_sd8s.s_sd_late], and illness is 0.016 [0.014, 0.017] *higher* with drift
  [X.addendum_v_minus_s_ill]. At k = 8 only the population mean is tuned, with no detectable reduction in illness.
- Pooling the 10 main seeds with the 100 new ones (secondary, as registered) changes nothing: 0.223 [0.146, 0.299],
  n 110 [A.pooled_secondary.sd8v].

**Reading.** With 100 seeds, selection on s is visible at k = 8: the mean tracks the field speed, and the static
control shows this is not founder drift. The 10-seed main result (§4.3) was underpowered, not a sign that
selection is absent at k = 8. Selection is still weak per run. Individual seeds scatter almost as widely as when
s is neutral, which fits the §4.2 picture of a calibrated mean over a spread population. The original prediction
SD-1, which required the k = 8 effect on 10 seeds, stays a MISS.

SD-1 remains a frozen MISS whatever the addendum shows.

## 5b. Exploratory cross-class check (Intel host)

*Exploratory, decided after the main results.* A related numpy simulator of ours gave different verdicts on
different CPUs, so before the final read we re-ran the six core arms (sd0v, sd4v, sd4s, sd4v_f0, sd4v_fv, sd8v; the
same 10 seeds, the exact batch 1 args; 60 runs, none extinct [Y.extinct.*]) on an Intel host (intel-1).

- **The logs are not byte-identical, but every scored readout is.** All 60 have the same number of rows as their
  AMD twins. Only three logged columns ever differ (energy E and the learning-rate traits eta and etaH), by at most
  2.3 × 10⁻⁷ relative [Y.vs_amd.*]; population, generation, s, its spread and illness are bit-identical.
- **Every verdict these arms cover is the same:** SD-1 MISS, SD-2, SD-4, SD-6 and SD-7 HIT [Y.verdicts.*].
- **Every number we checked agrees to the precision printed in this paper:** end_s at k = 4 0.264 and at k = 8
  0.184 [Y.end_s.sd4v, Y.end_s.sd8v], SD-6 +0.139 and SD-7 +0.138 [Y.SD6, Y.SD7], recovery share 34%
  [Y.recovery_sd4v] and within-population spread 0.26 [Y.s_sd_late_sd4v].

The confirmatory verdicts remain those of the AMD class; this check shows that the verdicts these six arms carry
do not depend on it. SD-3 and SD-5 (which need sd2v, sd2s and sd8s) and the two addenda were not re-run on intel-1.

## 5c. Addendum B: fixed-s controls (pre-registered after the red-team review; reported separately)

The red-team review asked for two controls (`reviews/review1_draft1.md`, M3 and M5). We pre-registered them
(`prereg/b1b_fixed_s_controls.md`, frozen and hashed before any of its runs) as four new arms with s fixed (not
mutated): static field at k = 4 and k = 2 with s = 0, and drifting field at k = 2 with s = 0 and with s = 0.25. They
use the main study's 10 seeds, so they pair with its runs. 40 runs, none extinct, on the AMD class (amd-1, amd-2 and
amd-3, which give byte-identical outputs for this simulator) [B.extinct.*]. Readout: illness, as in the main study.

| ID | Contrast | Result [95% CI], seeds > 0 | Prior | Verdict |
|---|---|---|---|---|
| **B-1 (primary)** | ill(static k4, evolvable s) − ill(static k4, s = 0) > 0 | +0.079 [0.074, 0.084], 10/10 | 0.7 | **HIT** |
| B-2 | ill(static k4, s = 0) − ill(static, no delay) > 0 | −0.001 [−0.004, +0.001], 3/10 | 0.6 | miss |
| B-3 | ill(static k2, evolvable s) − ill(static k2, s = 0) > 0 | +0.044 [0.039, 0.048], 10/10 | 0.65 | HIT |
| B-4 | ill(drift k2, s = 0.25) − ill(drift k2, s = 0) within ±0.01 | −0.0024 [−0.0044, −0.0003], 2/10 | 0.45 | HIT |
| B-5 | ill(drift k4, s = 0) − ill(drift k2, s = 0.25) > 0 | +0.005 [0.003, 0.006], 10/10 | 0.6 | HIT |
| B-6 | ill(drift k2, evolvable s) − ill(drift k2, s = 0.25) > 0 | +0.003 [0.001, 0.005], 9/10 | 0.6 | HIT |

Values: [B.contrasts.*]; illness levels [B.ill.*].

**Registered reading rules and outcomes.**
- "B-1 HIT with B-2 small → the static k = 4 excess in paper 5 §4.2 is mainly spread load": B-1 HIT, B-2 −0.001. Outcome: mainly
  spread load.
- "B-4 HIT with B-5 HIT and B-6 HIT → the k = 2 cost is plateau plus spread, as hypothesised": all three HIT. Outcome,
  by the rule: as hypothesised.

**Corrections and post hoc reading (deviation note `prereg/b1b_deviations.md`).** Two things in the registration were
wrong about the model. (i) Question 1 asked whether the static excess was the cost of a stale percept or of spread;
in this simulator a static-field delay is inert (§2: the two static fixed-s arms are byte-identical runs), so B-2 is
not a test of staleness but the control for the set-up difference (evolvable against fixed s), and B-1's 0.079 is
the spread load. (ii) The k = 2 hypothesis was phrased in cells of percept error; the type map has no spatial
correlation, so the arms differ in cue reliability, not in distance (§4.3). Read by magnitude, which the rules did
not register: B-5 and B-6 are significant but small (0.005 and 0.003) [B.contrasts.B-5, B.contrasts.B-6], so at k = 2
with drift almost all of the cost is already there with s fixed in the plateau, and spread adds little. We regard
this magnitude reading, not the registered rule's "as hypothesised", as the right description, and label it post
hoc. Exploratory: a static field with s = 0 (0.147) [B.ill.sd4s_f0] is less costly than an exactly compensated
drifting field (0.159) [B.ill.sd4v_fv]; the difference, −0.012 [B.X1_exploratory], matches the cost of drift itself
at k = 0 (0.012) [X.sd0v_minus_sd0s_ill], since both arms see an exact percept.

## 5d. Version 2: lowering mutation on s removes most of the illness shortfall (from calibrated founders; batch 16, pre-registered; reported separately)

§4.2 ended with an untested hypothesis: the mutational supply on s (SD 0.1 per birth) keeps the within-population
spread wide, and the spread costs illness. Batch 16 tests its mutational-supply part by lowering that SD
(`prereg/b16_spread_mutation.md`, under a stricter protocol, `prereg/PREREG_CHECKLIST.md`). According to the
authors' repository and the PIT runner log, the freeze commit is 02:35:36 on 2026-12-03 and the first run started at
02:35:41. The prereg was written, hashed and committed in one scripted command, and the queue was launched next
(`prereg/TIMELINE.md`; the runner log is shipped in `prereg/runner_logs_v2/`).

**Design.**
- **Different founders from the main study.** All evolvable arms start from CALIBRATED founders (s = 0.25 = v), not
  from 0. From founders 0, an arm with SD 0.01 could not move the mean to 0.25 within 100 generations, which would
  confuse "less spread" with "mean still lagging". So batch 16 measures the spread around a calibrated mean after 100
  generations, not the climb from 0.
- **Runs.**
  - k = 4 with drift, as sd4v. Three evolvable arms with mutation SD 0.1, 0.03 and 0.01 on s, and the fixed
    controls s = 0.25 and s = 0.
  - 10 fresh seeds (_b16s0.._b16s9), 50 runs [C.runs.b16], all on amd-3, the main study's determinism class
    (`prereg/run_hosts.csv`).
  - A host share was withdrawn before anything was written (deviation A1, `prereg/b16_deviations.md`).
  - Runs are matched by generation, so the late windows differ in steps between arms, as in the main study.
- **Launcher.**
  - j2b8.py = j2b7.py (the batch 10b launcher: j2b5.py plus a fix that makes the shared config builder use
    sim2_b5's config class), plus a strict-config guard and the three arms.
  - Before freezing, its fixed-s control (1200 steps) was byte-identical to j2b7's
    (`prereg/b16_smoke/b7_vs_b8_fv_cmp.txt`).
- **Registered manipulation check.** Every run's config must record its arm's mutation mask, and the arms must
  differ. It passed on the smoke runs before freezing (m10, m01 and the s = v control only; the checklist asks for
  every arm) and on the scored runs [M.mancheck]. The shipped smoke output (`prereg/b16_smoke/`) was regenerated
  from the shipped smoke runs after review.
  - Founders are not written to the config, so the gate does not cover them.
  - Checked from the first log row instead: s = 0.25 in every evolvable and s = v run, 0 in the s = 0 control,
    spread 0 everywhere [M.X.founders].
- **Disclosure.** A 1200-step smoke (one seed, _smk, about 15 generations) already showed both the spread (0.23 vs
  0.03) and the illness (0.258 vs 0.203) falling with the SD, and the priors were written after it. P-1 and P-3 are
  mainly manipulation checks. P-2 tests, on 10 fresh seeds and 100 generations, a direction already seen on one
  smoke seed.

| ID | Prediction | Result [95% CI], seeds > 0 | Prior | Verdict |
|---|---|---|---|---|
| **P-1 (primary)** | spread: SD 0.1 − SD 0.01 > 0 | +0.198 [+0.180, +0.216], 10/10 [M.contrasts.P-1] | 0.95 | HIT |
| **P-2 (primary)** | illness: SD 0.1 − SD 0.01 > 0 | +0.077 [+0.071, +0.084], 10/10 [M.contrasts.P-2] | 0.75 | HIT |
| P-3 | spread: SD 0.03 − SD 0.01 > 0 | +0.025 [+0.024, +0.026], 10/10 [M.contrasts.P-3] | 0.8 | HIT |
| P-4 | mean s at SD 0.01 within 0.08 of 0.25 | 0.250 [0.248, 0.253] [M.contrasts.P-4] | 0.8 | HIT |

| Mutation SD on s | 0.1 | 0.03 | 0.01 | s fixed 0.25 | s fixed 0 |
|---|---|---|---|---|---|
| mean s, last row | 0.248 | 0.252 | 0.250 | – | – |
| within-population SD of s (late half) | 0.230 | 0.057 | 0.032 | 0 by construction | 0 by construction |
| illness | 0.246 | 0.188 | 0.169 | 0.163 | 0.298 |
| share of the s = 0 → s = v gap closed (exploratory) | 39% | 81% | 95% | 100% by definition | 0% by definition |

Values: [M.cells.end_s.*, M.cells.s_sd_late.*, M.cells.ill.*, M.gap_share_exploratory.*].

**Reading.**
- **The SD is the manipulated variable; the spread is the presumed mediator.** Within the SD 0.1 arm the two go
  together across seeds (r = 0.94, 10 seeds [M.X.r_ssd_ill_within]), which matches addendum B's direct measure of
  spread load (B-1).
- **At SD 0.1 the spread is not at equilibrium after 100 generations.**
  - Mean within-population spread by 10-generation bin rises from 0 to about 0.30 by generations 20–50, then declines
    slowly [M.X.traj_m10].
  - Late-half slope: −0.013 per 10 generations [M.X.late_slope_m10], negative in 10 of 10 seeds. The last row is
    0.20 [M.X.last_row_s_sd_m10].
  - The main study's sd4v follows the same course [M.X.traj_main].
  - At SD 0.01 the spread is flat at 0.03 from generation 20 on [M.X.traj_m01]. So selection does trim the spread at
    SD 0.1, but slowly. Within 100 generations the mutational supply keeps it wide.
  - Illness at SD 0.1 is also still falling: late-half slope −0.004 per 10 generations [M.X.late_slope_ill_m10],
    10/10 seeds. P-2 and the gap shares are therefore 100-generation snapshots of a declining load.
- **SD 0.01 removes most, not all, of the load:** illness is 0.006 above s fixed at v, [+0.004, +0.009], 9/10
  [M.X.m01_minus_fv_ill].
- **Comparison with the main study (unpaired, different founders and seeds).**
  - At SD 0.1 the calibrated-founder population ends close to the main study's evolved k = 4 population: spread −0.030
    [−0.093, +0.016] and illness −0.005 [−0.018, +0.006] relative to it [M.X.xbatch_s_sd, M.X.xbatch_ill].
  - The two batches' s = v controls already differ by +0.004 [+0.001, +0.007] [M.X.xbatch_ill_fv], about as much
    as the illness difference, so this unpaired comparison cannot resolve differences of that size.
  - So starting calibrated does not remove the load. But this does not test whether the founders-0 population's
    spread, which includes one very spread seed (§4.2), is equally mutation-driven.
- **Overall:** this supports the hypothesis that the §4.2 shortfall is mostly mutation load. The founders-0
  population was not re-run at lower mutation SD, and neither were k = 2, k = 8 or the static field.

## 6. Limitations

- One model, one drift speed and direction, one map redraw period. 10 seeds per main cell.
- Version 2 (§5d) has the following limits:
  - It starts from calibrated founders, uses k = 4 with drift only, and has 10 seeds.
  - At SD 0.1 the spread and the illness are both still declining at generation 100, so the long-run load is
    unknown.
  - Its priors were written after a smoke run.
- The locus is a single scalar shift of the whole food percept, the simplest form of extrapolation. Nothing here
  shows that a learned or neural extrapolator would evolve.
- The food percept is a fixed map of cell-type signs with no spatial correlation and no amounts (§2). A delay
  therefore matters only under drift, and a misplaced percept reads an unrelated cell. Results may differ for a
  percept that carries amounts or spatially smooth structure.
- Drift is discrete (whole cells every 4 steps). This makes k = 4 and 8 exactly compensable and k = 2 not, which is
  consistent with the k = 2 result (§4.3); why a partly reliable cue costs nearly as much as a cue at chance is a
  post hoc hypothesis.
- Addendum B's first question was framed as "staleness or spread", which the model rules out by construction; its
  k = 2 reading by magnitude departs from the registered reading rule (§5c, `prereg/b1b_deviations.md`).
- The fixed-s controls (addendum B) have 10 seeds per arm, like the main study; their effects are large relative to
  their CIs, except B-5 and B-6, which are significant but small (0.005 and 0.003) [B.contrasts.B-5,
  B.contrasts.B-6].
- Runs are matched by generation, not by time (§2), so arms see different numbers of map redraws.
- The run-to-host list comes from the queue logs; config.json does not record the host.
- The s = v control is exact by construction, so SD-6 sizes the stakes rather than testing evolution, and
  SD-6 and SD-7 are nearly the same test.
- The headline exploratory numbers (recovery share, spread of s, the trajectory) were computed after scoring.
- Illness is our only cost readout. Population size moves with it but was not pre-registered as a test.
- The k = 8 addendum was designed after we saw the 10-seed result. It is reported as an addendum, with its rule
  frozen before its own runs.

## 7. Related work

- **Flash-lag and delay compensation.** Nijhawan (1994) proposed motion extrapolation. Khoei, Masson & Perrinet
  (2017) model it with diagonal Markov dynamics. Hogendoorn & Burkitt (2019) argue that predictive coding with
  transmission delays implies extrapolation at each level. Burkitt & Hogendoorn (2021) show that spike-timing
  plasticity can learn it without evolution.
- **Evolved delay compensation.** Lim & Choe (2006) evolved facilitating neural dynamics that extrapolate in delayed
  pole balancing. This is the closest evolutionary work we found: one controller under a delayed state, where we have
  a population of foragers under a delayed percept of a moving resource. Mann & Choe (2010, a conference poster)
  varied the sensory conduction delay in evolved pole-balancing networks. They report that successful agents rely
  more on predicting the next state as the delay grows, which is the same pressure in a control task.
- **Our series.** Papers 1 and 3 studied credit assignment under a delayed toxin in this model; this paper adds a
  delay on the percept itself.

The literature check is in `reviews/literature_check.md`. We found no study that evolves an extrapolation locus in a
population of foragers and measures how much of the delay's cost the evolved population recovers. Novelty is
moderate: an artificial-life demonstration, not a new principle.

## 8. Data and code

`repro/`: the simulator at the frozen commit (`sim/`, with the addendum B copies `j2b5.py` and `sim2_b5.py`), the
founder population, and the run outputs (`log.csv`, `diag.csv`, `config.json` each): the 100 main runs, the 200
addendum A runs and the 40 addendum B runs in `runs/j2live/`, and the 60 exploratory Intel runs in
`runs/xclass_intel1/`, plus version 2's 50 batch 16 runs in `runs/j2live/*_b16s*` with the launcher `sim/j2b8.py`
and `sim/cfg_guard.py`. The frozen scorers (`b1_score.py`, `b1a_score.py`, `b1b_score.py`, `b16_score.py`, with
`readout_guard.py`) and the manipulation check `mancheck.py`, the post-scoring scripts (`analysis/`, including
`b16_extra.py`) and `reproduce_numbers.py`. `prereg/`: the four pre-registrations (batch 1, addendum A, addendum B,
batch 16) with their hash files and results notes; batch 16's deviations note, manipulation-check spec and smoke
evidence (`b16_smoke/`); the prereg checklist; the run-to-host list; the timeline; and the batch 1 deviations note
(which concerns a different part of batch 1, not this paper).

## References

- Burkitt, A. N. & Hogendoorn, H. (2021). Predictive visual motion extrapolation emerges spontaneously and without
  supervision at each layer of a hierarchical neural network with spike-timing-dependent plasticity. *Journal of
  Neuroscience* 41(20), 4428–4438.
- Hogendoorn, H. (2020). Motion extrapolation in visual processing: lessons from 25 years of flash-lag debate.
  *Journal of Neuroscience* 40(30), 5698–5705.
- Hogendoorn, H. & Burkitt, A. N. (2019). Predictive coding with neural transmission delays: a real-time temporal
  alignment hypothesis. *eNeuro* 6(2).
- Khoei, M. A., Masson, G. S. & Perrinet, L. U. (2017). The flash-lag effect as a motion-based predictive shift.
  *PLOS Computational Biology* 13(1), e1005068.
- Lim, H. & Choe, Y. (2006). Facilitating neural dynamics for delay compensation and prediction in evolutionary
  neural networks. *GECCO 2006*, pp. 167–174 (doi 10.1145/1143997.1144027).
- Mann, T. A. & Choe, Y. (2010). Neural conduction delay forces the emergence of predictive function in simulated
  evolution. *BMC Neuroscience* 11(Suppl 1), P62 (CNS*2010 poster).
- Nijhawan, R. (1994). Motion extrapolation in catching. *Nature* 370, 256–257 (doi 10.1038/370256b0).
