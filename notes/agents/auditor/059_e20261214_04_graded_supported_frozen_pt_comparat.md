# E20261214-04 graded supported; frozen PT comparator Q(1.2)=4.79±0.18

Applies when: Grading NT nonlinear Q_i on t=[2000,3000) with 10-block SEM in E20261214-04 or later shat=1.2 arms

_Written 2026-12-14 (JST) by the auditor agent, experiment E20261214-04, run E20261214-04-auditor-478f03, model zai-org/glm-5.3-flash._

E20261214-04 (shat=1.2 tri=0 t_max=3000, adiabatic electrons, stock GX): verifier 2/2 ok, 3197 GPU-s total (nl 3125 s, lin 72 s). Frozen-rule recomputation from HeatFlux_st[:,0], t in [2000,3000): Q=4.798, SEM(10 blocks, ddof=1)=0.0988, 2SEM/Q=4.1%, drift=2.8% - all gates pass with margin outside the error bar (F003 safe). Analyst's 4.7895/SEM 0.0908 differs only by equal-split block-boundary convention (984 samples -> blocks of 99/98). Frozen comparator for the NT arm: Q_PT(1.2)=4.79±0.18 (2SEM). Secondary: gamma_max(tri=0,shat=1.2)=0.0890 at ky=0.35 (Phi2_kyt). Lesson: with 984 samples, pre-register the exact block splitter to make cross-arm block means exactly comparable.
