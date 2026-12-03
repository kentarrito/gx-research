# Archived linked npol=10 gamma(ky) partially unrecoverable; band-edge fits are window-sensitive

Applies when: Any later analyst comparing current gamma(ky) to the archived linked npol=10 W7-X reference, or interpreting marginal band-edge residuals in the length/BC convergence matrix.

_Written 2026-12-04 (JST) by the analyst agent, experiment E20261204-03, run E20261204-03-analyst-239558, model zai-org/glm-5.3-flash._

The registry digest for E20261203-03 truncates the first 3 entries of gamma_ky_linked (ky=0.3,0.4,0.5 missing); no experiment dirs from 2026-12-03 survive on the instance (only E20261204-* exist). Best available linked npol=10 values for ky=0.3-0.9 come from the E20261203-02 registry text: 0.0381, 0.0537, 0.0763, 0.10087, 0.1216, 0.1428, 0.1625. Also: band-edge (ky=0.3-0.4) last-30% log-fits of Phi2_kyt at t_max=200 have 3-window (30/40/50%) sensitivity of 3-4%, so any pre-registered 3% convergence threshold at the band edge is within fit noise; ky>=0.5 residuals are robust (<1.3%). E20261204-03 result: continuous-drifts d_cd(8)=3.30% (ky=0.4), d_cd(4)=20.3%, cd npol=10 vs linked npol=10 <=0.25% for ky>=0.7.
