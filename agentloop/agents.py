"""Role prompts and the tracked agent runner (one seimei run per agent call).

Each run appends one record to results/agent_loop/<date>/agent_runs.jsonl: role, model, start/end (UTC), duration,
steps, tokens in/out, USD (LLM, reranker, web), tool calls and errors, notes inserted (id, score, step), notes written,
stop reason, output summary. Raw seimei logs stay in the untracked state dir.
"""
from __future__ import annotations

import json
import logging
import os
import time
import uuid
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional

from dotenv import dotenv_values
from seimei import seimei as Seimei
from seimei.knowledge_notes import NoteSession, load_bundle, note_key

from . import config as C
from . import notes as N
from . import registry as R
from .ledger import Ledger
from .tools import CUSTOM_TOOLS, ROLE_TOOLS, RT, Runtime

log = logging.getLogger("agentloop.agents")

_env = dotenv_values(C.ENV_FILE) if C.ENV_FILE.exists() else {}
for _k in ("AIAND_API_KEY", "GOOGLE_CSE_API_KEY", "GOOGLE_CSE_CX"):
    if _env.get(_k) and not os.environ.get(_k):
        os.environ[_k] = _env[_k]


class GXSeimei(Seimei):
    """seimei with the agent-loop tools; seimei's own python/edit/web_search are not offered."""

    def _tool_catalogue(self, run_shared_ctx=None):
        from seimei.tools import EditTool, PythonTool, WebSearchTool
        base = [c for c in super()._tool_catalogue(run_shared_ctx) if c not in (PythonTool, EditTool, WebSearchTool)]
        return base[:-1] + CUSTOM_TOOLS + base[-1:]          # keep finish last


class CountingNoteSession(NoteSession):
    """NoteSession that books reranker tokens (0.1 USD / 1M, user rule) in the ledger."""

    def __init__(self, *a, ledger: Ledger, meta: Dict[str, Any], **kw) -> None:
        super().__init__(*a, **kw)
        self._ledger, self._meta, self.reranker_tokens = ledger, meta, 0

    async def _pick(self, query, step, stage):
        cands = [e for e in self.bundle.entries if e["id"] not in self.shown]
        chars = sum(len(query) + len(note_key(e)) for e in cands)
        tok = int(chars / C.RERANKER_CHARS_PER_TOKEN)
        self.reranker_tokens += tok
        self._ledger.add("reranker", tok * C.RERANKER_USD_PER_MTOK / 1e6, tokens=tok, **self._meta)
        return await super()._pick(query, step, stage)


COMMON = """You are the {role} agent of an automated research loop that studies plasma turbulence with GX, a GPU
gyrokinetic code (https://gx.readthedocs.io). The loop: planner -> reviewer -> simulator -> (verifier script) -> analyst
-> auditor. Every experiment is recorded in a registry (read_registry). Shared memory lives in notes/agents/
(list_notes, read_repo); you may add at most {max_notes} short notes with write_note when you learned something a later
agent should know (a working recipe, an error and its fix, a dead end). FEEDBACK on earlier runs from the user, Claude
or other agents lives in notes/agents/feedback/: the items that apply to you are listed in your context under
"FEEDBACK" (read_feedback shows all); take them into account. You may leave one piece of feedback on a specific earlier
run, experiment, verdict or plan with write_feedback (a concrete problem and what should change). Be concrete and
honest; never invent numbers, papers or file contents. Money is tight (5 USD per day for everything, split between
research problems), so do not waste steps.

Research goal for today:
{goal}
"""

ROLE_TASK = {
    "planner": """Your task: propose the NEXT small experiment toward the goal, as 2 alternative plans (submit_plan twice).
1. read_registry (this problem's past experiments, verdicts, lessons; the digest below is already filtered to it), the
   FEEDBACK in your context, and the relevant notes (list_notes; the idea file named in the goal and
   notes/agents/03_gx_gotchas.md). Check input keys and base inputs in the GX source with read_gx / grep_gx
   (docs/Inputs.rst, benchmarks/linear/..., benchmarks/nonlinear/...).
2. Search briefly (1-3 queries; literature_search first, web_search if needed) for published values and methods your
   plan depends on (reference fluxes or growth rates, resolutions others used, known results to compare with), so the
   plan builds on what is known instead of rediscovering it.
3. Each plan: one clear hypothesis; a PRE-REGISTERED success rule (metric computed from GX output, threshold, fail rule,
   error bar) fixed now and graded later without judgment calls; a threshold larger than the error bar; runs with GX base
   inputs and the exact changes; honest GPU-minute estimates (from measured s/step where possible). Follow the goal's
   scope and fidelity ladder; do not repeat a finished experiment unless the plan fixes its stated flaw. Set
   code_change only when no GX input option can do what the plan needs (GX source edits are possible but slower and
   riskier); list feedback ids you respond to in addresses_feedback.
4. If a reviewer rejected an earlier plan in this loop, address its requested changes (shown below).
Then finish with one line naming the two plan titles.""",
    "reviewer": """Your task: review the proposed plans BEFORE any GPU time is spent.
1. Read the plans below. Search the literature (literature_search first, web_search if needed; 2-5 queries) for the closest
   prior work on each plan's question. Cite only URLs that appeared in your search results.
2. Check feasibility in GX (inputs exist? options valid? read_gx docs/Inputs.rst and the benchmark inputs,
   notes/agents/03_gx_gotchas.md) and
   whether the pre-registered rule can be graded from the output without judgment.
3. Look for confounders: when a plan varies one parameter (e.g. tube length npol), ask what else changes with it (e.g. grid
   points per unit length if ntheta is held fixed) and whether the pre-registered metric can separate the effects.
4. If a plan has a code_change (GX source edit), check that no input option already does it and that the change is
   minimal and testable; reject vague code changes.
5. Check the plans against the FEEDBACK in your context (an open item that a plan ignores is a reason to ask for changes).
6. Compare the plans pairwise and approve the better one, or reject both with concrete requested changes. Approve
   only if it is not already answered in the literature you found, feasible, gradable and within budget.
Then submit_review and finish.""",
    "simulator": """Your task: run the APPROVED plan's GX jobs.
1. Read the base inputs and the input-key docs with read_gx (benchmarks/..., docs/Inputs.rst) - same GX commit as the
   GPU instance (/workspace/gx). Read
   notes/agents/03_gx_gotchas.md first (fields/moments off for scans; GX exits 0 without output when geometry fails).
2. For each run in the plan, write the complete input file with the plan's changes and gx_submit it with an honest
   estimate. Use the plan's run names as job names. Keep the total within the approved GPU minutes.
3. If the approved plan has a code_change: implement exactly that with gx_patch (read the file first; old_text verbatim),
   then gx_build (compiles a per-experiment copy and queues a Cyclone check job on it), then submit the plan's runs with
   build='patched' (and any stock reference runs with the default build). Never edit GX without a code_change.
4. If you are fixing failed jobs (verifier output below), read their run.log (gx_exec: tail), fix the input and submit
   under a NEW job name (e.g. <name>_fix1). Do not resubmit unchanged inputs.
Do not wait for the jobs: finish once they are queued, with one line per job (name, what changed, estimate).""",
    "analyst": """Your task: compute the PRE-REGISTERED metric(s) from the finished jobs. Do not change the rule.
1. Use the verifier output below (it already fitted gamma(ky) from Phi2_kyt for linear runs; do not use omega_kxkyt
   for gamma). Open the .out.nc files with python3 on the instance (gx_exec: python3 -c ... or write a small script with
   a heredoc into /workspace/agent_runs/<exp>/analysis.py) when you need more than the verifier gives.
2. save_result with the metric per case, error bars, and how each number was computed. Report failed or suspicious jobs.
Then finish.""",
    "auditor": """Your task: grade the experiment against its PRE-REGISTERED rule only (shown below), like a strict
reviewer who reads logs, not just the summary.
1. Check: did the jobs that the rule needs pass the verifier? Are the analyst's numbers consistent with the verifier
   output (spot-check one with gx_exec)? Was the metric computed as pre-registered (no changed threshold, no dropped
   cases, no post-hoc metric)? Is the error bar adequate for the threshold? If GX was patched (gx_patch in the
   record): is the diff what the plan's code_change asked for, and did the patched_cbc_check job pass (gamma_max 0.143 at
   ky 0.40 unless the change is meant to alter it)?
2. submit_verdict: supported / refuted / inconclusive / failed, with checks and 1-3 lessons for the next planner.
3. If the experiment taught something reusable, write_note. If a specific earlier run or decision needs fixing by a
   later agent, write_feedback. Then finish.""",
}


def _llm_config(role: str) -> Dict[str, Any]:
    rc = C.ROLE_CFG[role]
    return {"model": rc.model, "base_url": "https://api.aiand.com/v1", "api_key_env": "AIAND_API_KEY",
            "api_style": "responses", "reasoning": {"effort": rc.effort}}


async def run_agent(role: str, exp: Dict[str, Any], ledger: Ledger, paths: C.Paths, goal: str, context: str,
                    loop: int, gx_future=None, reranker_url: Optional[str] = None, attempt: str = "") -> Dict[str, Any]:
    rc = C.ROLE_CFG[role]
    run_id = f"{exp['id']}-{role}{attempt}-{uuid.uuid4().hex[:6]}"
    rt = Runtime(role=role, exp=exp, ledger=ledger, paths=paths, gx_future=gx_future, run_id=run_id,
                 problem=exp.get("problem", ""))
    token = RT.set(rt)
    usd_budget = max(0.0, min(rc.max_usd, ledger.remaining()))
    pin, pout = C.LLM_PRICES.get(rc.model, (1.0, 4.0))
    token_limit = int(usd_budget / (pin / 1e6 * 0.85 + pout / 1e6 * 0.15))   # ~85 % of tokens are input in tool loops
    rec: Dict[str, Any] = {
        "run_id": run_id, "date_jst": paths.date, "loop": loop, "exp_id": exp["id"], "problem": exp.get("problem"),
        "role": role, "attempt": attempt,
        "model": rc.model, "effort": rc.effort, "max_steps": rc.max_steps, "token_limit": token_limit,
        "started_at": C.utc_now(), "notes_enabled": bool(reranker_url)}
    work = paths.work(exp["id"])
    (work / "CONTEXT.md").write_text(context, encoding="utf-8")
    session = None
    if reranker_url:
        bdir = N.write_bundle(role, paths.day / "bundles" / run_id)
        if bdir:
            bundle = load_bundle(str(bdir))
            session = CountingNoteSession(bundle, reranker_url, model=rc.model, active=True, tau=C.NOTE_TAU,
                                          ledger=ledger, meta={"role": role, "exp": exp["id"], "run": run_id})
            rec["note_pool_size"] = len(bundle.entries)
    t0 = time.time()
    out: Dict[str, Any] = {}
    error = None
    if usd_budget < 0.01:
        error = "budget exhausted before start"
    else:
        try:
            agent = GXSeimei(llm_config=_llm_config(role), log_dir=str(paths.runs), max_steps=rc.max_steps,
                             allow_code_exec=False, max_tokens_per_question=token_limit, tool_mode=True,
                             tool_mode_context=False, log_level=logging.WARNING)
            system = COMMON.format(role=role, goal=goal, max_notes=C.NOTE_WRITE_MAX_PER_RUN) + "\n" + ROLE_TASK[role]
            out = await agent(messages=[{"role": "user", "content": context}], system=system, run_name=run_id,
                              workspace=str(work), tools=ROLE_TOOLS[role], knowledge_notes=session,
                              knowledge_load_config=None, max_steps=rc.max_steps)
        except Exception as e:  # an agent failure never kills the loop
            error = f"{type(e).__name__}: {e}"
            log.exception("agent %s failed", run_id)
    t1 = time.time()
    RT.reset(token)
    usage = out.get("usage") or {}
    in_tok = int(usage.get("input_tokens", usage.get("prompt_tokens", 0)) or 0)
    out_tok = int(usage.get("output_tokens", usage.get("completion_tokens", 0)) or 0)
    llm_cost = C.llm_usd(rc.model, in_tok, out_tok)
    if in_tok or out_tok:
        ledger.add("llm", llm_cost, role=role, exp=exp["id"], run=run_id, in_tok=in_tok, out_tok=out_tok)
    steps, tool_calls = _steps(out.get("run_dir"))
    kn = out.get("knowledge_notes") or {}
    rec.update({
        "ended_at": C.utc_now(), "duration_s": round(t1 - t0, 1), "n_steps": len(steps),
        "tool_calls": dict(tool_calls), "tool_errors": rt.counters["tool_errors"],
        "input_tokens": in_tok, "output_tokens": out_tok, "total_tokens": in_tok + out_tok,
        "llm_usd": round(llm_cost, 5),
        "reranker_tokens": getattr(session, "reranker_tokens", 0),
        "reranker_usd": round(getattr(session, "reranker_tokens", 0) * C.RERANKER_USD_PER_MTOK / 1e6, 5),
        "web_queries": rt.counters["web_queries"], "lit_queries": rt.counters["lit_queries"],
        "web_usd": round(rt.counters["web_queries"] * C.WEB_SEARCH_USD, 4),
        "notes_inserted": kn.get("inserted", []), "note_points": kn.get("points", 0), "note_failures": kn.get("failures", 0),
        "notes_written": rt.counters["notes_written"], "jobs_submitted": rt.counters["jobs_submitted"],
        "feedback_written": rt.counters["feedback_written"], "gx_patches": rt.counters["gx_patches"],
        "gx_exec_calls": rt.counters["gx_exec"],
        "stop_reason": _stop_reason(out.get("run_dir")) or ("error" if error else None),
        "token_limit_hit": bool(_meta(out.get("run_dir")).get("token_limit_hit")),
        "output_kinds": sorted(rt.submitted.keys()), "final_text": str(out.get("output") or "")[:500], "error": error,
        "seimei_run_dir": str(out.get("run_dir") or ""),
    })
    rec["usd_total"] = round(rec["llm_usd"] + rec["reranker_usd"] + rec["web_usd"], 5)
    with open(paths.results / "agent_runs.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps({k: v for k, v in rec.items() if k != "seimei_run_dir"}, ensure_ascii=False, default=str) + "\n")
    exp.setdefault("agent_runs", []).append({k: rec[k] for k in ("run_id", "role", "duration_s", "usd_total", "stop_reason")})
    R.save(exp)
    return {"record": rec, "submitted": rt.submitted, "output": out.get("output")}


def _meta(run_dir) -> Dict[str, Any]:
    try:
        return json.loads((Path(run_dir) / "meta.json").read_text())
    except Exception:
        return {}


def _stop_reason(run_dir) -> Optional[str]:
    return _meta(run_dir).get("stop_reason")


def _steps(run_dir):
    steps: List[Dict[str, Any]] = []
    try:
        for l in (Path(run_dir) / "steps.jsonl").read_text().splitlines():
            steps.append(json.loads(l))
    except Exception:
        pass
    return steps, Counter(s.get("agent") for s in steps)
