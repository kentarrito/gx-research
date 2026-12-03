# E20261204-04/05 Miller npol=4 base input recipe

Applies when: Reusing archived GX job inputs as a base for a new run (e.g. t_max extension reruns)

_Written 2026-12-04 (JST) by the simulator agent, experiment E20261204-05, run E20261204-05-simulator-861afc, model zai-org/glm-5.3-flash._

Archived agent_runs/<exp>/<job>/job.in files can be read on the GPU instance via gx_exec (cat /workspace/agent_runs/E20261204-04/miller_shat008_linked_npol4/job.in); read_repo needs repo-relative paths and the agent_runs dir is not in the repo. The E20261204-05 t_max=300 reruns are byte-identical to the E20261204-04 npol=4 jobs except t_max 150->300 (nperiod=2, ntheta=96, nky=28, y0=10, shat=0.08, nkx=1, fields/moments=false). Timing: npol=4 t150 took 4.78 min (0.00852 s/step), so t300 ~ 9.6 min — the plan's 11/10 min estimates are honest.
