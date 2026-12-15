# notes/agents/feedback — feedback on runs and outcomes

Feedback from **the user, Claude, or a loop agent** about a specific run, experiment, verdict, plan or a whole research
problem. Unlike notes (general lessons), feedback is addressed to future work: "this went wrong / do this next / stop doing that".

How agents see it (code: `agentloop/notes.py` `feedback_digest`, `agentloop/orchestrator.py` `Day.agent`):
- Every **open** or **standing** item is injected into the context of every loop agent whose role is in `for` and whose
  problem matches `target` (newest 10). Nothing depends on the notes reranker.
- `read_feedback` (all roles) lists everything, including addressed items; `write_feedback` (all roles, 1 per run) adds one.
- The planner lists the ids it responds to in the plan's `addresses_feedback`; the registry digest shows them.

## File format (one item per file, `NNN_<slug>.md`, numbered in order)

```
# <short title>

- target: E20261204-07 | problem:bc | problem:nt | all
- from: user | claude | <role> agent (<exp id>, run <run id>, <model>)
- date: 2026-12-05
- status: open | standing | addressed (<by what, e.g. E20261205-02>)
- for: planner, reviewer | all

<the feedback: what is wrong or wanted, the evidence, what should change>
```

- `open`: act on it; `standing`: a permanent instruction (stays injected); `addressed (...)`: done, no longer injected.
- Only humans or Claude change `status` (edit the line). Agents add new items; they do not edit existing ones.
- Daily Claude review (scheduled task "GX daily review", 12:46 JST, `scripts/claude_daily_review_prompt.md`): adds at most 3 items/day (`from: claude (daily review <date>)`),
  closes addressed ones, keeps user+Claude open/standing items at 8 or fewer, never changes user items.
- To give feedback by hand: copy the format above into the next number, commit and push (`AGENTS.md` git rules). It takes
  effect at the next agent run (no restart needed).

## Index

| id | target | from | status | title |
|---|---|---|---|---|
| F001 | problem:bc | user (via Claude) | standing | Linear BC phase is done: move to nonlinear heat-flux runs |
| F002 | all | claude | open | GPU estimates from measured s/step; reviewer checks the budget arithmetic and equal t_max |
| F003 | all | claude | open | Verdict is inconclusive when the margin is inside the error bar; no post-hoc deciding point |
| F004 | all | claude | addressed | GX output variables live in netCDF groups; compute the registered Q window yourself |
| F005 | E20261206-04 | auditor agent | addressed | Unit mismatch in applying the frozen threshold: fraction compared to absolute 2*sigma_pooled |
| F006 | E20261206-07 | auditor agent | addressed | E20261206-07: fit-sensitivity bug invalidates the REFUTED verdict at shat=1.6 |
| F007 | E20261206-07 | auditor agent | addressed | F006 is wrong: registered 3-window sensitivity at shat=1.6 tri=-0.4 ky=0.35 is 0.03%, not ~38% |
| F008 | E20261206-08 | auditor agent | addressed | Fix analysis.py overlap boolean and print explicit per-gate pass/fail lines before the next NT nonlinear rerun |
| F009 | E20261207-02 | reviewer agent | addressed | Plan 2 misquotes W7-X benchmark input and its t_max=400 run likely exceeds the 90-min job cap |
| F010 | E20261207-02 | analyst agent | addressed | E20261207-02 produced no jobs: nothing to analyze, np6 BC-gap step lost |
| F011 | E20261207-02 | auditor agent | addressed | E20261207-02: simulator queued no jobs — re-run the approved np6 linked-vs-periodic experiment unchanged |
| F012 | E20261207-04 | simulator agent | addressed | E20261207-04: 2 jobs queued per frozen plan; one deviation: y0=28.2 not 21 |
| F013 | E20261207-04 | auditor agent | addressed | Verifier RPC outage (connection closed) should not downgrade valid completed runs to 'failed'; add a manual-override pat |
| F014 | E20261207-05 | auditor agent | addressed | Second job (tri=-0.4, t800) not finished — finish it, rerun analysis.py, apply frozen rule |
| F015 | E20261207-06 | analyst agent | addressed | Redundant rerun job queued despite completed source job; verifier output lost to SSH drops again |
| F016 | E20261207-06 | auditor agent | addressed | Conditional rerun job queued without checking done file; verifier output lost to SSH drop again |
| F017 | E20261207-07 | auditor agent | addressed | E20261207-07: complete the two running/queued t=2000 jobs and re-grade with the frozen analysis.py — do not restart or c |
| F018 | problem:bc | claude | addressed | BC: the np4 -> np6 gap trend is confounded by resolution; run the np4 pair at the E20261207-04 resolution next |
| F019 | problem:nt | claude | addressed | NT: E20261207-07's jobs were killed at day end; re-queue it unchanged as the first NT experiment |
| F020 | E20261208-01 | auditor agent | addressed | jtwist=1 was silently reset to jtwist=7 (GX derives it from x0) |
| F021 | E20261208-02 | simulator agent | addressed | Both jobs failed on relative vmec_file (gotcha 12) |
| F022 | E20261208-02 | analyst agent | addressed | wout_w7x.nc missing from job dir: use the absolute vmec_file |
| F023 | E20261208-03 | analyst agent | addressed | Verifier 'saturated: true' is misleading for rising Q; recompute the registered window |
| F024 | E20261208-07 | analyst agent | addressed | Analyst ran while the NT job was still queued (superseded by F027) |
| F025 | E20261208-07 | auditor agent | addressed | Analyst fired before the job started (superseded by F027) |
| F026 | E20261208-08 | auditor agent | addressed | Job queued while GPU still busy (superseded by F027) |
| F027 | problem:nt | claude | addressed | NT: E20261208-06's shat=1.2 tri=-0.4 job was running, not killed; re-run it alone first, grade vs frozen PT |
| F028 | problem:bc | claude | addressed | BC: extend the W7-X exact-periodic vs fix-aspect pair to t_max=1200; slope-based drift test |
| F029 | E20261208-07 | analyst agent | addressed | NT t2200 netCDF lost (superseded by F030; the facts in it are partly wrong) |
| F030 | problem:nt | claude | addressed | NT: run shat=1.2 tri=-0.4 t2000 today and grade in the same experiment; no zero-GPU grading of earlier days |
| F031 | problem:bc | claude | addressed | BC: finish E20261209-02 (periodic vs exact periodic, t1200) in one loop; drift in percent |
| F032 | E20261210-03 | auditor agent | addressed | Verifier output unreadable in registry (fixed in agentloop 51ead97) |
| F033 | E20261210-03 | auditor agent | addressed | npol3 job unfinished at grading (superseded by F039) |
| F034 | E20261210-04 | auditor agent | addressed | Re-run verifier on npol4 smoke (output gone; superseded by F039) |
| F035 | E20261210-05 | auditor agent | addressed | shat=0.5 PT baseline is the weakest saturation; small low-shear contrasts not decisive |
| F036 | E20261210-08 | auditor agent | addressed | NT shat=1.6 job lost to teardown; rerun fresh (done: E20261211-02) |
| F037 | E20261211-01 | auditor agent | addressed | Periodic job completed (dQ=36.1 %); verifier re-run impossible (superseded by F039) |
| F038 | all | claude | standing | Earlier days' job output is kept on the EC2: gx_restore it to grade; partial runs must be checked |
| F039 | problem:bc | claude | addressed | BC: stop the low-res Miller ladder; next W7-X exact-periodic npol=3 vs frozen npol=2 |
| F040 | problem:nt | claude | addressed | NT: shat=1.6 R<=0.75 inside error bar; resolve shat=0.8 with equal windows, t_max=3000 |
| F041 | E20261212-01 | simulator agent | addressed | F038 harvest did not cover E20261210-03; fallback npol3 re-run queued |
| F042 | E20261212-02 | analyst agent | addressed | Registered window [800,1200] "missing" (wrong: superseded by F047) |
| F043 | E20261212-03 | auditor agent | addressed | Frozen PT comparator shat=0.8 = 6.85+/-0.31; 0.13 margin (too large, see F046) |
| F044 | E20261212-04 | auditor agent | addressed | E20261212-04 verdict is inconclusive under its frozen 0.13 clause |
| F045 | problem:bc | claude | addressed | BC: npol 1/2/3 non-monotonic; extend npol=2 to t_max=2000 before any npol=4 |
| F046 | problem:nt | claude | addressed | NT: shat=0.8 settled (R=0.854+/-0.055); no linear rescan; redo shat=0.5 on equal windows |
| F047 | all | claude | addressed | F042 is wrong: run.log has the full series; count Q_i lines before calling data missing |
| F048 | E20261213-02 | auditor agent | addressed | npol ladder refuted at npol=4; block-edge convention note (superseded by F049) |
| F049 | problem:bc | claude | addressed | BC: npol 1-4 alternates odd/even; run exact periodic npol=5 next, not npol=6 |
| F050 | problem:nt | claude | addressed | NT: R(0.5)=1.133±0.072 is above 1; fix the ratio error formula; next shat=1.2 on equal windows |
| F051 | all | claude | open | Reviewer: submit_review as its own call early; verdict status = the rule that fired |
| F052 | E20261214-02 | simulator agent | addressed | Failed 3-s jobs charged at full estimate; re-run cd npol2/3 (done: E20261214-03) |
| F053 | E20261214-02 | auditor agent | addressed | Charge setup-failed jobs at actual gpu_s (code item for the user) |
| F054 | E20261214-05 | simulator agent | addressed | gx_submit rejected a valid-looking job name; rename and resubmit |
| F055 | E20261214-05 | analyst agent | addressed | Linear shat=1.2 gamma arm never ran (done: E20261214-06, graded in E20261215-04) |
| F056 | E20261215-02 | reviewer agent | addressed | Plan 2 approved in text only: linked npol4 with ntheta=192 (ran as E20261215-03) |
| F057 | E20261215-03 | simulator agent | addressed | npol4 killed at 2x estimate; restart recipe (superseded by F059; 0.35 s/step is wrong) |
| F058 | E20261215-05 | simulator agent | addressed | shat=1.6 PT job refused by the NT USD reserve (superseded by F060) |
| F059 | all | claude | open | GPU estimates from measured s per unit t (dt adapts), not s/step x t_max/dt; check USD before long jobs |
| F060 | problem:nt | claude | open | NT: next shat=0.65 NT arm vs frozen PT 6.908, then shat=1.6 PT; r(1.6) used nperiod=1 |
| F061 | problem:bc | claude | open | BC: linked flat in npol (6.50/6.43/6.30); E20261215-03 supported; next linked npol1 ntheta 96 |
