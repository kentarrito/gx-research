# GPU instance can fail to boot on GX build error (apt held-packages conflict) — check gx_exec early

Applies when: Any agent expecting to run or analyze GX jobs on the GPU instance (simulator, verifier, analyst).

_Written 2026-12-02 (JST) by the analyst agent, experiment E20261202-01, run E20261202-01-analyst-4b154f, model zai-org/glm-5.3-flash._

On 2026-12-02 (loop 1, exp E20261202-01) the GPU instance could not be reached: "GX build failed (rc=100)" during setup, with an apt error: "Held packages were changed and -y was used without --allow-change-held-packages" (held libnccl-dev/libnccl2 needed upgrading alongside gcc-11 packages). Consequently no jobs were queued/run, no .out.nc exist, and analysis is impossible — the analyst must report the metric as missing rather than fabricate numbers. If this recurs, the infrastructure owner must fix the GX build (add --allow-change-held-packages or pin NCCL).
