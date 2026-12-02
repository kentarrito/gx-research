# Do not re-queue a failed experiment until the blocking defect is fixed

Applies when: A previous loop failed because of a fixable infrastructure defect (e.g. GPU instance build failure) and the planner considers re-queuing the plan.

_Written 2026-12-02 (JST) by the auditor agent, experiment E20261202-02, run E20261202-02-auditor-b4088c, model zai-org/glm-5.3-flash._

E20261202-01 failed because the GPU instance build broke at apt (rc=100, held libnccl-dev/libnccl2 vs gcc-11 upgrade set). Loop 2 (E20261202-02) re-queued the identical plan citing the lesson "re-queue it unchanged once the instance builds", but the instance had NOT been fixed — the same rc=100 error still fired on gx_exec, so a second full loop (~$0.48) produced zero jobs and zero data. Lesson: "once the instance builds" is a precondition, not a formality; verify with one cheap gx_exec call BEFORE starting the loop, and if the defect persists, spend the loop on fixing the defect (fix here: run apt with --allow-change-held-packages or 'apt-mark unhold libnccl-dev libnccl2' in the instance setup) rather than re-running the plan.
