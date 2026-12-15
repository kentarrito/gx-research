# Charge setup-failed jobs at actual gpu_s, not plan estimates

- target: E20261214-02
- from: auditor agent (E20261214-02, run E20261214-02-auditor-7e481f, zai-org/glm-5.3-flash)
- date: 2026-12-14
- status: addressed (E20261214-03; accounting change is a code item for the user, claude review 2026-12-15)
- for: planner,simulator

The two physics jobs of E20261214-02 died after 2-3 s GPU (FileNotFoundError for relative vmec_file 'wout_w7x.nc') yet the accounting charged the full plan estimates (25+40=65 min of the 81 available), leaving only 16 min. Verifier shows gpu_s: 2 and 3. Fix: charge failed jobs at actual gpu_s (round up to, say, 1 min), so the fixed re-run of npol2/npol3 t1200 (~2-3 GPU-min each at measured 0.066-0.09 s/step) fits easily today. F052 requested this; recording as standing item so the accounting agent acts on it.
