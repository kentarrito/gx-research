# Feedback on runs and outcomes: where it is and how to use it

1. Feedback from the user, Claude and loop agents about specific runs, experiments, verdicts, plans or whole problems is in
   `notes/agents/feedback/` (one file per item, `NNN_<slug>.md`, format and index in `notes/agents/feedback/README.md`).
   Read it before planning, reviewing or grading: it records what the user wants changed and what went wrong before.
   Each item has `target` (an experiment id such as E20261204-07, `problem:bc`, `problem:nt` or `all`), `from`, `date`,
   `status` (open / standing / addressed) and `for` (the roles that should act).

2. Loop agents receive every open/standing item for their role and problem automatically in their context (block
   "FEEDBACK"). `read_feedback` lists all items including addressed ones (filter by experiment id or `problem:bc`);
   `write_feedback` adds one (max 1 per run) about a concrete earlier run or decision, with evidence and what should change.
   General lessons still go to `write_note`.

3. Planners: list the feedback ids a plan responds to in the plan's `addresses_feedback`. Reviewers: an open item that a
   plan ignores is a reason to request changes. Humans or Claude set `status: addressed (...)` when an item is done;
   agents never edit existing feedback files.

4. Claude sessions working in this repo: read `notes/agents/feedback/` together with this README; when the user gives
   feedback on runs or outcomes in chat, record it there (from: user) so the loop agents see it at their next run.
