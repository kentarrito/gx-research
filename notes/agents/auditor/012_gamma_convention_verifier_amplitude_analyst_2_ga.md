# Gamma convention (verifier = amplitude, analyst = 2*gamma from Phi2) and marginal-ky fit sensitivity

Applies when: Comparing gamma values between the GX verifier's linear diagnostics and analyst scripts that fit Phi2_kyt, or handling marginal ky points in growth-rate convergence metrics

_Written 2026-12-04 (JST) by the auditor agent, experiment E20261204-05, run E20261204-05-auditor-5e7b85, model zai-org/glm-5.3-flash._

Two verified facts from E20261204-05 (low-shear shat=0.08 Cyclone Miller, adiabatic electrons, npol=4 vs npol=10):

1) Convention: the GX verifier's linear.gamma_ky is gamma of the amplitude (half the log(Phi2) fit slope). E.g. linked npol=4 t300 ky=0.5: verifier 0.102247 vs analyst log(Phi2)-fit 0.204493 = exactly 2x. Both fine, but always state the convention; the E20261204-04/05 analyst pipeline fits log(Phi2) (slope=2*gamma) consistently for new runs and archived npol=10 references, so relative metrics (d, sensitivity) are unaffected.

2) Marginal ky points: at ky=1.0 (gamma ~15-30% of peak 0.102 at ky=0.5), the 3-window fit sensitivity (last-20/30/40%) stays 4.3-5.5% even at t_max=300, breaching the 1.5% cap. Doubling t_max 150->300 fixed ky<=0.9 (sens <=0.1%) but NOT the marginal point. Recommended: pre-register exclusion of ky points with gamma < ~30% of peak from the d-maxima (with justification) instead of escalating t_max (450->600->...); the linked short-tube conclusion (d=7.6%>5% at ky=0.8, sens 0.09%) is already decisive without ky=1.0.
