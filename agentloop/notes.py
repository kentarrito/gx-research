"""Agent memory: notes in notes/agents/<role>/NNN_<slug>.md, and the knowledge-notes pool built from all notes.

Agents may read every note but write only in their own role folder (numbered automatically). The hand-written files
notes/agents/0*.md are read-only for agents. Before each agent run the pool is rebuilt (notes written in an earlier
stage of the same loop are already visible) and served by the base Qwen3-Reranker-4B through seimei's NoteSession.
"""
from __future__ import annotations

import csv
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

from . import config as C

ROLE_INSTRUCTION = {
    "planner": "plans the next small GX gyrokinetic experiment (hypothesis, pre-registered success rule, runs, GPU cost)",
    "reviewer": "reviews proposed GX experiment plans for novelty against the literature, feasibility in GX, and cost",
    "simulator": "writes GX input files, submits GX jobs on a rented GPU and fixes failing runs",
    "analyst": "computes the pre-registered numbers from finished GX runs (netCDF outputs) and writes a result summary",
    "auditor": "audits a finished GX experiment against its pre-registered success rule and records a verdict",
}

PROMPT_SECTION = (
    "## Notes from the shared memory\n"
    "A tool result may end with a `<Note>` block. The system picked it from notes/agents/ (lessons written by earlier "
    "agents and humans) because it may apply now. Follow it if its condition matches your current situation; ignore it "
    "otherwise. Notes can be wrong: trust measured numbers and verifier output over a note."
)


def rel(p: Path) -> str:
    """Repo-style path of a note (also when NOTES_DIR is redirected for tests)."""
    try:
        return p.relative_to(C.REPO).as_posix()
    except ValueError:
        return "notes/agents/" + p.relative_to(C.NOTES_DIR).as_posix()


def slug(title: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")
    return (s or "note")[:48]


def role_dir(role: str) -> Path:
    if role not in C.ROLES:
        raise ValueError(role)
    d = C.NOTES_DIR / role
    d.mkdir(parents=True, exist_ok=True)
    return d


def next_number(role: str) -> int:
    nums = [int(m.group(1)) for p in role_dir(role).glob("*.md") if (m := re.match(r"(\d+)_", p.name))]
    return max(nums, default=0) + 1


def write_note(role: str, title: str, applies_when: str, body: str, meta: Dict[str, Any]) -> Path:
    title = " ".join(title.split())[:120]
    body = body.strip()
    if not title or not body:
        raise ValueError("title and body are required")
    if len(body) > C.NOTE_MAX_CHARS:
        raise ValueError(f"body is {len(body)} chars; keep a note under {C.NOTE_MAX_CHARS} (one lesson per note)")
    p = role_dir(role) / f"{next_number(role):03d}_{slug(title)}.md"
    head = (f"# {title}\n\nApplies when: {' '.join(applies_when.split())[:300] or 'always'}\n\n"
            f"_Written {meta.get('date', '')} (JST) by the {role} agent, experiment {meta.get('exp_id', '-')}, "
            f"run {meta.get('run_id', '-')}, model {meta.get('model', '-')}._\n\n")
    p.write_text(head + body + "\n", encoding="utf-8")
    return p


def list_notes() -> List[Dict[str, str]]:
    out = []
    for p in sorted(C.NOTES_DIR.rglob("*.md")):
        if p.name == "README.md":
            continue
        rel = rel(p)
        first = next((l[2:].strip() for l in p.read_text(encoding="utf-8").splitlines() if l.startswith("# ")), p.stem)
        out.append({"path": rel, "title": first, "chars": str(p.stat().st_size)})
    return out


# ------------------------------------------------------------------------------------------------ pool
def _split_human(p: Path) -> List[Dict[str, str]]:
    """Hand-written notes: one entry per numbered item or '## ' section (max ~1500 chars)."""
    text = p.read_text(encoding="utf-8")
    parts = re.split(r"\n(?=## |\d+\. )", text)
    out = []
    title = next((l[2:].strip() for l in text.splitlines() if l.startswith("# ")), p.stem)
    for i, part in enumerate(parts):
        part = part.strip()
        if len(part) < 80 or part.startswith("# ") and len(parts) > 1 and i == 0 and len(part) < 300:
            continue
        out.append({"id": f"{rel(p)}#{i}", "knowledge": f"[{title}] {part[:1500]}",
                    "condition": ""})
    return out


def _agent_note(p: Path) -> Dict[str, str]:
    text = p.read_text(encoding="utf-8")
    title = next((l[2:].strip() for l in text.splitlines() if l.startswith("# ")), p.stem)
    m = re.search(r"^Applies when: (.*)$", text, re.M)
    body = re.sub(r"^# .*\n|^Applies when: .*\n|^_Written .*_\n", "", text, flags=re.M).strip()
    return {"id": rel(p), "knowledge": f"{title}\n{body[:1800]}",
            "condition": m.group(1).strip() if m else ""}


def build_pool() -> List[Dict[str, str]]:
    entries: List[Dict[str, str]] = []
    for p in sorted(C.NOTES_DIR.glob("0*.md")):
        if p.name.startswith(("02_experiment_log",)):   # the chronological log is history, not advice
            continue
        entries += _split_human(p)
    for role in C.ROLES:
        d = C.NOTES_DIR / role
        if d.is_dir():
            entries += [_agent_note(p) for p in sorted(d.glob("*.md"))]
    return entries


def write_bundle(role: str, out_dir: Path) -> Optional[Path]:
    entries = build_pool()
    if not entries:
        return None
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "pool.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["id", "tool", "knowledge", "condition", "tags", "step"])
        w.writeheader()
        for e in entries:
            w.writerow({"id": e["id"], "tool": "any", "knowledge": e["knowledge"], "condition": e["condition"], "tags": "",
                        "step": ""})
    manifest = {
        "name": f"gx_notes_{role}",
        "description": "notes/agents/** for the GX agent loop (built per agent run by agentloop/notes.py)",
        "reranker_instruction": (
            f"An AI agent that {ROLE_INSTRUCTION[role]} for research with the GX gyrokinetic plasma code. The Query is its "
            "run so far and the current point; the Document is a note from the team's shared memory that could be appended "
            "to its latest tool result now. Answer yes only if the note's condition matches the agent's current situation "
            "and following it now would avoid a mistake or save cost; answer no if it does not apply here, the agent "
            "already follows it, or it would distract it."),
        "prompt_section": PROMPT_SECTION,
        "default_tau": C.NOTE_TAU,
        "min_step": C.NOTE_MIN_STEP,
        "cooldown_steps": C.NOTE_COOLDOWN,
        "max_notes": C.NOTE_MAX_PER_RUN,
        "draft_review": False,
        "trigger_tools": [],
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False), encoding="utf-8")
    return out_dir


# ------------------------------------------------------------------------------------------------ feedback (user 2026-12-05)
# notes/agents/feedback/NNN_<slug>.md, one piece of feedback per file, written by the user, Claude or a loop agent about a
# run, an experiment, a verdict, a plan or a whole problem. Header lines ("- key: value") make it machine-readable:
#   target: E20261204-07 | problem:bc | problem:nt | all      for: planner, reviewer | all
#   from:   user | claude | <role> agent (...)                   status: open | standing | addressed (<how/where>)
# open/standing entries are injected into every agent's context (orchestrator), filtered by problem and role.
FB_KEYS = ("target", "from", "date", "status", "for")


def parse_feedback(p: Path) -> Dict[str, str]:
    text = p.read_text(encoding="utf-8")
    d = {"path": rel(p), "id": "F" + (re.match(r"(\d+)_", p.name).group(1) if re.match(r"(\d+)_", p.name) else p.stem),
         "title": next((l[2:].strip() for l in text.splitlines() if l.startswith("# ")), p.stem)}
    for k in FB_KEYS:
        m = re.search(rf"^- {k}:\s*(.*)$", text, re.M | re.I)
        d[k] = m.group(1).strip() if m else ""
    d["body"] = re.sub(r"^# .*\n|^- (?:%s):.*\n" % "|".join(FB_KEYS), "", text, flags=re.M | re.I).strip()
    return d


def all_feedback() -> List[Dict[str, str]]:
    if not C.FEEDBACK_DIR.is_dir():
        return []
    return [parse_feedback(p) for p in sorted(C.FEEDBACK_DIR.glob("[0-9]*.md"))]


def _fb_applies(fb: Dict[str, str], problem: str, role: str) -> bool:
    if not fb["status"].lower().startswith(("open", "standing")):
        return False
    tgt = fb["target"].lower()
    if problem and tgt.startswith("problem:") and tgt.split(":", 1)[1].strip() != problem:
        return False
    m = re.match(r"(e\d{8}-\d+)", tgt)
    if problem and m:                       # feedback on an experiment goes to that experiment's problem only
        try:
            from . import registry as R
            from .problems import problem_of
            if problem_of(R.load(m.group(1).upper())) != problem:
                return False
        except Exception:
            pass
    roles = [r.strip().lower() for r in re.split(r"[,\s]+", fb["for"]) if r.strip()]
    return not roles or "all" in roles or role in roles


def feedback_digest(problem: str, role: str, max_items: int = C.FEEDBACK_CTX_MAX) -> str:
    """Text block of the open/standing feedback that applies to this role and problem (newest last)."""
    items = [f for f in all_feedback() if _fb_applies(f, problem, role)]
    human = [f for f in items if "agent" not in f["from"].lower()]
    agent = [f for f in items if "agent" in f["from"].lower()][-C.FEEDBACK_CTX_AGENT_MAX:]
    items = (human + agent)[-max_items:]
    if not items:
        return ""
    out = ["FEEDBACK on earlier runs (notes/agents/feedback/; from the user, Claude or other agents). Follow it unless "
           "measured data contradict it; if your work addresses an item, say so (planner: list its id in the plan's "
           "addresses_feedback). Full text: read_repo <path>."]
    for f in items:
        body = " ".join(f["body"].split())
        out.append(f"- {f['id']} [{f['status']}; from {f['from']}; target {f['target']}; {f['date']}] {f['title']}\n  "
                   f"{body[:700]}{' ...' if len(body) > 700 else ''}  ({f['path']})")
    return "\n".join(out)


def write_feedback(author: str, target: str, title: str, body: str, for_roles: str, date: str) -> Path:
    title = " ".join(title.split())[:120]
    body = body.strip()
    if not title or not body or not target.strip():
        raise ValueError("title, target and body are required")
    if len(body) > C.NOTE_MAX_CHARS:
        raise ValueError(f"body is {len(body)} chars; keep feedback under {C.NOTE_MAX_CHARS}")
    C.FEEDBACK_DIR.mkdir(parents=True, exist_ok=True)
    nums = [int(m.group(1)) for p in C.FEEDBACK_DIR.glob("*.md") if (m := re.match(r"(\d+)_", p.name))]
    p = C.FEEDBACK_DIR / f"{max(nums, default=0) + 1:03d}_{slug(title)}.md"
    p.write_text(f"# {title}\n\n- target: {' '.join(target.split())[:120]}\n- from: {author}\n- date: {date}\n"
                 f"- status: open\n- for: {' '.join(for_roles.split())[:80] or 'all'}\n\n{body}\n", encoding="utf-8")
    return p
