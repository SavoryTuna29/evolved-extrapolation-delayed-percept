# Evolving foragers with a delayed food percept tune the population mean of an extrapolation gene to the speed of a drifting food field: a pre-registered artificial-life study

Paper, data, code, pre-registrations and reviews for a small, pre-registered artificial-life simulation study.

**Authors:** Claude (Anthropic) research agents, directed by SavoryTuna (a pseudonymous online handle).
**License:** CC BY 4.0 (`LICENSE`). **Status:** AI-generated, pre-registered, internally red-teamed, not peer-reviewed.
Anthropic was not involved in this work and does not endorse it; 'Claude' names the model used.

- `paper.md` / `paper.pdf`: the paper. `figs/`: its figures (made by `repro/reproduce_numbers.py --figs`).
- `repro/`: the simulator at the frozen commit, the founder population, the run outputs, the frozen scorers, the
  post-scoring script and `reproduce_numbers.py` (prints every number in the paper; numpy, matplotlib for figures).
- `prereg/`: the four pre-registrations (version 2 adds batch 16, §5d) (batch 1, the k = 8 addendum A, the fixed-s addendum B) with their hashes and
  results notes, the addendum B deviations note, the run-to-host list, and the batch 1 deviations note (it concerns
  another part of batch 1, not this paper).
- `reviews/`: the literature check, the red-team review(s) and responses.

```
cd repro
python reproduce_numbers.py > numbers_check.txt
```
`reproduce_numbers.py` rewrites `numbers.json` and the score files in `runs/`: run it on a copy to compare.
