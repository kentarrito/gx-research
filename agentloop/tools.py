"""seimei tools for the GX agent roles. They reach the orchestrator through a contextvar (RT) set per agent run.

Safety: no tool runs code on the EC2. `gx_exec` runs shell commands on the rented GX instance (no secrets there);
`read_repo` is read-only and confined to gx-research; `write_note` writes only notes/agents/<own role>/. GPU jobs go
through `gx_submit`, which checks the plan's GPU-minute budget and reserves the worst-case cost in the ledger first.
"""
from __future__ import annotations

import asyncio
import contextvars
import json
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

from seimei.tools.base import BaseTool
from seimei.tools.web_search import WebSearchTool

from . import config as C
from . import notes as N
from . import registry as R
from .gx import clip, valid_job_name
from .ledger import BudgetExceeded, Ledger

RT: contextvars.ContextVar["Runtime"] = contextvars.ContextVar("agentloop_runtime")


@dataclass
class Runtime:
    """Per agent run: what the tools may touch, plus counters for the run record."""
    role: str
    exp: Dict[str, Any]
    ledger: Ledger
    paths: C.Paths
    gx_future: Optional["asyncio.Future[Any]"] = None   # resolves to a GX backend (provisioned by the orchestrator)
    run_id: str = ""
    problem: str = ""
    counters: Dict[str, Any] = field(default_factory=lambda: {"web_queries": 0, "lit_queries": 0, "tool_errors": 0,
                                                              "notes_written": [], "jobs_submitted": [], "gx_exec": 0,
                                                              "feedback_written": [], "gx_patches": 0})
    seen_urls: Set[str] = field(default_factory=set)
    submitted: Dict[str, Any] = field(default_factory=dict)  # role output (plan / review / result / verdict)

    async def gx(self):
        if self.gx_future is None:
            raise RuntimeError("no GPU instance for this run")
        return await asyncio.wait_for(asyncio.shield(self.gx_future), timeout=2400)


def rt() -> Runtime:
    return RT.get()


def err(msg: str) -> str:
    rt().counters["tool_errors"] += 1
    return f"[error] {msg}"


def _json_arg(raw: Any, what: str) -> Any:
    if isinstance(raw, (dict, list)):
        return raw
    try:
        return json.loads(raw)
    except Exception as e:
        raise ValueError(f"{what} must be valid JSON ({e})")


# ------------------------------------------------------------------------------------------------ memory
class ListNotesTool(BaseTool):
    name = "list_notes"
    description = ("List the shared notes in notes/agents/ (hand-written GX notes and notes by earlier agents, grouped by "
                   "role folder). Read one with read_repo.")
    parameters = {"type": "object", "properties": {}, "required": []}

    async def __call__(self, shared_ctx, messages, **kw) -> str:
        rows = N.list_notes()
        return "\n".join(f"{r['path']}  ({r['chars']} B)  {r['title']}" for r in rows) or "(no notes)"


class ReadRepoTool(BaseTool):
    name = "read_repo"
    description = ("Read a text file of the gx-research repo (read-only), e.g. notes/agents/03_gx_gotchas.md, "
                   "notes/research_ideas/03_low_shear_boundary_conditions.md, scripts/analyze_linear.py, "
                   "results/agent_loop/experiments/<id>.json. Paths are relative to the repo root.")
    parameters = {"type": "object", "properties": {
        "path": {"type": "string", "description": "repo-relative path"},
        "offset": {"type": "integer", "description": "character offset to start from (for long files)"}},
        "required": ["path"]}

    async def __call__(self, shared_ctx, messages, path: str = "", offset: int = 0, **kw) -> str:
        raw = str(path).strip().lstrip("/")
        p = (C.REPO / raw).resolve()
        if raw.startswith("notes/agents") and C.NOTES_DIR != C.REPO / "notes" / "agents":
            p = (C.NOTES_DIR / raw[len("notes/agents"):].lstrip("/")).resolve()
            if not str(p).startswith(str(C.NOTES_DIR.resolve())):
                return err("path outside the repo")
        elif not str(p).startswith(str(C.REPO.resolve())):
            return err("path outside the repo")
        rel = p.relative_to(C.REPO.resolve()) if str(p).startswith(str(C.REPO.resolve())) else Path("notes")
        if (rel.parts and rel.parts[0] in (".git", ".agentloop")) or p.name.startswith(".env"):
            return err("not readable")
        if p.is_dir():
            return "\n".join(sorted(x.name + ("/" if x.is_dir() else "") for x in p.iterdir() if not x.name.startswith(".")))
        if not p.is_file():
            return err(f"no such file: {path}")
        text = p.read_text(encoding="utf-8", errors="replace")
        o = max(int(offset or 0), 0)
        chunk = text[o:o + 2600]
        more = f"\n[... {len(text) - o - 2600} more chars; call again with offset={o + 2600}]" if len(text) > o + 2600 else ""
        return chunk + more


class WriteNoteTool(BaseTool):
    name = "write_note"
    description = ("Save ONE reusable lesson to the shared memory (notes/agents/<your role>/NNN_<slug>.md) so later agents "
                   "avoid the same mistake or reuse a working recipe. Write facts you verified (input keys that worked, "
                   "errors and their fixes, costs, what the literature already covers). Not for progress reports.")
    parameters = {"type": "object", "properties": {
        "title": {"type": "string", "description": "short title of the lesson"},
        "applies_when": {"type": "string", "description": "the situation in which a later agent should read this note"},
        "body": {"type": "string", "description": "the lesson, with evidence (numbers, file names, error text)"}},
        "required": ["title", "applies_when", "body"]}

    async def __call__(self, shared_ctx, messages, title: str = "", applies_when: str = "", body: str = "", **kw) -> str:
        r = rt()
        if len(r.counters["notes_written"]) >= C.NOTE_WRITE_MAX_PER_RUN:
            return err(f"note limit reached ({C.NOTE_WRITE_MAX_PER_RUN} per run)")
        try:
            p = N.write_note(r.role, title, applies_when, body, {"date": r.paths.date, "exp_id": r.exp["id"],
                                                                  "run_id": r.run_id, "model": C.ROLE_CFG[r.role].model})
        except ValueError as e:
            return err(str(e))
        rel = N.rel(p)
        r.counters["notes_written"].append(rel)
        return f"saved {rel}"


class ReadRegistryTool(BaseTool):
    name = "read_registry"
    description = ("Past and current experiments of this research loop. Without exp_id: a digest of all experiments "
                   "(hypothesis, verdict, lessons). With exp_id: that experiment's full record (plan, pre-registered "
                   "rule, jobs, verifier output, results, verdict).")
    parameters = {"type": "object", "properties": {"exp_id": {"type": "string"}}, "required": []}

    async def __call__(self, shared_ctx, messages, exp_id: str = "", **kw) -> str:
        if not exp_id:
            return R.digest()
        try:
            e = R.load(exp_id.strip())
        except Exception:
            return err(f"no experiment {exp_id}")
        e = {k: v for k, v in e.items() if k not in ("events", "agent_runs")}
        return clip(json.dumps(e, ensure_ascii=False, default=str), 6000)


class ReadFeedbackTool(BaseTool):
    name = "read_feedback"
    description = ("Feedback on earlier runs, experiments, verdicts and plans (notes/agents/feedback/), written by the user, "
                   "Claude or other agents. Open/standing items for your role are already in your context; this tool also "
                   "shows addressed items. Optional filter: a target such as an experiment id (E20261204-07) or "
                   "'problem:bc'.")
    parameters = {"type": "object", "properties": {"target": {"type": "string"}}, "required": []}

    async def __call__(self, shared_ctx, messages, target: str = "", **kw) -> str:
        t = (target or "").strip().lower()
        items = [f for f in N.all_feedback() if not t or t in f["target"].lower() or t in f["body"].lower()]
        if not items:
            return "(no feedback" + (f" matching {target!r})" if t else ")")
        return clip("\n\n".join(f"{f['id']} [{f['status']}; from {f['from']}; target {f['target']}; for {f['for']}; "
                                 f"{f['date']}] {f['title']} ({f['path']})\n{f['body'][:1200]}" for f in items), 6000)


class WriteFeedbackTool(BaseTool):
    name = "write_feedback"
    description = ("Leave feedback on a specific run, experiment, verdict or plan for later agents (saved in "
                   "notes/agents/feedback/, shown to every later agent it applies to until a human marks it addressed). "
                   "Use it for a concrete problem or request about earlier work (e.g. 'E20261204-07: all jobs were killed "
                   "at 2x the estimate; estimates for npol>=8 must use the measured s/step'), not for general lessons "
                   "(write_note) or progress reports. Check the FEEDBACK in your context / read_feedback first and do not "
                   "repeat an item that already says the same thing.")
    parameters = {"type": "object", "properties": {
        "target": {"type": "string", "description": "what it is about: an experiment id, 'problem:bc', 'problem:nt' or 'all'"},
        "title": {"type": "string"},
        "body": {"type": "string", "description": "the issue, the evidence (numbers, files), and what should change"},
        "for_roles": {"type": "string", "description": "comma-separated roles that should act on it (planner, reviewer, "
                                                       "simulator, analyst, auditor) or 'all'"}},
        "required": ["target", "title", "body", "for_roles"]}

    async def __call__(self, shared_ctx, messages, target: str = "", title: str = "", body: str = "", for_roles: str = "all",
                       **kw) -> str:
        r = rt()
        if len(r.counters["feedback_written"]) >= C.FEEDBACK_WRITE_MAX_PER_RUN:
            return err(f"feedback limit reached ({C.FEEDBACK_WRITE_MAX_PER_RUN} per run)")
        try:
            p = N.write_feedback(f"{r.role} agent ({r.exp['id']}, run {r.run_id}, {C.ROLE_CFG[r.role].model})",
                                 target, title, body, for_roles, r.paths.date)
        except ValueError as e:
            return err(str(e))
        rel = N.rel(p)
        r.counters["feedback_written"].append(rel)
        return f"saved {rel}"


# ------------------------------------------------------------------------------------------------ literature
class CountingWebSearchTool(WebSearchTool):
    """seimei's web_search (Google CSE), counted in the ledger; URLs it returns become citable."""

    async def __call__(self, shared_ctx, messages, query: str = "", **kw) -> str:
        r = rt()
        if not r.ledger.can_spend(C.WEB_SEARCH_USD):
            return err("daily budget exhausted")
        out = await super().__call__(shared_ctx, messages, query=query, **kw)
        r.counters["web_queries"] += 1
        r.ledger.add("web", C.WEB_SEARCH_USD, role=r.role, exp=r.exp["id"], run=r.run_id)
        r.seen_urls.update(u.rstrip(").,]") for u in re.findall(r"https?://\S+", str(out)))
        return out


class LiteratureSearchTool(BaseTool):
    name = "literature_search"
    description = ("Search the scientific literature (OpenAlex index of journals and arXiv; free). Returns year, title, "
                   "first authors, venue, URL (DOI) and the start of the abstract. Use plasma-physics terms, e.g. "
                   "'twist-and-shift boundary condition low magnetic shear gyrokinetic'.")
    parameters = {"type": "object", "properties": {
        "query": {"type": "string"}, "max_results": {"type": "integer", "description": "1-10, default 6"},
        "from_year": {"type": "integer", "description": "optional: only works published in or after this year"}},
        "required": ["query"]}

    async def __call__(self, shared_ctx, messages, query: str = "", max_results: int = 6, from_year: int = 0, **kw) -> str:
        r = rt()
        n = min(max(int(max_results or 6), 1), 10)
        params = {"search": query, "per-page": n,
                  "select": "id,title,publication_year,doi,primary_location,authorships,abstract_inverted_index"}
        if from_year:
            params["filter"] = f"from_publication_date:{int(from_year)}-01-01"
        url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)

        def fetch() -> Dict[str, Any]:
            req = urllib.request.Request(url, headers={"User-Agent": "gx-agentloop/0.1"})
            with urllib.request.urlopen(req, timeout=30) as f:
                return json.loads(f.read())
        try:
            data = await asyncio.to_thread(fetch)
        except Exception as e:
            return err(f"literature request failed: {e}")
        r.counters["lit_queries"] += 1
        out = []
        for w in data.get("results", []):
            inv = w.get("abstract_inverted_index") or {}
            pos = sorted((i, word) for word, idx in inv.items() for i in idx)
            abstract = " ".join(word for _, word in pos)[:450]
            loc = w.get("primary_location") or {}
            venue = ((loc.get("source") or {}).get("display_name") or "")[:60]
            link = w.get("doi") or loc.get("landing_page_url") or w.get("id")
            if loc.get("landing_page_url"):
                r.seen_urls.add(loc["landing_page_url"])
            r.seen_urls.add(str(link))
            names = [a.get("author", {}).get("display_name", "") for a in (w.get("authorships") or [])]
            out.append(f"- {w.get('publication_year')} | {w.get('title')} | {', '.join(names[:3])}"
                       f"{' et al.' if len(names) > 3 else ''} | {venue} | {link}\n  {abstract}")
        return "\n".join(out) or "(no results)"


class ReadGxTool(BaseTool):
    name = "read_gx"
    description = ("Read the GX source tree (read-only local copy of the code we run, same commit): docs/Inputs.rst "
                   "(every input key), docs/Geometry.rst, benchmarks/linear/... and benchmarks/nonlinear/... input files, "
                   "src/*.cu. A directory path lists it. Available before any GPU exists.")
    parameters = {"type": "object", "properties": {
        "path": {"type": "string", "description": "path inside the GX repo, e.g. docs/Inputs.rst or benchmarks/linear"},
        "offset": {"type": "integer"}}, "required": ["path"]}

    async def __call__(self, shared_ctx, messages, path: str = "", offset: int = 0, **kw) -> str:
        root = C.GX_SRC.resolve()
        p = (root / str(path).strip().lstrip("/").removeprefix("workspace/gx/")).resolve()
        if not str(p).startswith(str(root)) or "/.git" in str(p):
            return err("path outside the GX repo")
        if p.is_dir():
            return "\n".join(sorted(x.name + ("/" if x.is_dir() else "") for x in p.iterdir() if not x.name.startswith(".")))
        if not p.is_file():
            return err(f"no such file in GX: {path} (list the parent directory first)")
        text = p.read_text(encoding="utf-8", errors="replace")
        o = max(int(offset or 0), 0)
        more = f"\n[... {len(text) - o - 2600} more chars; offset={o + 2600}]" if len(text) > o + 2600 else ""
        return text[o:o + 2600] + more


class GrepGxTool(BaseTool):
    name = "grep_gx"
    description = "Search the GX source tree (docs, benchmarks, src) for a regex; returns file:line matches (max 40)."
    parameters = {"type": "object", "properties": {
        "pattern": {"type": "string"}, "subdir": {"type": "string", "description": "e.g. docs, benchmarks, src"}},
        "required": ["pattern"]}

    async def __call__(self, shared_ctx, messages, pattern: str = "", subdir: str = "", **kw) -> str:
        root = C.GX_SRC.resolve()
        base = (root / (subdir or "").strip().lstrip("/")).resolve()
        if not str(base).startswith(str(root)):
            return err("subdir outside the GX repo")
        try:
            rx = re.compile(pattern, re.I)
        except re.error as e:
            return err(f"bad regex: {e}")
        hits = []
        for f in sorted(base.rglob("*")):
            if len(hits) >= 40:
                break
            if not f.is_file() or ".git" in f.parts or f.suffix not in (".rst", ".in", ".cu", ".h", ".cpp", ".py", ".md", ".txt", ".toml"):
                continue
            try:
                for i, line in enumerate(f.read_text(errors="replace").splitlines(), 1):
                    if rx.search(line):
                        hits.append(f"{f.relative_to(root)}:{i}: {line.strip()[:160]}")
                        if len(hits) >= 40:
                            break
            except Exception:
                continue
        return "\n".join(hits) or "(no match)"


# ------------------------------------------------------------------------------------------------ GX
class GxExecTool(BaseTool):
    name = "gx_exec"
    description = ("Run a shell command on the rented GX GPU instance (cwd /workspace, 120 s limit, output clipped). "
                   "GX source and benchmark inputs: /workspace/gx (e.g. ls /workspace/gx/benchmarks/linear). Your "
                   "experiment's job folders: /workspace/agent_runs/<exp_id>/<job>/ (job.in, run.log, *.out.nc). "
                   "python3 with numpy/netCDF4 is available; helper scripts in /workspace/scripts. Do NOT start GX here "
                   "(use gx_submit): runs started here are killed after 120 s and bypass the GPU queue.")
    parameters = {"type": "object", "properties": {"cmd": {"type": "string"}}, "required": ["cmd"]}

    async def __call__(self, shared_ctx, messages, cmd: str = "", **kw) -> str:
        r = rt()
        if re.search(r"(^|[\s;&|/])gx\s+\S+\.in\b|/workspace/gx/gx\b(?!/)", cmd or ""):
            return err("start GX runs with gx_submit, not gx_exec")
        try:
            g = await r.gx()
        except Exception as e:
            return err(f"GPU instance not available: {e}")
        r.counters["gx_exec"] += 1
        rc, out = await asyncio.to_thread(g.exec, cmd, 120)
        if rc != 0:
            r.counters["tool_errors"] += 1
        return f"[exit {rc}]\n{out}"


async def submit_job(r: "Runtime", job: str, input_text: str, est_minutes: Any, build: str = "stock") -> str:
    """Budget checks + ledger reservation + queueing, shared by gx_submit and gx_build's check job."""
    e = r.exp
    if not valid_job_name(job):
        return err("bad job name (letters, digits, _ . - ; max 40)")
    try:
        est = float(est_minutes)
    except Exception:
        return err("est_minutes must be a number")
    if not (0 < est <= C.JOB_MAX_MIN):
        return err(f"est_minutes must be in (0, {C.JOB_MAX_MIN}]")
    if len(input_text or "") < 50 or "[" not in input_text:
        return err("input_text must be the complete GX input file")
    if build not in ("stock", "patched"):
        return err("build must be 'stock' or 'patched'")
    used = sum(j["est_min"] for j in e["jobs"])
    allowed = float((e.get("plan") or {}).get("est_gpu_min_total") or C.LOOP_GPU_MIN)
    allowed = min(allowed * 1.25, C.LOOP_GPU_MIN)        # 25 % slack over the approved plan for test runs
    if used + est > allowed:
        return err(f"GPU minutes exhausted for this experiment: used {used:.0f} + {est:.0f} > {allowed:.0f}")
    try:
        g = await r.gx()
    except Exception as ex:
        return err(f"GPU instance not available: {ex}")
    dph = float(getattr(getattr(g, "h", None), "dph", 0) or C.MAX_DPH)
    worst = est * C.JOB_KILL_FACTOR / 60 * dph
    rid = f"job:{e['id']}:{job}"
    try:
        r.ledger.reserve(rid, worst)
    except BudgetExceeded as ex:
        return err(str(ex))
    try:
        d = await asyncio.to_thread(g.submit, e["id"], job, input_text, est, build)
    except Exception as ex:
        r.ledger.release(rid)
        return err(str(ex))
    rec = {"job": job, "est_min": est, "dir": d, "submitted": C.utc_now(), "by_run": r.run_id, "reservation": rid,
           "reserved_usd": round(worst, 4), "build": build}
    e["jobs"].append(rec)
    R.save(e)
    r.counters["jobs_submitted"].append(job)
    return (f"queued {job} ({build} GX) in {d} (est {est:.0f} min, killed at {est * C.JOB_KILL_FACTOR:.0f} min; "
            f"GPU minutes used {used + est:.0f}/{allowed:.0f})")


class GxSubmitTool(BaseTool):
    name = "gx_submit"
    description = ("Queue one GX run on the GPU (jobs run one at a time). Give the COMPLETE GX input file text and an "
                   "honest runtime estimate in minutes (RTX 3090: linear Cyclone 16 ky t_max=150 took 5 min; nonlinear "
                   "Cyclone 192x64, ntheta=24, Nm=8 Nl=4, t_max=400 took 7 min = 0.027 s/step; nonlinear W7-X ~1 h; cost "
                   "scales ~linearly with ntheta*nx*ny*Nm*Nl and steps). The job is killed at 2x the estimate. The total of "
                   "all estimates may not exceed the approved plan's GPU minutes. build='patched' runs the experiment's "
                   "patched GX (gx_patch + gx_build first); default 'stock'. Returns the job folder. Then finish: the "
                   "system waits for the jobs and runs the verifier.")
    parameters = {"type": "object", "properties": {
        "job": {"type": "string", "description": "job name: letters, digits, _ . - (e.g. linked_npol1)"},
        "input_text": {"type": "string", "description": "the full GX .in file (TOML)"},
        "est_minutes": {"type": "number", "description": "expected GPU minutes"},
        "build": {"type": "string", "enum": ["stock", "patched"], "description": "which GX binary (default stock)"}},
        "required": ["job", "input_text", "est_minutes"]}

    async def __call__(self, shared_ctx, messages, job: str = "", input_text: str = "", est_minutes: float = 0,
                       build: str = "stock", **kw) -> str:
        return await submit_job(rt(), job, input_text, est_minutes, build or "stock")


class GxPatchTool(BaseTool):
    name = "gx_patch"
    description = ("Edit the GX source code for THIS experiment only: replaces old_text (copied verbatim from the file, "
                   "must occur exactly once) by new_text in a per-experiment copy of GX on the GPU instance "
                   "(/workspace/gx_var/<exp_id>/); the stock /workspace/gx is never changed. Only allowed when the "
                   "approved plan has a code_change. Read the file first (read_gx, or gx_exec cat of the copy after an "
                   "earlier edit). Call gx_build after the last edit, then submit jobs with build='patched'.")
    parameters = {"type": "object", "properties": {
        "path": {"type": "string", "description": "file inside the GX repo, e.g. src/geometry.cu or geometry_modules/miller/gx_geo.py"},
        "old_text": {"type": "string"}, "new_text": {"type": "string"},
        "reason": {"type": "string", "description": "one line: what this edit does and why (goes into the record)"}},
        "required": ["path", "old_text", "new_text", "reason"]}

    async def __call__(self, shared_ctx, messages, path: str = "", old_text: str = "", new_text: str = "", reason: str = "",
                       **kw) -> str:
        r = rt()
        if not str((r.exp.get("plan") or {}).get("code_change") or "").strip():
            return err("the approved plan has no code_change: GX source edits are not allowed in this experiment")
        if not old_text or old_text == new_text:
            return err("old_text must be non-empty and differ from new_text")
        try:
            g = await r.gx()
        except Exception as e:
            return err(f"GPU instance not available: {e}")
        res = await asyncio.to_thread(g.patch, r.exp["id"], path, old_text, new_text)
        if not res.get("ok"):
            return err(str(res.get("error")))
        r.counters["gx_patches"] += 1
        r.exp.setdefault("gx_patch", {"edits": [], "build": None})
        r.exp["gx_patch"]["edits"].append({"file": res.get("file"), "reason": reason[:300], "by_run": r.run_id,
                                           "t": C.utc_now()})
        r.exp["gx_patch"]["build"] = "needs_build"
        R.save(r.exp)
        return f"edited {res.get('file')} in the experiment's GX copy; diff vs stock (tail):\n{res.get('diff_vs_stock', '')}"


class GxBuildTool(BaseTool):
    name = "gx_build"
    description = ("Compile the experiment's patched GX copy (after gx_patch; incremental, a few minutes, more if a header "
                   "changed) and, if it compiles, queue the Cyclone linear benchmark on it as job 'patched_cbc_check' "
                   f"(~8 GPU-min, counted in the plan's GPU minutes; stock GX gives gamma_max 0.143 at ky 0.40). Returns "
                   "the build log tail. On failure fix with gx_patch and call gx_build again.")
    parameters = {"type": "object", "properties": {}, "required": []}

    async def __call__(self, shared_ctx, messages, **kw) -> str:
        r = rt()
        e = r.exp
        if not (e.get("gx_patch") or {}).get("edits"):
            return err("nothing to build: no gx_patch edit in this experiment")
        try:
            g = await r.gx()
        except Exception as ex:
            return err(f"GPU instance not available: {ex}")
        ok, log_tail = await asyncio.to_thread(g.build_variant, e["id"])
        e["gx_patch"]["build"] = "ok" if ok else "failed"
        e["gx_patch"]["diff"] = clip(await asyncio.to_thread(g.patch_diff, e["id"]), 6000)
        R.save(e)
        if not ok:
            r.counters["tool_errors"] += 1
            return f"[build failed]\n{log_tail}"
        try:
            base = (C.GX_SRC / "benchmarks/linear/ITG_cyclone/itg_miller_adiabatic_electrons.in").read_text()
            base = base.replace("fields = true", "fields = false").replace("moments = true", "moments = false")
        except Exception as ex:
            return f"build ok, but the check input could not be read ({ex}); submit your own Cyclone check with build='patched'"
        n = sum(1 for j in e["jobs"] if str(j["job"]).startswith("patched_cbc_check"))
        q = await submit_job(r, "patched_cbc_check" + (f"_{n + 1}" if n else ""), base, 8, "patched")
        e["gx_patch"]["check_job"] = q
        R.save(e)
        return f"build ok.\n{log_tail[-800:]}\nCheck job: {q}"


class GxJobsTool(BaseTool):
    name = "gx_jobs"
    description = "Status of this experiment's GX jobs (queued/running/ok/failed) with the verifier's checks."
    parameters = {"type": "object", "properties": {}, "required": []}

    async def __call__(self, shared_ctx, messages, **kw) -> str:
        r = rt()
        try:
            g = await r.gx()
        except Exception as e:
            return err(f"GPU instance not available: {e}")
        v = await asyncio.to_thread(g.verify, r.exp["id"])
        return clip(json.dumps(v, default=float), 5000)


_EXP_RE = re.compile(r"^E\d{8}-\d{2}$")


def harvested_jobs(exp_id: str) -> List[str]:
    d = C.OUTPUTS / exp_id
    return sorted(p.name for p in d.iterdir() if p.is_dir()) if d.is_dir() else []


class GxRestoreTool(BaseTool):
    name = "gx_restore"
    description = ("Copy an EARLIER experiment's job folders back onto today's GPU instance, at "
                   "/workspace/agent_runs/<exp_id>/<job>/, so you can grade them with gx_exec (no GPU time). Job folders "
                   "are copied to the EC2 whenever jobs finish and at every day's teardown (job.in, run.log, exit_code, "
                   "*.out.nc; no restart files). Jobs that were still running at teardown have PARTIAL output: check "
                   "t_end and the done/exit_code files before using them. With exp_id empty: list what is available.")
    parameters = {"type": "object", "properties": {
        "exp_id": {"type": "string", "description": "e.g. E20261210-08; empty = list the harvested experiments"}},
        "required": []}

    async def __call__(self, shared_ctx, messages, exp_id: str = "", **kw) -> str:
        r = rt()
        exp_id = (exp_id or "").strip()
        if not exp_id:
            ids = sorted(p.name for p in C.OUTPUTS.glob("E*") if p.is_dir()) if C.OUTPUTS.is_dir() else []
            return "\n".join(f"{i}: {', '.join(harvested_jobs(i))}" for i in ids[-30:]) or "(nothing harvested yet)"
        if not _EXP_RE.match(exp_id):
            return err("exp_id must look like E20261210-08")
        if not harvested_jobs(exp_id):
            return err(f"nothing harvested for {exp_id} (gx_restore with empty exp_id lists what exists)")
        try:
            g = await r.gx()
        except Exception as e:
            return err(f"GPU instance not available: {e}")
        ok, msg = await asyncio.to_thread(g.restore, exp_id)
        if not ok:
            return err(f"restore failed: {msg}")
        return (f"restored {exp_id} to /workspace/agent_runs/{exp_id}/ (jobs: {', '.join(harvested_jobs(exp_id))}); "
                "existing files on the instance were kept")


# ------------------------------------------------------------------------------------------------ role outputs
PLAN_SPEC = (
    '{"title": str, "hypothesis": str, "motivation": str (why this is the next step given past experiments), '
    '"preregistered": {"metric": str (exact number(s) computed from .out.nc), "success_rule": str (threshold, decided '
    'now), "fail_rule": str, "cases": str, "error_bar": str (how uncertainty is estimated)}, '
    '"runs": [{"name": str, "base_input": str (path under /workspace/gx/benchmarks or "new"), "changes": str, '
    '"est_gpu_min": number}] (ONE entry per GX job = one input file; a 15-point scan is 15 entries), '
    '"est_gpu_min_total": number, '
    '"code_change": str (OPTIONAL: only if GX source must be edited; which file, what change, why no input option does it; '
    'the simulator then patches a per-experiment GX copy and adds ~8 GPU-min for a Cyclone check of the patched build), '
    '"addresses_feedback": [str] (OPTIONAL: ids of the feedback items this plan responds to, e.g. ["F001"])}')


def validate_plan(p: Dict[str, Any]) -> List[str]:
    probs = []
    for k in ("title", "hypothesis", "preregistered", "runs", "est_gpu_min_total"):
        if not p.get(k):
            probs.append(f"missing {k}")
    pr = p.get("preregistered") or {}
    for k in ("metric", "success_rule", "fail_rule", "error_bar"):
        if not str(pr.get(k, "")).strip():
            probs.append(f"preregistered.{k} missing")
    runs = p.get("runs") or []
    if not isinstance(runs, list) or not runs:
        probs.append("runs must be a non-empty list")
        return probs
    tot = 0.0
    for x in runs:
        try:
            m = float(x.get("est_gpu_min"))
        except Exception:
            probs.append(f"run {x.get('name')}: est_gpu_min not a number")
            continue
        tot += m
        if m > C.JOB_MAX_MIN:
            probs.append(f"run {x.get('name')}: {m} min > per-job limit {C.JOB_MAX_MIN}")
        if not valid_job_name(str(x.get("name", ""))):
            probs.append(f"run name {x.get('name')!r} invalid (letters, digits, _ . -)")
    if tot > C.LOOP_GPU_MIN:
        probs.append(f"total {tot:.0f} GPU min > loop limit {C.LOOP_GPU_MIN}")
    try:
        if abs(float(p.get("est_gpu_min_total")) - tot) > 1:
            probs.append(f"est_gpu_min_total {p.get('est_gpu_min_total')} != sum of runs {tot:.0f}")
    except Exception:
        probs.append("est_gpu_min_total not a number")
    return probs


class SubmitPlanTool(BaseTool):
    name = "submit_plan"
    description = ("Submit one experiment plan as JSON: " + PLAN_SPEC + f". Limits: each run <= {C.JOB_MAX_MIN} GPU min, "
                   f"total <= {C.LOOP_GPU_MIN} GPU min on one RTX 3090-class GPU. Submit 2 alternative plans (call twice); "
                   "a reviewer picks one or rejects both.")
    parameters = {"type": "object", "properties": {"plan_json": {"type": "string"}}, "required": ["plan_json"]}

    async def __call__(self, shared_ctx, messages, plan_json: str = "", **kw) -> str:
        r = rt()
        try:
            p = _json_arg(plan_json, "plan_json")
        except ValueError as e:
            return err(str(e))
        probs = validate_plan(p) if isinstance(p, dict) else ["plan must be a JSON object"]
        if probs:
            return err("plan rejected by the validator: " + "; ".join(probs))
        r.submitted.setdefault("plans", []).append(p)
        r.exp["plans"].append(p)
        R.save(r.exp)
        k = len(r.submitted["plans"])
        return f"plan {k} accepted for review" + (" (submit one more alternative, then finish)" if k < 2 else " (now finish)")


class SubmitReviewTool(BaseTool):
    name = "submit_review"
    description = ("Submit the review of the proposed plans. choice = the plan number to run (1-based) or 0 for none. "
                   "decision = approve | reject. closest_prior_work_json = JSON list of {title, url, relation} for the "
                   "closest published work; every url must come from your literature_search / web_search results in this run. "
                   "Approve only a plan that is (a) not already answered in the literature you found, (b) feasible in GX "
                   "with the listed inputs, (c) graded by its pre-registered rule without judgment calls.")
    parameters = {"type": "object", "properties": {
        "choice": {"type": "integer"}, "decision": {"type": "string", "enum": ["approve", "reject"]},
        "novelty": {"type": "string"}, "feasibility": {"type": "string"},
        "closest_prior_work_json": {"type": "string"},
        "requested_changes": {"type": "string", "description": "for reject: what the planner must change"},
        "pairwise_reason": {"type": "string", "description": "why the chosen plan beats the other one"}},
        "required": ["choice", "decision", "novelty", "feasibility", "closest_prior_work_json"]}

    async def __call__(self, shared_ctx, messages, choice: int = 0, decision: str = "", novelty: str = "",
                       feasibility: str = "", closest_prior_work_json: str = "[]", requested_changes: str = "",
                       pairwise_reason: str = "", **kw) -> str:
        r = rt()
        try:
            cpw = _json_arg(closest_prior_work_json or "[]", "closest_prior_work_json")
        except ValueError as e:
            return err(str(e))
        if r.counters["web_queries"] + r.counters["lit_queries"] == 0:
            return err("search the literature (literature_search / web_search) before reviewing")
        bad = [c.get("url") for c in cpw if isinstance(c, dict) and c.get("url")
               and c.get("url").rstrip("/") not in {u.rstrip("/") for u in r.seen_urls}
               and re.sub(r"v\d+$", "", str(c.get("url"))) not in r.seen_urls]
        if bad:
            return err(f"these urls were not in your search results (cite only what you found): {bad[:3]}")
        plans = r.exp.get("plans") or []
        if decision == "approve" and not (1 <= int(choice) <= len(plans)):
            return err(f"choice must be 1..{len(plans)} when approving")
        if decision == "approve" and validate_plan(plans[int(choice) - 1]):
            return err("that plan fails validation: " + "; ".join(validate_plan(plans[int(choice) - 1])))
        rev = {"choice": int(choice), "decision": decision, "novelty": novelty, "feasibility": feasibility,
               "closest_prior_work": cpw, "requested_changes": requested_changes, "pairwise_reason": pairwise_reason,
               "n_searches": r.counters["web_queries"] + r.counters["lit_queries"]}
        r.submitted["review"] = rev
        return f"review recorded ({decision}{' plan ' + str(choice) if decision == 'approve' else ''}); now finish"


class SaveResultTool(BaseTool):
    name = "save_result"
    description = ("Save the analysis: summary (text) and numbers_json = JSON object with the pre-registered metric "
                   "values per case, their error bars, and how each was computed (script / formula). Report numbers "
                   "only; the auditor decides the verdict.")
    parameters = {"type": "object", "properties": {"summary": {"type": "string"}, "numbers_json": {"type": "string"}},
                  "required": ["summary", "numbers_json"]}

    async def __call__(self, shared_ctx, messages, summary: str = "", numbers_json: str = "{}", **kw) -> str:
        r = rt()
        try:
            nums = _json_arg(numbers_json, "numbers_json")
        except ValueError as e:
            return err(str(e))
        r.submitted["result"] = {"summary": summary, "numbers": nums}
        return "result saved; now finish"


class SubmitVerdictTool(BaseTool):
    name = "submit_verdict"
    description = ("Record the verdict against the PRE-REGISTERED rule only: status = supported | refuted | "
                   "inconclusive | failed. checks_json = JSON list of {check, passed (bool), evidence}. lessons_json = "
                   "JSON list of short lessons for the next planner. A result without verifier-passed jobs cannot be "
                   "supported or refuted.")
    parameters = {"type": "object", "properties": {
        "status": {"type": "string", "enum": ["supported", "refuted", "inconclusive", "failed"]},
        "summary": {"type": "string"}, "checks_json": {"type": "string"}, "lessons_json": {"type": "string"}},
        "required": ["status", "summary", "checks_json", "lessons_json"]}

    async def __call__(self, shared_ctx, messages, status: str = "", summary: str = "", checks_json: str = "[]",
                       lessons_json: str = "[]", **kw) -> str:
        r = rt()
        try:
            checks = _json_arg(checks_json, "checks_json")
            lessons = _json_arg(lessons_json, "lessons_json")
        except ValueError as e:
            return err(str(e))
        v = r.exp.get("verifier") or {}
        if status in ("supported", "refuted") and not v.get("n_ok"):
            return err("no job passed the verifier: status must be inconclusive or failed")
        r.submitted["verdict"] = {"status": status, "summary": summary, "checks": checks, "lessons": lessons}
        return "verdict recorded; now finish"


CUSTOM_TOOLS = [ListNotesTool, ReadRepoTool, WriteNoteTool, ReadRegistryTool, ReadFeedbackTool, WriteFeedbackTool,
                CountingWebSearchTool, LiteratureSearchTool, ReadGxTool, GrepGxTool, GxExecTool, GxSubmitTool, GxPatchTool,
                GxBuildTool, GxJobsTool, GxRestoreTool, SubmitPlanTool, SubmitReviewTool, SaveResultTool, SubmitVerdictTool]

_FB = ["read_feedback", "write_feedback"]        # every role (user 2026-12-05)

ROLE_TOOLS = {
    # planner got literature_search / web_search on 2026-12-05 (user); simulator got gx_patch / gx_build the same day
    "planner": ["think", "list_notes", "read_repo", "read_registry", "read_gx", "grep_gx", "literature_search", "web_search",
                "write_note", *_FB, "submit_plan"],
    "reviewer": ["think", "list_notes", "read_repo", "read_registry", "read_gx", "grep_gx", "literature_search", "web_search", "write_note",
                 *_FB, "submit_review"],
    "simulator": ["think", "list_notes", "read_repo", "read_registry", "read_gx", "grep_gx", "gx_exec", "gx_submit", "gx_patch",
                  "gx_build", "gx_jobs", "gx_restore", "write_note", *_FB],
    "analyst": ["think", "list_notes", "read_repo", "read_registry", "read_gx", "grep_gx", "gx_exec", "gx_jobs", "gx_restore", "write_note", *_FB,
                "save_result"],
    "auditor": ["think", "list_notes", "read_repo", "read_registry", "read_gx", "grep_gx", "gx_exec", "gx_restore", "write_note", *_FB, "submit_verdict"],
}
