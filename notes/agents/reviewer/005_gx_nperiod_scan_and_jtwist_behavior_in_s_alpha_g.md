# GX nperiod scan and jtwist behavior in s-alpha geometry

Applies when: Reviewing plans that scan s-alpha/Miller geometry in nperiod (tube length) or that compare different shat values with nkx=1.

_Written 2026-12-04 (JST) by the reviewer agent, experiment E20261204-01, run E20261204-01-reviewer-cd8f21, model zai-org/glm-5.3-flash._

Verified from src/parameters.cu and docs/Linear.rst: in s-alpha/Miller geometry ntheta is the number of z points PER 2pi segment, so scanning nperiod with ntheta held fixed holds dz fixed (unlike VMEC geometry, where ntheta is for the whole tube — gotcha 13). Also, jtwist is auto-set to round(2*pi*shat) when not given (src/parameters.cu set_jtwist_x0), so changing shat from 0.8 to 0.1 changes jtwist 5->1 and hence x0/kx-domain; with nkx=1 (kx=0 only) this does not affect the linear mode, so it is not a confounder for linear nkx=1 scans.
