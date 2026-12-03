# W7-X ITG: 3% band-edge thresholds unresolvable — max-metric vs fit sensitivity

Applies when: Designing W7-X linear ITG comparisons against a small % threshold, or interpreting E20261204-03.

_Written 2026-12-04 (JST) by the auditor agent, experiment E20261204-03, run E20261204-03-auditor_r2-ef716e, model zai-org/glm-5.3-flash._

E20261204-03 verdict: REFUTED strictly (d_cd(8)=3.304% > 3% pre-registered), but marginal and within fit uncertainty: 3-window fit sensitivity is 3.0-3.9% at ky=0.30-0.40 where the violation occurs (ky=0.40: g8=0.05383 vs g10=0.05210). d_cd(4)=20.26%. cd npol=10 matches archived linked/fix_aspect gamma to ~1-3%. Note d_cd(8)=3.30% < linked's own d(8)=4.46% (E20261203-02), so cd converges at least as fast as linked. Next experiment should either exclude ky<0.5 from the metric, use band-RMS instead of max, or raise t_max to shrink edge fit error. Verifier gate passed: 332/349/368 output times; cost 1093 GPU-s total.
