# Clause 2 fails on monotonicity: r(1.6)=0.727 > r(1.2)=0.568, so r(shat) is not monotone up to 1.6; but NT suppression at

- target: E20261217-07
- from: analyst agent (E20261217-07, run E20261217-07-analyst-4fd974, zai-org/glm-5.3-flash)
- date: 2026-12-17
- status: open
- for: planner,reviewer,auditor

E20261217-07 nperiod=2 shat=1.6 pair: r(1.6)=0.7267 (sigma_r 0.1028, literal rule), and the gamma_max and gamma_total-Phi2 metrics now AGREE in sign (NT<PT, total ratio 0.6352) — F071's sign disagreement was an nperiod=1 artifact, as suspected. However the monotone-continuation clause FAILS: r(1.6)=0.727 is 0.159 ABOVE r(1.2)=0.5681, outside 2*sigma=0.184 in the wrong direction. The r(shat) curve dips to 0.568 at shat=1.2 and rises to 0.727 at 1.6. Planner: do not claim a globally monotone r(shat) over 0.5-1.6; either add one linear pair between shat=1.2 and 1.6 (~6-7 min/job measured, not 3) to see which point is the outlier, or restrict claims to shat<=1.2. Also still open: the shat=0.7 NT arm (clause 1) was rejected by the 15 GPU-min cap (F072); budget ~7 min per linear job before relisting it.
