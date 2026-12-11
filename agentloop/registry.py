"""Experiment registry (the findings store): one small json per experiment in results/agent_loop/experiments/.

The planner reads past entries (hypothesis, pre-registered rule, verdict, lessons); the auditor writes the verdict.
`preregistered` is frozen when the reviewer approves the plan: later stages can read it but not change it.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from . import config as C

EXP_DIR = C.RESULTS_DIR / "experiments"


def _path(exp_id: str) -> Path:
    EXP_DIR.mkdir(parents=True, exist_ok=True)
    return EXP_DIR / f"{exp_id}.json"


def new(date: str, loop: int, goal: str, problem: str = "bc") -> Dict[str, Any]:
    EXP_DIR.mkdir(parents=True, exist_ok=True)
    n = len(list(EXP_DIR.glob(f"E{date.replace('-', '')}-*.json"))) + 1
    e = {"id": f"E{date.replace('-', '')}-{n:02d}", "date_jst": date, "loop": loop, "problem": problem, "goal": goal,
         "status": "planning",
         "created": C.utc_now(), "plans": [], "review": None, "plan": None, "preregistered": None, "jobs": [],
         "verifier": None, "results": None, "verdict": None, "cost_usd": {}, "agent_runs": [], "events": []}
    save(e)
    return e


def save(e: Dict[str, Any]) -> None:
    _path(e["id"]).write_text(json.dumps(e, indent=1, ensure_ascii=False, default=str), encoding="utf-8")


def load(exp_id: str) -> Dict[str, Any]:
    return json.loads(_path(exp_id).read_text(encoding="utf-8"))


def event(e: Dict[str, Any], msg: str) -> None:
    e["events"].append({"t": C.utc_now(), "msg": msg})
    save(e)


def all_entries() -> List[Dict[str, Any]]:
    if not EXP_DIR.exists():
        return []
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(EXP_DIR.glob("E*.json"))]


def _harvest_line(e: Dict[str, Any]) -> str:
    d = C.OUTPUTS / e["id"]
    if not d.is_dir():
        return ""
    jobs = sorted(p.name for p in d.iterdir() if p.is_dir())
    left = e.get("unfinished_at_teardown")
    return (f"\n  output kept on the EC2 (gx_restore {e['id']}): {', '.join(jobs)}"
            + (f"; PARTIAL (unfinished at teardown): {', '.join(left)}" if left else "")) if jobs else ""


def digest(max_items: int = 12, problem: str = "") -> str:
    """Short text of past experiments for the planner (newest last); with `problem`, only that problem's experiments."""
    from .problems import problem_of
    lines = []
    entries = [e for e in all_entries() if not problem or problem_of(e) == problem]
    for e in entries[-max_items:]:
        plan = e.get("plan") or {}
        v = e.get("verdict") or {}
        lines.append(
            f"- {e['id']} [{e.get('status')}] {plan.get('title', '(no plan approved)')}\n"
            f"  hypothesis: {str(plan.get('hypothesis', ''))[:300]}\n"
            f"  verdict: {v.get('status', '-')}: {str(v.get('summary', ''))[:400]}\n"
            f"  lessons: {'; '.join(str(x)[:200] for x in (v.get('lessons') or [])[:3])}"
            + (f"\n  addressed feedback: {', '.join(map(str, plan['addresses_feedback']))}" if plan.get("addresses_feedback") else "")
            + _harvest_line(e))
    return "\n".join(lines) or "(no experiments yet)"
