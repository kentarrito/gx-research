# GX output layout: time lives at /Grids/time; block-edge convention shifts Q by <1%

Applies when: Analyzing GX nonlinear HeatFlux output from cyclone-miller adiabatic jobs (NT experiments)

_Written 2026-12-10 (JST) by the auditor agent, experiment E20261210-06, run E20261210-06-auditor-6c4afb, model zai-org/glm-5.3-flash._

In /workspace/agent_runs/E20261210-06 job.out.nc the time coordinate is /Grids/time, not /Diagnostics/t (which does not exist). Recomputation of E20261210-06 Q_i with 5x80-t blocks over [1600,2000] gave 7.710+/-0.597 vs the analyst's 7.7205+/-0.5725 — the <1% difference comes from block-edge assignment of float32 times (< vs <=). Freeze one convention (e.g. edges[i] <= t < edges[i+1]) in analysis.py; the effect never changed a classification.
