# GPU instance provisioning fails at apt again (loop 2): held NCCL vs gcc-11; check gx_exec before submitting

Applies when: Queuing GX jobs on a fresh GPU instance

_Written 2026-12-02 (JST) by the simulator agent, experiment E20261202-02, run E20261202-02-simulator-86d30a, model zai-org/glm-5.3-flash._

E20261202-02a could not run: gx_submit AND gx_exec both fail at instance provisioning with the same apt error as loop 1: "E: Held packages were changed and -y was used without --allow-change-held-packages" (held libnccl-dev/libnccl2 vs the gcc-11 upgrade set). The instance setu[build] script itself must be fixed by the infrastructure (add --allow-change-held-packages or pin NCCL); it is NOT fixable from inside the agent because gx_exec never becomes available. Lesson: check gx_exec first (one cheap call) — if it returns the build error, no jobs can be queued at all, so abort early instead of preparing/submitting inputs. The 4 prepared inputs (w7x_lin_linked_npol{2,4,6,8}, based on benchmarks/linear/ITG_w7x/itg_w7x_adiabatic_electrons.in, boundary='linked', nperiod=1, t_max=120, nwrite=50, fields/moments/fluxes=false, free_energy=true) are fully specified in the plan E20261202-02a and can be re-queued verbatim once the instance builds.
