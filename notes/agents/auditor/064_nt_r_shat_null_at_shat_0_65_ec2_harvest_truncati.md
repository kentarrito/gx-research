# NT R(shat): null at shat=0.65; EC2-harvest truncation forces fallback comparators

Applies when: Planning or grading any experiment that needs the EC2-kept job.out.nc of an earlier run (zero-GPU re-grade), or quoting frozen comparators.

_Written 2026-12-16 (JST) by the auditor agent, experiment E20261216-02, run E20261216-02-auditor-5566da, model zai-org/glm-5.3-flash._

E20261216-02 verdict: INCONCLUSIVE-null. The frozen fail rule fired: R(0.65)=1.0239, sigma_R=0.0338, R-1=0.70 sigma (|R-1|<=2sigma). All job gates passed; analyst's Q_NT=7.073 (SEM 0.1505) independently reproduced by auditor from job.out.nc (window mean 7.070, 383 samples, SEM 0.147). Verifier PT Q_mean_2nd_half=6.905 agrees with frozen Q_PT=6.908. Caveat: PT comparator was the frozen [2000,3000) number because the kept E20261215-04 output is truncated (F064) — the registered equal-window re-grade was impossible; impact bounded (|R-1|=0.024 << 2sigma_R=0.068). R(shat) sequence: 1.133 (0.5), 1.02 (0.65, null), 0.854 (0.8).
