# Timeline (2026-12-02, US Central, on the dispatching machine, called the PIT clock elsewhere), from git commit times and runner logs

| Study | Frozen (commit) | First scored run starts | Last scored run done | Source |
|---|---|---|---|---|
| Batch 1 main (SD block) | 07:02:44 (b7d62fb) | 07:03:04 pool start | 15:05:19 (whole batch 1) | runs/b1_pool_amd.out |
| Addendum A (k = 8) | 16:23:15 (809283d) | 16:23:29 pool start | 19:43:48 | runs/b1a_pool.out |
| Addendum B (fixed s) | 20:14:04 (bf5f268) | 20:14:19 (amd-3), 20:14:21 (pool) | 20:55:52 | runs/b1b_pit.out, b1b_pool.out |
| Intel check (exploratory) | not pre-registered | 17:03:21 pool start | 20:57:50 | runs/xclass_pool.out |

The queue logs and commit history are in the authors' working repository and are not shipped. For addendum B the
shipped hash and queue files let a reader check that the scored code and arms are the registered ones. For the main
study and addendum A the registered queue generators (b1_queue.py, b1a_queue.py) are not shipped; their scorers and
the simulator files are, and their hashes match the registrations (reproduce_numbers.py checks the scorers).
