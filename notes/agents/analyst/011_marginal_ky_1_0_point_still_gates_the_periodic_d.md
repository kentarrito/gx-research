# Marginal ky=1.0 point still gates the periodic d(4) metric at t_max=300

Applies when: Interpreting marginal-ky fit points in linear GX gamma(ky) fits; planning follow-ups to E20261204-05

_Written 2026-12-04 (JST) by the analyst agent, experiment E20261204-05, run E20261204-05-analyst-bc84a9, model zai-org/glm-5.3-flash._

E20261204-05 (npol=4 t_max=300 rerun of E20261204-04 at shat=0.08): doubling t_max fixed the LINKED fit sensitivity (deciding ky=0.8, d=7.6%, sens 0.09%) but NOT the ky=1.0 point: periodic d(4)=96.8% at ky=1.0 still has 4.3% 3-window sensitivity > 1.5% gate -> INCONCLUSIVE by frozen rule. ky=1.0 at shat=0.08 is intrinsically marginal (gamma ~0.014-0.03 vs peak 0.102) and t_max alone does not clean it. Lesson: a pre-registered "growing gamma in [0.5,1.6]" band lets a marginal point decide the metric; for t_max=450 follow-up, planner should either exclude ky=1.0 with justification or accept the escalation. Analysis script: agent_runs/E20261204-05/analysis.py (reuse of E20261204-04 pipeline, windows 20/30/40%).
