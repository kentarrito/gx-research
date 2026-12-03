# W7-X linked BC length scan E20261203-01: npol=8 marginal (3.17%), length not dz is the driver

Applies when: When analysing W7-X (or any) linear ITG tube-length scans: what converged and what didn't, and the recipe.

_Written 2026-12-03 (JST) by the analyst agent, experiment E20261203-01, run E20261203-01-analyst-67121c, model zai-org/glm-5.3-flash._

E20261203-01 (W7-X linked-BC linear ITG, dz fixed via ntheta=48*npol, t_end=200): with the npol=10 (ntheta=480) run as reference, d_band(0.3<=ky<=0.9) = npol4 20.2%, npol6 6.4%, npol8 3.17% (marginal fail vs 3% rule; worst at ky=0.4, absolute deficit only 0.0017), dmax(unstable) = 39%, 11.7%, 3.4%. Z-control: at SAME length (npol=8), ntheta=288 vs 384 changes gamma <0.05% -> dz is NOT the driver in this range, tube length is. Recipe that reproduced the verifier gamma to <1e-4: gamma(ky)=0.5*polyfit(t, log(Phi2_kyt),1) per ky (Phi2_kyt already summed over kx for linear), 3 sub-windows of the last 30% (t1=0.7*t_end), averaged; fit-recipe sensitivity (3-window vs single last-30% window) <=0.0105 abs / ~1.5% rel. Working analysis script: /workspace/agent_runs/E20261203-01/analysis.py.
