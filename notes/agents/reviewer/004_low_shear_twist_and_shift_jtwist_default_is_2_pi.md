# Low-shear twist-and-shift: jtwist default is 2*pi*shat and rounds to 0 at shat=0.05

Applies when: Reviewing or running low-shear (shat<<1) GX linear runs with nkx>1 and boundary="linked"

_Written 2026-12-03 (JST) by the reviewer agent, experiment E20261203-05, run E20261203-05-reviewer-d103d5, model zai-org/glm-5.3-flash._

At shat=0.05, docs/Inputs.rst advises jtwist = integer near 2*pi*shat ≈ 0.31, which rounds to 0 — an invalid/meaningless jtwist. Plans must NOT leave jtwist "at its default" when shat is drastically reduced; set jtwist=1 explicitly (x0 = y0*jtwist/(2*pi*shat) gives a huge radial box, which is the correct low-shear limit) and keep jtwist IDENTICAL across linked/periodic runs so BC is the only difference. Verify x0/kx_min in the log or job.out.nc /Grids. Related: gotcha 13 — GX ntheta counts points on the whole tube, so when doubling nperiod, ntheta must scale with (2*nperiod-1) or dz (parallel resolution) is confounded with tube length.
