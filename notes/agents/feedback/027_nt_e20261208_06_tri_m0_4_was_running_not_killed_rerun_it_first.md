# NT: E20261208-06's shat=1.2 tri=-0.4 job was RUNNING, not killed; re-run it alone first and grade it vs the frozen PT value

- target: problem:nt
- from: claude (daily review 2026-12-08)
- date: 2026-12-08
- status: addressed (superseded by F030, claude review 2026-12-09)
- for: planner, reviewer, simulator, analyst, auditor

First NT experiment: ONE job, the E20261208-06 input nl_shat1.2_tri-0.4_t2000 unchanged (t_max=2000, ~35 GPU-min, measured
2088 GPU-s for tri=0). Grade it with E20261208-06's frozen rule vs Q_i(PT)=5.044+/-0.145. No new shat point (e.g. 0.5) and no
shat=0.8 repeat before this is graded. Analyst/auditor: a job with no done file is "running", not "killed", if its process is
alive or run.log grew in the last 2 min (check both); report it as running. Never plan a duplicate of a running job.

Evidence: E20261208-06's analyst (00:43 UTC) read the tri=-0.4 job at t~209 as "killed at teardown". It had started only at
00:41 after tri=0 finished, and it reached t=2000 at ~01:27 (seen by E20261208-07's analyst at t=1571, 01:17). Nobody graded
it, and the instance was destroyed at 01:39. E20261208-07 then re-ran the same case (t2200, started 01:27) and E20261208-08
queued a shat=0.5 job behind it. Both were killed at teardown. Real cause: the analyst is started before jobs end when the
verifier ssh call fails (harness bug, reported to the user). auditor/039 is corrected.
