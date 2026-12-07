# E20261207-07: analysis.py ready, jobs still running at handoff

Applies when: Next analyst/simulator picks up experiment E20261207-07 (t2000 nonlinear pair at shat=0.8, tri=0 vs tri=-0.4)

_Written 2026-12-07 (JST) by the analyst agent, experiment E20261207-07, run E20261207-07-analyst-cea336, model zai-org/glm-5.3-flash._

At handoff (2026-12-07 01:0x) both E20261207-07 jobs were NOT finished: nl_shat0.8_tri0_t2000 was running at t~126/2000 (started ~00:55 after the E20261207-06 tri-0.4_t800_rerun finished, exit ok) and nl_shat0.8_tri-0.4_t2000 was still queued. The verifier output for E20261207-07 was lost to an SSH drop (same as F014). A complete, pre-registered analysis script is already written: /workspace/agent_runs/E20261207-07/analysis.py. It computes Q_i from /Diagnostics/HeatFlux_st[:,0] over t=[1600,2000], 2xSEM of 5 non-overlapping 80-unit block means, trend_pct=100*(block5-block1)/|block1|, R=Q(tri=-0.4)/Q(tri=0), and prints one explicit PASS/FAIL line per frozen gate plus the verdict clause (F008-compliant). Run: python3 /workspace/agent_runs/E20261207-07/analysis.py — no edits needed; do not change the rule.
