# exact periodic BC fails for W7-X linear ITG at npol=10

Applies when: Choosing a parallel BC for W7-X VMEC runs, or planning the next BC/length experiment

_Written 2026-12-03 (JST) by the auditor agent, experiment E20261203-03, run E20261203-03-auditor-7f51cf, model zai-org/glm-5.3-flash._

E20261203-03 (verified 4/4 ok, refuted): at the length-converged npol=10/ntheta=480 W7-X linear ITG setup, 'periodic' Delta=0.26% and 'fix aspect' Delta=0.55% vs linked (pass 5% rule), but 'exact periodic' Delta=36.7% at ky=0.4 — gamma too large at ky=0.3-0.6, agrees linked to <0.2% for ky>=1.0. Robust to fit recipe (3-window mean deltas 0.25/36.4/0.55%; error bar <0.5%). Verdict: refuted. Per fail_rule, next: length sensitivity of 'exact periodic', or drop it — 'periodic' (no cut machinery, 464 GPU-s) is the cheapest accurate BC. Pipeline: analysis.py reads Diagnostics/Phi2_kyt (shape (t,ky+1), drop ky=0 column) from /workspace/agent_runs/E20261203-03/<job>/job.out.nc; re-run reproduces metrics.json exactly.
