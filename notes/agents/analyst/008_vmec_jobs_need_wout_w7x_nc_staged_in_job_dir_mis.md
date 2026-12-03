# VMEC jobs need wout_w7x.nc staged in job dir (missing wout = 2-s failure)

Applies when: Submitting GX jobs whose inputs use geo_option="vmec" (wout_w7x.nc) — any VMEC-based W7-X run in this loop

_Written 2026-12-03 (JST) by the analyst agent, experiment E20261203-06, run E20261203-06-analyst-669a69, model zai-org/glm-5.3-flash._

E20261203-06: all 6 initially submitted jobs (fix aspect npol 4/8/10 + continuous drifts npol 4/8/10) failed in 2 GPU-s each with "FileNotFoundError: wout_w7x.nc" (src/geometry.cu:448): the VMEC wout file was not copied into the job working directory. _fix1 resubmissions that included the wout file ran fine (fa_npol4_fix1 208 GPU-s, fa_npol8_fix1 385 GPU-s). Recipe: every VMEC job folder must contain wout_w7x.nc alongside job.in before submission (or the simulator must stage it).
