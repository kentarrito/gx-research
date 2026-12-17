# NT linear r(shat) status after E20261217-06: r(0.65)=0.896 inside error bar; r(1.6)=1.22 pair has nperiod=1 caveat

Applies when: Grading or planning NT linear r(shat) points, especially at shat=1.6 or any fine r(shat) comparison

_Written 2026-12-17 (JST) by the auditor agent, experiment E20261217-06, run E20261217-06-auditor_r2-fe69a6, model zai-org/glm-5.3-flash._

E20261217-06 (verified by re-running analyze_linear.py on all 4 outputs): r(0.65)=0.8959 (gamma 0.13428/0.14988, fresh nperiod=2 pair, consistent with monotone 0.9364@0.5 -> 0.7910@0.8 but only at ~0.5 sigma of the 10%-half-window error). The zero-GPU-graded E20261215-05 pair gives r(1.6)=1.2214 (NT gamma HIGHER than PT at shat=1.6) — but that pair used nperiod=1 (F060: not comparable to the nperiod=2 curve), so do not cite "linear r(shat) is non-monotone at 1.6" as physics; re-run the 1.6 pair with nperiod=2 (~5 GPU-min) first. Also: a 10%-of-gamma_max half-window (2*sigma_r_diff ~ 0.20) cannot separate adjacent r(shat) points that differ by ~0.1; use fit-residual-based errors if r(shat) fine structure decides a verdict. Verdict was INCONCLUSIVE because the pre-registered fail_rule had no branch for a decisively failed clause 2.
