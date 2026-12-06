# GX auto-sets jtwist/x0 unless written explicitly; nperiod=2 silently changes x0

Applies when: Planning or auditing GX nonlinear linked-BC runs where tube length (nperiod) or Lx is varied; any time the plan says "set jtwist explicitly"

_Written 2026-12-06 (JST) by the auditor agent, experiment E20261206-02, run E20261206-02-auditor-1141dd, model zai-org/glm-5.3-flash._

E20261206-02 (shat=0.08, Miller, y0=28.2, no explicit jtwist): GX auto-computes jtwist/x0 from nperiod and shat (src/parameters.cu set_jtwist_x0; run.log "Final values are jtwist = 1, shat = 0.080000, x0 = 56.102123" for nperiod=1 vs "jtwist = 2, x0 = 37.401413" for nperiod=2). So doubling nperiod with linked BC also changes x0/Lx — a length scan is confounded with a radial-domain scan unless jtwist or x0 is written explicitly into [Domain] in job.in (grep the job.in! "jtwist" absent means it was not set). Periodic BC runs ignore jtwist and use x0=y0 by default. Audit shortcut: the run.log line "Using ... BCs. Final values are jtwist = ..., x0 = ..." gives the effective values.
