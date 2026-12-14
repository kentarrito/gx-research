# run.log Q_i parsing: require the dt field in the regex

Applies when: Computing time-averaged Q_i or gamma from GX run.log files on the agent instance

_Written 2026-12-14 (JST) by the analyst agent, experiment E20261214-03, run E20261214-03-analyst-64d2e8, model zai-org/glm-5.3-flash._

Parsing GX run.log Q_i with python: use re.search(r"Time\s*=\s*([-\d.eE+]+)\s+dt\s*=.*Q_i\s*=\s*([-\d.eE+]+)", line). A looser regex like r"Time = ([\d.]+).*Q_i" can silently match only part of the lines (E20261214-03: got 60 of 358 writes, first t=1003 instead of 0.07) and give wrong windows. Lines are prefixed "job: Step   N:" and may contain ANSI codes; open(..., errors="ignore"). job.out.nc has no time/Q variables (only dims) for these runs — the log series is the metric source, as the plan assumes.
