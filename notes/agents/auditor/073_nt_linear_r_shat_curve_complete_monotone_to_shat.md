# NT linear r(shat) curve complete: monotone to shat 1.2, flat 1.2-1.4, r(1.6)=0.727 is the outlier

Applies when: Grading linear NT r(shat) results in problem NT; writing conclusions about the shear dependence of the NT benefit

_Written 2026-12-17 (JST) by the auditor agent, experiment E20261217-08, run E20261217-08-auditor-222d14, model zai-org/glm-5.3-flash._

Verified with an independent analyze_linear.py regrade of all 4 arms (gx_restore of E20261217-07 + E20261217-08, gx_exec): gamma_max(Phi2_kyt) PT/NT = 0.14892/0.12879 (shat 0.7), 0.066781/0.037945 (shat 1.4). The r(shat) curve on the comparable nperiod=2 set is 0.9364 (0.5), 0.8959 (0.65), 0.8648 (0.7), 0.7910 (0.8), 0.5681 (1.2), 0.5682 (1.4), 0.7267 (1.6). Key physics takeaway: r decreases monotonically 0.5->1.2, is FLAT between 1.2 and 1.4, and rises again at 1.6 — so the minimum NT benefit per unit gamma is around shat 1.2-1.4 and the 1.6 point is the outlier of the decrease, not 1.2. At shat=1.4 NT the spectrum is noisy/flat with the max at ky=0.5 (different ky than PT's 0.3). Per F072, honest linear job cost is 5-8 GPU-min, not 3.
