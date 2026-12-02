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
    counters: Dict[str, Any] = field(default_factory=lambda: {"web_queries": 0, "lit_queries": 0, "tool_errors": 0,
                                                              "notes_written": [], "jobs_submitted": [], "gx_exec": 0})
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


class GxSubmitTool(BaseTool):
    name = "gx_submit"
    description = ("Queue one GX run on the GPU (jobs run one at a time). Give the COMPLETE GX input file text and an "
                   "honest runtime estimate in minutes (RTX 3090: linear Cyclone 16 ky t_max=150 took 5 min; nonlinear "
                   "Cyclone 192x64, Nm=8 Nl=4, t_max=400 took 7 min). The job is killed at 2x the estimate. The total of "
                   "all estimates may not exceed the approved plan's GPU minutes. Returns the job folder. Then finish: "
                   "the system waits for the jobs and runs the verifier.")
    parameters = {"type": "object", "properties": {
        "job": {"type": "string", "description": "job name: letters, digits, _ . - (e.g. linked_npol1)"},
        "input_text": {"type": "string", "description": "the full GX .in file (TOML)"},
        "est_minutes": {"type": "number", "description": "expected GPU minutes"}},
        "required": ["job", "input_text", "est_minutes"]}

    async def __call__(self, shared_ctx, messages, job: str = "", input_text: str = "", est_minutes: float = 0, **kw) -> str:
        r = rt()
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
            d = await asyncio.to_thread(g.submit, e["id"], job, input_text, est)
        except Exception as ex:
            r.ledger.release(rid)
            return err(str(ex))
        rec = {"job": job, "est_min": est, "dir": d, "submitted": C.utc_now(), "by_run": r.run_id, "reservation": rid,
               "reserved_usd": round(worst, 4)}
        e["jobs"].append(rec)
        R.save(e)
        r.counters["jobs_submitted"].append(job)
        return f"queued {job} in {d} (est {est:.0f} min, killed at {est * C.JOB_KILL_FACTOR:.0f} min; GPU minutes used {used + est:.0f}/{allowed:.0f})"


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


# ------------------------------------------------------------------------------------------------ role outputs
PLAN_SPEC = (
    '{"title": str, "hypothesis": str, "motivation": str (why this is the next step given past experiments), '
    '"preregistered": {"metric": str (exact number(s) computed from .out.nc), "success_rule": str (threshold, decided '
    'now), "fail_rule": str, "cases": str, "error_bar": str (how uncertainty is estimated)}, '
    '"runs": [{"name": str, "base_input": str (path under /workspace/gx/benchmarks or "new"), "changes": str, '
    '"est_gpu_min": number}], "est_gpu_min_total": number}')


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


CUSTOM_TOOLS = [ListNotesTool, ReadRepoTool, WriteNoteTool, ReadRegistryTool, CountingWebSearchTool, LiteratureSearchTool, ReadGxTool, GrepGxTool,
                GxExecTool, GxSubmitTool, GxJobsTool, SubmitPlanTool, SubmitReviewTool, SaveResultTool, SubmitVerdictTool]

ROLE_TOOLS = {
    "planner": ["think", "list_notes", "read_repo", "read_registry", "read_gx", "grep_gx", "write_note", "submit_plan"],
    "reviewer": ["think", "list_notes", "read_repo", "read_registry", "read_gx", "grep_gx", "literature_search", "web_search", "write_note",
                 "submit_review"],
    "simulator": ["think", "list_notes", "read_repo", "read_registry", "read_gx", "grep_gx", "gx_exec", "gx_submit", "gx_jobs", "write_note"],
    "analyst": ["think", "list_notes", "read_repo", "read_registry", "read_gx", "grep_gx", "gx_exec", "gx_jobs", "write_note", "save_result"],
    "auditor": ["think", "list_notes", "read_repo", "read_registry", "read_gx", "grep_gx", "gx_exec", "write_note", "submit_verdict"],
}
