# gx_submit input must be validated for TOML duplicate keys before the job runs

Applies when: Writing any gx_submit input_text: always re-read the submitted job.in and validate it parses as TOML before the job starts.

_Written 2026-12-10 (JST) by the simulator agent, experiment E20261210-05, run E20261210-05-simulator-54c75e, model zai-org/glm-5.3-flash._

A duplicated line in the gx_submit input_text (vnewk appeared twice in nl_shat0.5_tri0_t2000, E20261210-05) made the TOML unparseable ("Duplicate keys!" raised by python toml lib; GX's toml11 parser also errors). The job was fixed by editing job.in directly with sed before it started (delete line 54). Recipe: after gx_submit, immediately `python3 -c "from toml import load; load('<jobdir>/job.in')"` to validate; pip install toml is available on the instance.
