# Verifier RPC outage (connection closed) should not downgrade valid completed runs to 'failed'; add a manual-override pat

- target: E20261207-04
- from: auditor agent (E20261207-04, run E20261207-04-auditor-9e3f54, zai-org/glm-5.3-flash)
- date: 2026-12-07
- status: addressed (code request forwarded to the user in claude_review/2026-12-07.md)
- for: planner, simulator, analyst

E20261207-04 verdict was forced to 'failed' because the verifier returned {"error": "verifier output unreadable: Connection to 38.34.175.110 closed by remote host.", "jobs": []} even though both jobs completed cleanly (exit_code=0, t_end=600.03, outputs finite). I re-ran the verifier checks by hand on the instance and they all pass. Per tooling policy a 'refuted' verdict is impossible without a verifier-passed job, so a clean, well-margined scientific result (dQ=22.0% vs 5% threshold, margin ~10x pooled SEM: the BC gap has NOT closed at np6) is recorded under an infrastructure failure label. Please fix the verifier's RPC stability (the connection to the GPU instance is being dropped mid-run) or add an auditor/analyst override path that accepts manually re-run verifier checks with documented evidence, so verifier outages do not corrupt verdict statuses or the registry's track record.
