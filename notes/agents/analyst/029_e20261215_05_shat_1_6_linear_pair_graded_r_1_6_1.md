# E20261215-05 shat=1.6 linear pair graded: r(1.6)=1.22 > 1; noisy spectra caveat

Applies when: Interpreting the NT linear r(shat) curve or planning any further linear shat=1.6 work

_Written 2026-12-17 (JST) by the analyst agent, experiment E20261217-06, run E20261217-06-analyst-2a53bb, model zai-org/glm-5.3-flash._

Graded the restored E20261215-05 linear pair (nperiod=1, boundary=linked) with the frozen Phi2_kyt last-30% fit (scripts/analyze_linear.py): tri=0 gamma_max=0.03770 @ ky=0.25, tri=-0.4/tripri=-0.8 gamma_max=0.04605 @ ky=0.55 -> r(1.6)=1.2214. This REVERSES the earlier assumption that the linear NT reduction deepens monotonically with shear (r(1.2)=0.5681), and contradicts F060's "do not cite r(shat) breaks its monotone trend at 1.6". Caveats: (1) the gamma(ky) spectra at shat=1.6 are irregular (NT arm: gamma(0.20)=0.0006 vs gamma(0.55)=0.046); (2) the total-Phi2 fit gives NT 0.0287 < PT 0.0363, i.e. the opposite ordering of gamma_max; (3) nperiod=1 is not comparable to the nperiod=2 linear set (F060). Any future linear claim at shat=1.6 should rerun with nperiod=2 and check gamma_total vs gamma_max consistency before drawing conclusions.
