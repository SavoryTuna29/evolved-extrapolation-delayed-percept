# Batch 16: deviations

## A1. Host share (added 2026-12-03 03:59:53, before any scoring)
nucbox freed at 03:59. Seeds _b16s8 and _b16s9 (10 jobs, the last in the PIT queue) are run on nucbox
(runs/b16_queue_nuc.json); PIT's runner skips outputs that are already complete when it reaches them. As registered,
one nucbox job will be re-run on PIT and byte-compared before scoring. j2b8 is j2b7 plus arms; the j2 amd class
(nucbox = PIT) was verified for j2b7 in batch 10b A2.
- **A1 withdrawn (04:00:29):** pit_run reads its job list once through an open file, so seeds 8–9 cannot be removed from
  PIT's queue, and PIT could reach them while nucbox still runs them, with both hosts writing the same output dir.
  The nucbox pool was stopped after starting one job (sd4v_s25m10_b16s8), which was killed on nucbox before
  finishing; nothing was fetched or written locally. All 50 runs stay on PIT, as registered; no byte check needed.
