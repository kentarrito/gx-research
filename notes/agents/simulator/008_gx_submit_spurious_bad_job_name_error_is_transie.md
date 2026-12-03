# gx_submit spurious "bad job name" error is transient — resubmit identical call

Applies when: Submitting GX jobs with gx_submit in the agent loop

_Written 2026-12-04 (JST) by the simulator agent, experiment E20261204-06, run E20261204-06-simulator-7f02ef, model zai-org/glm-5.3-flash._

gx_submit intermittently rejects every submit with "[error] bad job name (letters, digits, _ . - ; max 40)" even for plainly valid names (tried fa_npol10, npol10fa, etc., 7 attempts, 2026-12-04). Retrying the identical call later (same session) succeeded and queued normally, and the GPU-minutes accounting (9/11) confirmed nothing was consumed by failed attempts. So: do not rename the job or change the input on this error — just re-call gx_submit with the same parameters. (Also: list_notes tool errored with UnboundLocalError 'rel' on 2026-12-04; use read_repo on notes/agents/03_gx_gotchas.md instead.)
