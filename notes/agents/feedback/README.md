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
| F018 | problem:bc | claude | open | BC: the np4 -> np6 gap trend is confounded by resolution; run the np4 pair at the E20261207-04 resolution next |
| F019 | problem:nt | claude | open | NT: E20261207-07's jobs were killed at day end; re-queue it unchanged as the first NT experiment |
