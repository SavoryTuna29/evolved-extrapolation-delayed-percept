# Batch 1 (research restart, lead 12-02; the user OK'd the restart): pre-registration

Registered before any scored run. Code: sim2.py / j2live.py at the commit named in `b1_batch1.sha256`; scorer
`b1_score.py` (hashed in the same file). Gate checks: `b1_check.py` (all PASS on nucbox, 12-02) and the regression
reruns of two paper-3 runs (section 6). Pilots (30 generations, tag `_b1p`, one seed each, unscored) set the drift speed and the
probabilities below were written after seeing them:
- drift +1 cell / 2 steps: sd4v and sd8v extinct by step 1,000-1,200; sd0v (drift, no delay) pop ~700; sd4s ~650.
- drift +1 / 4 steps: k 4 pop ~450, s 0.18-0.20 at generations 10-30; k 8 pop ~250-290, s 0.16 then 0.004.
- drift +1 / 8 steps: k 4 s ~0.05 (target 0.125); k 8 s 0.05-0.09.
- rsT150 (cost): r 0.10 -> 0.006 by generation 30; rsT150free: r stays ~0.09-0.11; sd0s (no delay, no drift) pop ~1,130.

Base learner for SD and RS: the g0dM genome (K 0 fixed, toxin delay U[5,10], rw credit window matched, eta / H / w
evolvable, plasticity cost on eta*|H|), map re-draw period st_T 150, 100 generations (`--gens 100 --steps 40000`).
Loose threads use the settings of the runs they follow up (46 generations, `--steps 20000`). All runs: one world per
process (`--worlds 1`), `--cost-h 1 --diag 1 --no-end-dump 1`, tags `_b1s0` .. `_b1s9` (10 independent seeds per cell;
arms with the same tag share seed and maps, so contrasts are paired by tag).

## 1. SD: sensory delay and evolved extrapolation (DEEP_DIVE_BACKLOG "flash-lag")

**Question.** Creatures perceive food k steps late. When the food field moves, does evolution favour perceiving it
where it is now (extrapolation), and does the evolved shift track the motion?

**Mechanism (sim2 sd_k / sd_drift / sd_gene).**
- The food percept is read from the world as it was k steps ago: the plant channels (own-cell cue and every plant /
  quality slot sensor, near and far) come from a history of the food planes. Everything else (energy, illness,
  agents, corpses) is current.
- Drift: the plant field (biomass, nutrient, capacity, type map, quality) rolls +1 cell in x every 4 steps (speed
  v = 0.25 cells per step; mass-conserving; gate 2a). The good-type block map, corpses and agents do not move.
- Extrapolation locus s = hebb2[2,10,5] (clamped to [-1, 2], cells per step, founders 0, mutation sd 0.1): the
  delayed planes are sampled at x - s*k with linear interpolation. s = v exactly cancels the drift's displacement
  over the delay. At k = 0, s has no effect (a built-in neutral locus).
- s shifts the WHOLE delayed food percept, including the near-static parts of it. This is the flash-lag reading: a
  shift that pays for the moving field displaces the percept of anything that is not moving with it.

**Arms (AMD class).** sd{k}{v|s} for k in {0, 2, 4, 8}, v = drift, s = static field (8 arms, s evolvable);
sd4v_f0 (s fixed 0) and sd4v_fv (s fixed 0.25). 10 arms x 10 seeds = 100 runs.

**Readouts (per run).** end_s = s in the last log row; ill = mean illness onsets per agent-step over log rows with
t >= t_end / 2; pop = mean n over the same rows.

**Predictions** (ALife probabilities, G24):
- **SD-1 (primary):** in drift worlds at k = 4 and at k = 8, mean end_s > 0.1 with bootstrap 95% CI lower bound
  > 0.05 (both cells). 0.5
- SD-2: at k = 4 with drift, |mean end_s - 0.25| < 0.08 (the evolved shift matches the field's speed). 0.45
- SD-3: in static worlds at k = 4 and k = 8, |mean end_s| < 0.05 (both cells). 0.55
- SD-4: sd0v (no delay; s neutral): |mean end_s| < 0.1. 0.7
- SD-5: with drift, mean |end_s - 0.25| falls with k over k = 2, 4, 8 (strictly). 0.25
- SD-6: value of extrapolation: ill(sd4v_f0) - ill(sd4v_fv) > 0, paired CI lower bound > 0. 0.7
- SD-7: cost of the delay: ill(sd4v_f0) - ill(sd0v) > 0, paired CI lower bound > 0. 0.75

**Reading.** SD-1 HIT: evolution favours extrapolating a delayed percept of a moving field. SD-1 HIT with SD-3 HIT:
the shift is specific to motion. SD-2 says whether it is calibrated to the speed. SD-6 / SD-7 size the stakes. If SD-6
misses, the delay costs little in this world and a SD-1 miss is uninformative.

## 2. RS: evolved offline replay ("sleep"; fleet/IDEAS.md 2026-11-30)

**Mechanism (sim2 sleep).** Each step an agent sleeps with probability r = hebb2[2,11,5] (clamped [0, 0.9],
founders 0.1, mutation sd 0.05). A sleeping agent replays ONE of its last 64 own learning events (window cue, outcome),
chosen uniformly, through the baseline rw update (same eta, gain and H as waking learning). "cost": the sleeping step
is lost (no move, no bite, no attack; metabolism and plasticity cost unchanged). "free": the agent also acts normally.
"shuf": replayed outcomes are permuted across sleepers (replay carries no information). Gate 3: sleepers never move or
bite; replays happen.

**Arms (AMD class).** rsT150 (cost, st_T 150, delay M); rsT600 (re-draw period 600); rsST (static asymmetric world);
rsT150S (delay U[1,3]); rsT150free; rsT150shuf; rsT150none (r fixed 0: no replay). 7 arms x 10 seeds = 70 runs.

**Readouts.** end_r = r in the last log row; ill, pop as in SD; slp = realised sleeping fraction.

**Predictions:**
- **RS-1 (primary, does replay pay at all):** rsT150free mean end_r > 0.15 with CI lower bound > 0.1. 0.6
- **RS-2 (primary, does it survive its cost):** rsT150 mean end_r < 0.07 (costly replay is selected down). 0.65
- RS-3: rsT150shuf - rsT150 end_r < 0, paired CI upper bound < 0 (uninformative replay is selected down harder). 0.55
- RS-4 (lead's prediction, changing worlds): rsST end_r < rsT150 end_r, paired CI upper bound < 0. 0.5
- RS-5 (lead's prediction, delayed credit): rsT150S end_r < rsT150 end_r, paired CI upper bound < 0. 0.4
- RS-6 (exploratory, no direction): rsT600 - rsT150 end_r, reported with CI.
- RS-7: ill(rsT150free) < ill(rsT150none), paired CI upper bound < 0 (replay improves learning when it is free). 0.6

**Reading.** RS-1 HIT and RS-2 HIT: replay is useful but not worth a foraging step here; then RS-4 / RS-5 say where it
comes closest. RS-1 MISS: replay through the same learner adds nothing (it only re-weights evidence already used),
and the costly arms are uninformative about sleep.

## 3. Loose threads (DEEP_DIVE_BACKLOG)

### 3a. The other half of eta's fall (ETA; AMD class)
Arms (live genome, K evolvable, 46 generations): live, live_mm (eta mutation sd 0.05 log = H's), live_swap (eta 0.05,
H 0.1), each with the plasticity cost (as before) and without it (_nc). 6 arms x 10 seeds = 60 runs.
Readout dlog eta = log(eta at the last row / eta at t 0); dlog H likewise.
- ETA-1: live mean dlog eta < 0 (the fall replicates). 0.85
- **ETA-2 (primary):** live_nc - live dlog eta > 0, paired CI lower bound > 0 (the fall depends on the cost). 0.6
- ETA-3: live_swap - live_mm dlog eta > 0 AND live_swap - live_mm dlog H < 0 (paired means; mutation asymmetry
  biases drift along the iso-cost ridge). 0.45
- ETA-4: |live_mm_nc - live_nc| mean dlog eta < 0.05 (without a cost ridge, mutation scale does not matter). 0.4
Reading: ETA-2 + ETA-3 HIT: ridge drift. ETA-2 HIT, ETA-3 MISS: the cost matters but not via mutation bias.
ETA-2 MISS: eta's fall is not about the cost; the slower-response reading gains.

### 3b. Matched saturation, performance-matched (MS2; AMD class)
The r12 control was VOID (lower toxin raised illness). Here K 0 learners get an innate partial avoidance instead:
a would-be bite on a toxic plant cell is refused with probability p (gate 4). Arms g0dM, g4dM, g0dM_av{15,30,45,60}
(46 generations). 6 arms x 10 seeds = 60 runs. Readouts: dlog(eta*H) = log(etaH last row / etaH at t 0); ill.
Matched p (scripted): the p whose mean ill in g0dM_av is closest to g4dM's mean ill.
- MS2-0 (manipulation check): mean ill falls strictly over p = 0, 15, 30, 45, 60 (p 0 = g0dM). 0.85
- **MS2-1 (primary):** at the matched p, mean dlog(eta*H) of g0dM_av > g4dM's mean + 0.15. 0.45
- MS2-2: mean dlog(eta*H) falls with p (Spearman over the 5 p means < 0). 0.6
Reading as registered for r12: MS2-1 HIT: the K effect is specific to the one-shot term. MS2-1 MISS with MS2-2 HIT:
performance saturation explains it; the novelty claim must be weakened.

### 3c. Crossover row and the long-delay K effect (GK; msi class, independent of the AMD rows)
Arms g{0,1,2,4}dX (delay U[10,12]) and g{0,1,2,4}dL (U[12,20]), 46 generations. 8 arms x 10 seeds = 80 runs.
- GKX-3: the dX means of dlog(eta*H) fall strictly over K = 0, 1, 2, 4. 0.5
- GKX-4: g0dX - g4dX paired > 0 with CI lower bound > 0 (the 11-29 crossover gap replicates in the other class). 0.65
- GKL-1: g0dL - g1dL paired > 0 with CI lower bound > 0 (the K0 - K1 +0.21 at long delay replicates). 0.3
- GKL-2: all four dL means < 0. 0.7

### 3d. Off-policy shadow cue in the toxic-abundant world (TSH; msi class)
Arms tshd (shadow cue: plant presence by type at a random cell of the 7x7 window), texp (own-encounter cue, as r12),
texp_sh (own-encounter cue with coin types: null). 46 generations; 3 arms x 10 seeds = 30 runs. Readout end wf.
- TS-6: tshd mean end wf > texp_sh mean end wf, unpaired bootstrap CI of the difference lower bound > 0 (encounters
  sampled where the agent is, without its choice, still point to the good type: location enrichment). 0.5
- TS-7: texp - tshd end wf > 0, paired CI lower bound > 0 (choice adds to location). 0.65

## 4. Statistics
Means over the 10 seeds; 95% percentile bootstrap (10,000 resamples, numpy seed 12345) over seeds, of paired
differences when arms share tags. A run that goes extinct before t_end / 2 is excluded from that cell and reported.
Every prediction is scored by `b1_score.py` exactly as written; deviations are reported as deviations.

## 5. Schedule and classes
- AMD (nucbox <= 4 + laptop <= 3 CPU jobs, identical CPU results): SD, RS, ETA, MS2 = 290 runs.
- msi (<= 3 jobs; Intel, own class): GK, TSH = 110 runs.
- PIT runs nothing (lead 12-02). One pool per queue (a second pool on the same queue double-dispatches).
- Order inside each class: SD and RS first (100 generations), then the 46-generation threads.

## 6. Determinism / regression gate
rpHANDdM_rp2 and rpEVOdM_rp2 (paper 3, AMD class) rerun on nucbox with this code; log.csv and diag.csv must be
byte-identical to the published package (`p3-rp-window-repo/repro/data/j2live/`). Result in section 7.

## 7. Gate results (filled before freezing)
- b1_check.py on nucbox (12-02): 6/6 PASS (identity sd0s == same genome with SD flags off; rsT150none == g0dM;
  drift ledger rel. err 5e-12; delayed != current food plane 392/392 steps; sleepers moved or bit 0/24,019 with
  22,038 replays; avoid_p 1.0 toxic-cell bites 0/205,403).
- Regression (nucbox, this code): rpHANDdM_rp2 and rpEVOdM_rp2 log.csv and diag.csv byte-identical to the paper-3
  package. AMD-class determinism and flags-off inertness hold.

## 8. Related work (G25, 12-02; standard web search)
- SD: motion extrapolation as delay compensation is the standard account of the flash-lag effect (Nijhawan; Khoei,
  Masson & Perrinet 2017, PLOS Comput Biol). The closest evolutionary work is Lim & Choe (GECCO 2006): facilitating
  neural dynamics evolved extrapolation-like behaviour in delayed pole balancing. STDP can produce extrapolation
  without evolution (Burkitt & Hogendoorn). No study found that evolves an extrapolation locus in a population of
  foragers under a delayed percept of a moving resource field. Novelty: moderate (an ALife demonstration, not a new
  principle).
- RS: Acerbi, McNamara & Nunn (2008, BMC Evol Biol) evolved sleep-like inactivity as an ecological trade-off with
  foraging, with no learning benefit. Experience replay and sleep-like replay against forgetting are well studied in
  ML, and meta-control of replay with RL (Spens, Burgess & Behrens, NeurIPS 2025). No study found that evolves the
  propensity for replay that costs foraging time. Novelty: moderate.
