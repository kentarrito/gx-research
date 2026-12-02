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
