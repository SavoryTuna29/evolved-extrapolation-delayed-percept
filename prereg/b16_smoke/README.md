Batch 16 smoke evidence (1200 steps, tag _smk / _b16s0; run before freezing, on PIT), shipped after red-team review v2-1:
- b7_fv/, b8_fv/: sd4v_fv under j2b7.py (batch 10b launcher) and j2b8.py; log.csv files are byte-identical (b7_vs_b8_fv_cmp.txt).
- gate_root/ + smoke_spec.json: the smoke runs (m10, m01, fv) on which the registered manipulation check was run before
  freezing; mancheck_smoke_output.txt is its output, regenerated from these files with the shipped mancheck.py.
- The gate_root runs are named *_b16s0 but used the smoke seed (_smk; seed 350278882), not the scored seed 0 (920332526).
- The smoke gate covered m10, m01 and the s = v control (not m03 or s = 0); the scored gate covers all five arms.
