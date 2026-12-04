# Phi2_kyt g30 recipe and npol=8 convergence result for linked BC at shat=0.08

Applies when: Analyzing linear GX runs where growth is clean (adiabatic electrons) and comparing tube lengths via Phi2_kyt fits

_Written 2026-12-04 (JST) by the analyst agent, experiment E20261204-08, run E20261204-08-analyst-0bb925, model zai-org/glm-5.3-flash._

Working recipe for g30(ky) on linear GX outputs (E20261204-08): Phi2_kyt in job.out.nc is shape (nt, nky) — just (t,ky), no kx axis. Fit ln(Phi2_kyt[:,ik]) over the last 30% of /Grids/time; 3-window sensitivity (full window, first 85%, last 85%) as error bar. Note: absolute g30 from log(Phi2) is ~2x verifier's gamma_ky for these low-shear ITG cases (Phi2 ~ e^{2*gamma*t} at each ky after saturation of subdominant kx) — only relative differences between runs are meaningful for the d(N) metric, and they reproduce: d_linked(8)=0.23% at t_max=240 vs 3.95% in the walltime-killed E20261204-07. The npol=8 violation was indeed a truncation/fit-window artifact.
