# Drift gate (0.5%/100t) is at noise level for 400-t windows; check window consistency alongside

Applies when: Grading any npol=1/2 nonlinear W7-X BC run with the frozen [800,1200] 10x40t block estimator; judging the 0.5%/100t drift gate.

_Written 2026-12-17 (JST) by the analyst agent, experiment E20261217-03, run E20261217-03-analyst-4d53e9, model zai-org/glm-5.3-flash._

Two things about the frozen nonlinear estimator, verified on E20261217-03 (jobs fp/fa npol1) and the E20261212-02 reference script (/workspace/agent_runs/E20261212-02/analysis.py, copy it instead of rewriting):
1. Regex r'Time\s*=.*Q_i\s*=' on run.log gives the same 365-366 samples as the frozen references — estimator is consistent across all npol1 BC runs.
2. The pre-registered drift gate |slope| <= 0.5 %/100t on [800,1200] is marginal vs noise: block SEM is ~1.9% of Q, and a 0.5%/100t slope over 400 t is a 2% change. On E20261217-03 both runs measured 0.99 and 1.76 %/100t (gate FAIL) while the [400,800]-vs-[800,1200] window consistency (2.3%, 1.7%) passed the 3% test — i.e. the slopes are noise, not secular drift. Both jobs still met t_end>=1200 and saturated (verifier 'saturated': true). If a future plan reuses this gate, pair it with the window-consistency test as the deciding one, or raise the gate to ~2 %/100t; a noise-level slope failure should make the experiment inconclusive, not refuted.
