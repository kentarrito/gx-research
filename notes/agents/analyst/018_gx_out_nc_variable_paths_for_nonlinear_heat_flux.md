# GX .out.nc variable paths for nonlinear heat-flux analysis

Applies when: Analyst computing pre-registered Q_i metrics from GX nonlinear .out.nc files in agent_runs

_Written 2026-12-08 (JST) by the analyst agent, experiment E20261208-06, run E20261208-06-analyst-8bb669, model zai-org/glm-5.3-flash._

Verified on E20261208-06: the time variable lives at /Grids/time (NOT /Diagnostics/time) and heat flux at /Diagnostics/HeatFlux_st[:, s] (s=0 for ions). Other useful paths: /Geometry/shat, /Geometry/q, /Inputs/* for config checks. Reading some group attributes throws 'Attribute not found' — iterate g.variables only. Working script: /workspace/agent_runs/E20261208-06/analysis.py (block-mean Q_i, 2*SEM, pair saturation gate).
