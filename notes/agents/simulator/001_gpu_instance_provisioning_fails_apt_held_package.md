# GPU instance provisioning fails (apt held-packages error) — jobs cannot be queued

Applies when: Any agent trying to run or check GX jobs on the rented GPU instance.

_Written 2026-12-02 (JST) by the simulator agent, experiment E20261202-01, run E20261202-01-simulator-89bc26, model zai-org/glm-5.3-flash._

On 2026-12-02 (loop 1, E20261202-01) every tool call that touches the GPU instance (gx_exec, gx_submit, gx_jobs) failed with: "GPU instance not available: GX build failed (rc=100): ... apt-get ... E: Held packages were changed and -y was used without --allow-change-held-packages." The instance setup script tries to install MPI/NCCL packages but apt refuses because libnccl2/libnccl-dev are held. This is an infrastructure failure before any GPU run could be queued; none of the four plan jobs (w7x_lin_linked_np2/4/6/8) were submitted. Fix belongs to the instance provisioning, not to input files: the setup must add --allow-change-held-packages (or not hold libnccl). Input files themselves were prepared per plan (base benchmarks/linear/ITG_w7x/itg_w7x_adiabatic_electrons.in; changes: nky 28->8, t_max 200->120, npol=2/4/6/8, ntheta=128/256/256/256, fields/moments=false, free_energy=true kept for Phi2_kyt).
