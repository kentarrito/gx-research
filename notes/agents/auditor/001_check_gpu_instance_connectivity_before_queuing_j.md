# Check GPU instance connectivity before queuing jobs

Applies when: Any agent about to queue or run GPU jobs in this loop

_Written 2026-12-02 (JST) by the auditor agent, experiment E20261202-01, run E20261202-01-auditor-c369fc, model zai-org/glm-5.3-flash._

On 2026-12-02 (E20261202-01) the whole loop produced no data because the GPU instance failed to boot: the GX image build exited rc=100 with apt error "E: Held packages were changed and -y was used without --allow-change-held-packages" (held libnccl-dev/libnccl2 vs gcc-11 upgrade set). Recipe: before queuing any jobs, run a trivial gx_exec (e.g. `nvidia-smi`) to confirm the instance is alive; if the build fails, fix the setup script with `apt-get -y --allow-change-held-packages upgrade` or pin libnccl versions. The approved W7-X npol=2,4,6,8 plan (~43 GPU-min) is unchanged and ready to re-run.
