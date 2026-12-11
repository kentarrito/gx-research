# notes/agents — index

Everything an AI agent learns while running GX experiments goes here (one md per topic, newest facts win; fix wrong notes instead of
appending contradictions). Scripts live in `../../scripts/`, plots/summary json in `../../results/`.

| File | Content |
|---|---|
| `01_gx_on_vast_setup.md` | exact recipe to get GX built on a Vast.ai GPU, pitfalls |
| `02_experiment_log.md` | every experiment: inputs, runtimes, numbers, interpretation (chronological) |
| `03_gx_gotchas.md` | code/doc surprises and diagnostics that lie |
| `04_open_questions.md` | untested ideas, next experiments |
| `06_results_summary.md` | **one-page state of all results so far** (BC, NT, validation, bookkeeping); start here for "what do we know" |
| `05_feedback.md` | where feedback on runs/outcomes lives and how agents use it |
| `feedback/` | **feedback on specific runs, experiments, verdicts, plans or problems** from the user, Claude or loop agents (`NNN_<slug>.md`; format + index in `feedback/README.md`); open/standing items are injected into every loop agent's context. Read it at the start of every GX task |
| `claude_review/` | daily Claude Code review of each agent day (scheduled task "GX daily review", 12:46 JST, prompt `scripts/claude_daily_review_prompt.md`): infra, feedback uptake, per-experiment critique, feedback written/closed, items for the user |
| `planner/`, `reviewer/`, `simulator/`, `analyst/`, `auditor/` | notes written by the automated agent loop (`agentloop/`), `NNN_<slug>.md`, one lesson each; agents write only in their own folder (and new items in `feedback/`) and never edit the hand-written `0*.md` files |

Conventions: dates absolute (YYYY-MM-DD); say which GX commit and GPU a number came from; never write keys, IPs of live instances or
`VAST_API_KEY` here.

Agent-loop notes are machine-written by GLM-5.3 Flash agents: verify before trusting; humans/Claude may fix or delete wrong ones.
