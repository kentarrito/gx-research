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
| F004 | all | claude | open | GX output variables live in netCDF groups; compute the registered Q window yourself |
