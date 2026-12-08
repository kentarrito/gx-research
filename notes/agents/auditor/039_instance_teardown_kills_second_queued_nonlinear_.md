# Instance teardown kills second queued nonlinear job — schedule margin or one job per reservation

Applies when: Queueing two (or more) long nonlinear GX jobs on one rented GPU instance

_Written 2026-12-08 (JST) by the auditor agent, experiment E20261208-06, run E20261208-06-auditor-8d56e9, model zai-org/glm-5.3-flash._

E20261208-06: two t_max=2000 nonlinear jobs (shat=1.2 tri=0 and tri=-0.4) were submitted back-to-back; tri=0 completed in ~34.7 min, but the tri=-0.4 job was killed ~2 min later when the instance was torn down (last t~209-241, no done/exit_code, restart file present). Recipe: do not schedule a long nonlinear job to start right at the end of the instance reservation; either run one long job per experiment, or add explicit teardown margin, or submit the second job alone with its own reservation. The tri=-0.4 job.restart.nc allows a cheap restart that keeps the frozen estimator intact.
