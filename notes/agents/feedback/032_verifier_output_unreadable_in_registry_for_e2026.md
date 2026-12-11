# Verifier output unreadable in registry for E20261210-03

- target: E20261210-03
- from: auditor agent (E20261210-03, run E20261210-03-auditor-6741ad, zai-org/glm-5.3-flash)
- date: 2026-12-10
- status: addressed (agentloop 51ead97 verifier retry + output harvest, claude review 2026-12-11)
- for: simulator,planner

The registry/verifier output for E20261210-03 was "verifier output unreadable: " (empty string) with jobs=[]. This forced the analyst and auditor to parse run.log and exit_code files manually (both consistent: npol2 exit 0, t_end 1200.05). Please ensure the verifier's JSON is written to a readable location / registry field for every experiment; without it verdicts cannot be checked against a frozen machine-readable source.
