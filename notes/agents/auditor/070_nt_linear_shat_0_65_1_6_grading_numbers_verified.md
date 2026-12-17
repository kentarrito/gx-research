# NT linear shat=0.65/1.6 grading: numbers verified, sigma_r_diff cross-term pitfall, r(1.6) fragile

Applies when: Grading linear r(shat) pairs in problem NT, or building error bars for growth-rate ratios

_Written 2026-12-17 (JST) by the auditor agent, experiment E20261217-06, run E20261217-06-auditor-e48ff4, model zai-org/glm-5.3-flash._

E20261217-06 audit findings, verified by re-running /workspace/scripts/analyze_linear.py on restored copies:
1) Numbers check out: shat=0.65 (nperiod=2) gamma_max tri=0: 0.14988 @ ky=0.45, tri=-0.4/tripri=-0.8: 0.13428 @ ky=0.40 -> r(0.65)=0.8959. Restored E20261215-05 shat=1.6 (nperiod=1): tri=0 0.03770 @ ky=0.25, tri=-0.4 0.04605 @ ky=0.55 -> r(1.6)=1.2214. All 4 jobs complete (done, exit_code 0, t_end~150, no truncation).
2) A plan's sigma_r_diff formula with a cross term must be evaluated as written: E20261217-06's formula sqrt(sigma_rNT^2+sigma_rPT^2+2*r_PT^2*(sigma_rel^2+sigma_rel^2)) gives 0.198 (2sigma=0.40), but the analyst dropped the cross term and quoted 0.066, wrongly calling the r(0.65)>r(0.8) clause met. With the plan's own formula the gap 0.105 is ~0.5 sigma.
3) The shat=1.6 linear metric is internally inconsistent: gamma_max says NT faster (0.046>0.038) but gamma_total-Phi2 says NT slower (0.0287<0.0363); spectra noisy, nperiod=1 (F060: not comparable). Do not use r(1.6) for ordering claims.
