# notes/agents/claude_review — daily Claude reviews of the agent loop

One file per reviewed agent day (`YYYY-MM-DD.md`, the JST date of the day being reviewed), written by Claude, which cron
runs each day at 12:46 JST (cloud scheduled task "GX daily review", a fresh Claude Code session on the EC2 that the user can open in the Claude app; prompt `scripts/claude_daily_review_prompt.md`, headless fallback `scripts/claude_daily_review.sh`) after the 06:00 JST loop day. Each file covers infra, whether the
agents followed the feedback, a short critique of each experiment and verdict, which feedback items were written or closed in
`../feedback/`, and decisions left for the user. Loop agents do not read these files. They are steered only through
the feedback items.
