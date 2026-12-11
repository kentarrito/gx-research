"""Orchestrator: plain code (no LLM) that runs a research day.

  python -m agentloop.orchestrator --loops 2            # real run (Vast + GLM); launch detached: scripts/run_agent_day.sh
  AGENTLOOP_FAKE=1 python -m agentloop.orchestrator --loops 1 --no-reranker --no-git    # offline: fake GPU, real LLM

Per loop: planner (2 plans) -> reviewer (gate: literature, feasibility, cost; one re-plan on reject) -> plan frozen
(pre-registered rule) -> GX instance provisioned (budget reserved first) -> simulator queues jobs -> code waits for the
queue (budget watch) -> verifier -> one fix round if jobs failed -> analyst -> auditor -> registry + notes pushed.
The day ends (instances destroyed in `finally`) after the loops, on budget exhaustion, or on an error.

Problems (agentloop/problems.py, user 2026-12-05): the day works through SCHEDULE in order (BC, then NT), each with at
most `loops` loops and `usd` dollars (a ledger scope), so the first problem cannot eat the second's share. Every agent's
context carries the open feedback (notes/agents/feedback/) that applies to its role and problem.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import logging
import subprocess
import threading
import time
from typing import Any, Dict, List, Optional, Tuple

from . import config as C
from . import notes as N
from . import registry as R
from . import vast as V
from .agents import run_agent
from .gx import FakeGX, GXBackend
from .ledger import BudgetExceeded, Ledger
from .problems import PROBLEMS, SCHEDULE, Problem

log = logging.getLogger("agentloop")

GOAL = PROBLEMS["bc"].goal     # kept for imports; the day uses the per-problem goals in agentloop/problems.py

MIN_LOOP_USD = 0.6            # do not start a loop with less than this left
GX_SETUP_MIN = 25             # minutes of GPU billed for boot + build, reserved before creating the instance
GX_MAX_ATTEMPTS = 4           # GX hosts tried per day (2026-12-06: the day died after 2 bad hosts with 4.88 USD left)
GX_PROVISION_DEADLINE_MIN = 100   # no new GX attempt starts later than this after the first one


# ------------------------------------------------------------------------------------------------ helpers
def notify(title: str, msg: str, priority: str = "default") -> None:
    if C.FAKE:
        title = "[fake] " + title
    try:
        p = subprocess.run(["bash", str(C.NOTIFY), "send", title, msg, priority], timeout=90, capture_output=True, text=True)
        if p.returncode != 0 or "push failed" in p.stderr:
            log.warning("notify failed: %s", p.stderr.strip()[-200:])
    except Exception as e:
        log.warning("notify failed: %s", e)


def loop_outcome(exp: Dict[str, Any]) -> Tuple[str, str]:
    """(label, ntfy priority) for the per-loop push: did the loop produce a meaningful simulation result?

    SUCCESS = verdict 'supported'; RESULT = 'refuted' (a real negative answer); NO CLEAR RESULT = GX ran but the
    pre-registered question was not answered ('inconclusive'); NO RUN = nothing reached the GPU for a non-infra reason;
    FAILED = GX jobs / the GPU / the loop itself failed."""
    st, verdict = exp.get("status"), (exp.get("verdict") or {}).get("status")
    v = exp.get("verifier") or {}
    n_ok, n_jobs = v.get("n_ok"), v.get("n_jobs")
    if exp.get("crash"):
        return f"FAILED (loop crashed: {exp['crash'][:60]})", "high"
    if st == "rejected":
        return "NO RUN (reviewer rejected every plan)", "default"
    if st == "infra_failed":
        return "FAILED (GPU instance could not be provisioned)", "high"
    if st == "no_jobs" or (exp.get("plan") and not exp.get("jobs")):   # _grade() later overwrites status "no_jobs" with "done"
        return "NO RUN (simulator queued no GX job)", "high"
    if n_jobs and not n_ok:
        return f"FAILED (all {n_jobs} GX jobs failed)", "high"
    if verdict == "supported":
        return "SUCCESS (hypothesis supported)", "default"
    if verdict == "refuted":
        return "RESULT (hypothesis refuted, meaningful negative)", "default"
    if verdict == "inconclusive":
        return "NO CLEAR RESULT (inconclusive)", "default"
    if verdict == "failed":
        return "FAILED (auditor: experiment failed)", "high"
    if verdict == "no_verdict":
        return "NO CLEAR RESULT (auditor gave no verdict)", "high"
    return f"UNKNOWN (status {st}, verdict {verdict})", "high"


def loop_message(exp: Dict[str, Any], label: str, loop_min: float, loop_usd: float, ledger: Ledger) -> str:
    v = exp.get("verifier") or {}
    title = (exp.get("plan") or {}).get("title") or "(no approved plan)"
    lines = [f"{exp['id']}: {title[:110]}"]
    if v.get("n_jobs"):
        lines.append(f"GX jobs ok {v.get('n_ok')}/{v.get('n_jobs')}, GPU {round((v.get('gpu_s_total') or 0) / 60)} min")
    bc = (exp.get("gx") or {}).get("build_check") or {}
    if bc:
        lines.append("Cyclone build check: " + ("pass" if bc.get("pass") else f"FAILED (gamma_max {bc.get('gamma_max')})"))
    summ = (exp.get("verdict") or {}).get("summary") or ""
    if summ:
        lines.append("Verdict: " + summ[:280] + ("..." if len(summ) > 280 else ""))
    lines.append(f"Loop {loop_min:.0f} min, {loop_usd:.2f} USD; day {ledger.spent():.2f} of {ledger.cap:.0f} USD")
    return "\n".join(lines)


def git_push(msg: str) -> None:
    cmds = [["git", "add", "notes/agents", "results/agent_loop"],
            ["git", "commit", "-q", "-m", f"{msg}\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"]]
    for c in cmds:
        p = subprocess.run(c, cwd=C.REPO, capture_output=True, text=True)
        if p.returncode != 0 and "nothing to commit" not in (p.stdout + p.stderr):
            log.warning("%s: %s", " ".join(c[:2]), (p.stderr or p.stdout)[-300:])
    for wait in (2, 4, 8, 16, 0):
        p = subprocess.run(["git", "push", "-q", "origin", "main"], cwd=C.REPO, capture_output=True, text=True)
        if p.returncode == 0:
            return
        if "rejected" in p.stderr or "fetch first" in p.stderr:
            subprocess.run(["git", "pull", "-q", "--rebase", "origin", "main"], cwd=C.REPO, capture_output=True)
        time.sleep(wait)
    log.warning("git push failed: %s", p.stderr[-300:])


class Heartbeat(threading.Thread):
    daemon = True

    def __init__(self) -> None:
        super().__init__()
        self.stop = threading.Event()

    def run(self) -> None:
        C.HEARTBEAT.parent.mkdir(parents=True, exist_ok=True)
        while not self.stop.is_set():
            C.HEARTBEAT.write_text(str(time.time()))
            self.stop.wait(60)


# ------------------------------------------------------------------------------------------------ day
class Day:
    def __init__(self, loops: int, use_reranker: bool, use_git: bool, problems: Optional[List[str]] = None) -> None:
        self.paths = C.Paths()
        self.ledger = Ledger(self.paths)
        self.loops, self.use_reranker, self.use_git = loops, use_reranker, use_git
        self.problems: List[Problem] = [PROBLEMS[k] for k in (problems or SCHEDULE)]
        self.problem: Problem = self.problems[0]
        self.goal = self.problem.goal
        self.problem_stats: Dict[str, Dict[str, Any]] = {}
        self.reranker_url: Optional[str] = None
        self.gx_future: Optional[asyncio.Future] = None
        self.gx_backend: Any = None
        self.stop_reason = ""
        self.gx_info: Dict[str, Any] = {}
        self.infra_errors: List[str] = []
        self.current: Optional[Dict[str, Any]] = None     # the experiment of the running loop

    # ---------------------------------------------------------- GPU
    def _adopt(self) -> None:
        """Instances of today that already exist (restart): bill them from their Vast start time."""
        if C.FAKE:
            return
        for d in V.ours():
            lbl = d.get("label", "")
            counted = lbl != C.RERANKER_LABEL
            start = float(d.get("start_date") or time.time())
            self.ledger.gpu_start(lbl, float(d.get("dph_total") or 0), start_epoch=start, counted=counted)
            log.info("adopted %s (%.3f USD/h)", lbl, float(d.get("dph_total") or 0))

    async def _provision_gx(self) -> Any:
        if C.FAKE:
            return FakeGX()
        rid = "gx_setup"
        self.ledger.reserve(rid, GX_SETUP_MIN / 60 * C.MAX_DPH)
        label = f"{C.LABEL_PREFIX}-gx-{self.paths.date}"
        try:
            host = await asyncio.to_thread(V.provision_gx, self.paths.date)
        except Exception:
            info = V.load_hosts().get("gx")
            if info and label not in self.ledger.live:
                self.ledger.gpu_start(label, float(info.get("dph") or C.MAX_DPH), start_epoch=info.get("created"))
            raise
        finally:
            self.ledger.release(rid)
        info = V.load_hosts().get("gx", {})
        if label not in self.ledger.live:
            self.ledger.gpu_start(label, host.dph or float(info.get("dph") or C.MAX_DPH), start_epoch=info.get("created"))
        g = GXBackend(host)
        self.gx_info = {"gpu": host.gpu_name, "dph": host.dph, "gx_commit": info.get("gx_commit")}
        # build check: GX's linear Cyclone benchmark first in the GPU queue (gamma_max 0.143 at ky 0.40, 5 min on a 3090)
        try:
            base = (C.GX_SRC / "benchmarks/linear/ITG_cyclone/itg_miller_adiabatic_electrons.in").read_text()
            base = base.replace("fields = true", "fields = false").replace("moments = true", "moments = false")
            await asyncio.to_thread(g.submit, "_system", f"cbc_build_check_{int(time.time())}", base, 8)
        except Exception as e:
            log.error("build check not submitted: %s", e)
        return g

    async def build_check(self) -> Dict[str, Any]:
        if C.FAKE or not self.gx_future or not self.gx_future.done() or self.gx_future.exception():
            return {}
        v = await asyncio.to_thread(self.gx_future.result().verify, "_system")
        out = {}
        for j in v.get("jobs", []):
            lin = j.get("linear") or {}
            gm = lin.get("gamma_max")
            out = {"job": j["job"], "status": j.get("status"), "gamma_max": gm, "ky_at_max": lin.get("ky_at_max"),
                   "pass": bool(gm and abs(gm - 0.143) / 0.143 < 0.03 and abs((lin.get("ky_at_max") or 0) - 0.4) < 0.06)}
        return out

    async def _provision_gx_retry(self) -> Any:
        """GX instance + build; on failure destroy it and try a fresh host (failed machines are blacklisted in vast.py),
        up to GX_MAX_ATTEMPTS hosts, while budget is left and within GX_PROVISION_DEADLINE_MIN of the first attempt."""
        label = f"{C.LABEL_PREFIX}-gx-{self.paths.date}"
        t0 = time.time()
        for attempt in range(1, GX_MAX_ATTEMPTS + 1):
            try:
                g = await self._provision_gx()
                log.info("GX ready (attempt %d, %.0f min after the first)", attempt, (time.time() - t0) / 60)
                return g
            except Exception as e:
                log.error("GX provisioning attempt %d failed (%s: %s)", attempt, type(e).__name__, str(e)[:400])
                self.infra_errors.append(f"GX provisioning attempt {attempt}: {str(e)[:600]}")
                await asyncio.to_thread(V.teardown, ("gx",))
                self.ledger.gpu_stop(label)
                if V.CANCEL.is_set():
                    raise
                why = ("no attempts left" if attempt == GX_MAX_ATTEMPTS else
                       f"{self.ledger.remaining():.2f} USD left" if self.ledger.remaining() < 0.5 else
                       f"{(time.time() - t0) / 60:.0f} min since the first attempt"
                       if time.time() - t0 > GX_PROVISION_DEADLINE_MIN * 60 else "")
                if why:
                    log.error("GX provisioning gives up after %d attempts (%s)", attempt, why)
                    raise
                log.info("retrying GX on a fresh host (attempt %d of %d)", attempt + 1, GX_MAX_ATTEMPTS)
        raise RuntimeError("unreachable")

    def ensure_gx(self) -> asyncio.Future:
        if self.gx_future is None or (self.gx_future.done() and self.gx_future.exception()):
            self.gx_future = asyncio.ensure_future(self._provision_gx_retry())
        return self.gx_future

    async def _provision_reranker(self) -> None:
        """Reranker pod for the knowledge notes. A pod that fails to boot is destroyed at once and one fresh pod is tried
        (user 2026-12-05: on 12-04 a stuck pod billed 0.81 USD all day while every agent ran without notes)."""
        if not self.use_reranker or C.FAKE:
            return
        for attempt in (1, 2):
            try:
                url = await asyncio.to_thread(V.provision_reranker)
                info = V.load_hosts().get("reranker", {})
                self.ledger.gpu_start(C.RERANKER_LABEL, float(info.get("dph") or 0), start_epoch=info.get("created"), counted=False)
                self.reranker_url = url
                log.info("reranker ready (attempt %d)", attempt)
                return
            except Exception as e:
                log.error("reranker attempt %d failed: %s", attempt, e)
                self.infra_errors.append(f"reranker attempt {attempt}: {str(e)[:1200]}")
                info = V.load_hosts().get("reranker")
                if info:     # book what the failed pod billed (uncounted by rule), blacklist its machine, destroy it
                    self.ledger.gpu_start(C.RERANKER_LABEL, float(info.get("dph") or 0), start_epoch=info.get("created"),
                                          counted=False)
                    try:
                        d = next((x for x in await asyncio.to_thread(V.list_instances)
                                  if int(x["id"]) == int(info.get("iid") or -1)), {})
                        if d.get("machine_id") is not None:
                            V.BAD_MACHINES.add(d["machine_id"])
                    except Exception as le:
                        log.warning("could not look up the failed reranker's machine: %s", le)
                try:
                    ids = await asyncio.to_thread(V.teardown, ("reranker",))
                    log.info("destroyed failed reranker pod(s) %s", ids)
                except Exception as te:
                    log.error("could not destroy the failed reranker pod: %s", te)
                self.ledger.gpu_stop(C.RERANKER_LABEL)
        log.error("reranker failed twice: the day runs without knowledge notes (feedback is still injected)")
        notify("gx-agent: notes reranker unavailable", "two reranker pods failed to boot and were destroyed; the day runs "
               "without knowledge notes (feedback and the registry still reach the agents)")

    def _book_unbooked(self) -> None:
        """Pods still booting at teardown are in instances.json but not in the ledger (2026-12-06: a reranker booted for
        19 min and was billed by Vast but booked nowhere). Book them from their creation time; gpu_stop closes them."""
        labels = {"gx": f"{C.LABEL_PREFIX}-gx-{self.paths.date}", "reranker": C.RERANKER_LABEL}
        for key, info in V.load_hosts().items():
            lbl = labels.get(key)
            if lbl and info.get("iid") and lbl not in self.ledger.live:
                self.ledger.gpu_start(lbl, float(info.get("dph") or 0), start_epoch=info.get("created"), counted=(key == "gx"))
                log.info("booked %s (%s) that was still booting at teardown", lbl, info.get("iid"))

    def gpu_policy(self) -> None:
        """Too many GPUs -> destroy the extras (only LABEL_PREFIX-* instances are ever touched)."""
        if C.FAKE:
            return
        try:
            mine = V.ours()
        except Exception:
            return
        gx = sorted([d for d in mine if d.get("label", "") != C.RERANKER_LABEL], key=lambda d: d.get("start_date") or 0)
        bad = [d for d in gx if int(d.get("num_gpus") or 1) > C.MAX_GPUS_PER_INSTANCE] + gx[C.MAX_GX_INSTANCES:]
        rr = [d for d in mine if d.get("label") == C.RERANKER_LABEL][1:]
        for d in {int(x["id"]): x for x in bad + rr}.values():
            log.error("GPU policy: destroying %s (%s gpus)", d.get("label"), d.get("num_gpus"))
            try:
                V.destroy(int(d["id"]))
                self.ledger.gpu_stop(d.get("label", ""))
            except Exception as e:
                log.error("destroy failed: %s", e)
            notify("gx-agent: GPU policy", f"destroyed an extra instance ({d.get('label')}, {d.get('num_gpus')} GPUs)")

    # ---------------------------------------------------------- waiting for jobs (code polls; no agent waits)
    async def wait_jobs(self, exp: Dict[str, Any]) -> Dict[str, Any]:
        g = await self.gx_future
        t0 = time.time()
        max_wait = sum(j["est_min"] for j in exp["jobs"]) * C.JOB_KILL_FACTOR * 60 + 900
        last_ok: Optional[Dict[str, Any]] = None
        err_since: Optional[float] = None
        while True:
            v = await asyncio.to_thread(g.verify, exp["id"])
            if "error" in v:
                # unknown state, NOT an empty queue: keep waiting (and keep the reservations) until the verifier answers
                err_since = err_since or time.time()
                log.warning("[%s] verifier error (%.0f min): %s", exp["id"], (time.time() - err_since) / 60, v["error"][:200])
                if time.time() - err_since > C.VERIFY_GIVEUP_MIN * 60:
                    msg = (f"{exp['id']}: verifier unreachable for {C.VERIFY_GIVEUP_MIN} min while jobs were pending; "
                           f"graded with the last known job state ({v['error'][:200]})")
                    log.error(msg)
                    self.infra_errors.append(msg)
                    R.event(exp, msg)
                    return {**(last_ok or {"jobs": []}), "error": v["error"], "stale": True}
            else:
                err_since, last_ok = None, v
                pending = [j for j in v.get("jobs", []) if j.get("status") in ("running", "queued", "not_started")]
                finished_now = False
                for j in v.get("jobs", []):
                    if j.get("status") not in ("running", "queued", "not_started"):
                        for rec in exp["jobs"]:
                            if rec["job"] == j["job"] and rec.get("reservation"):
                                self.ledger.release(rec.pop("reservation"))
                                rec["status"], rec["gpu_s"] = j.get("status"), j.get("gpu_s")
                                finished_now = True
                R.save(exp)
                if finished_now:
                    await self._harvest(g, exp)
                if not pending:
                    return v
            self.gpu_policy()
            if self.ledger.spent() + self.ledger.live_dph() * (10 / 60) >= self.ledger.cap - 0.05:
                log.error("cap reached while jobs run: cancelling")
                await asyncio.to_thread(g.cancel_all, exp["id"])
                self.stop_reason = "daily cap reached during GPU jobs"
                await asyncio.sleep(30)
                return await self._final_verify(g, exp, last_ok)
            if time.time() - t0 > max_wait:
                log.error("jobs exceeded the wait limit: cancelling")
                await asyncio.to_thread(g.cancel_all, exp["id"])
                await asyncio.sleep(30)
                return await self._final_verify(g, exp, last_ok)
            await asyncio.sleep(5 if C.FAKE else C.POLL_S)

    async def _final_verify(self, g: Any, exp: Dict[str, Any], last_ok: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        v = await asyncio.to_thread(g.verify_retry, exp["id"])
        if "error" in v and last_ok:
            v = {**last_ok, "error": v["error"], "stale": True}
        await self._harvest(g, exp)
        return v

    async def _harvest(self, g: Any, exp: Dict[str, Any]) -> None:
        """Copy the experiment's job folders to the EC2 (C.OUTPUTS) so a later day can grade them (gx_restore)."""
        try:
            ok, msg = await asyncio.to_thread(g.harvest, exp["id"])
        except Exception as e:
            ok, msg = False, f"{type(e).__name__}: {e}"
        if ok:
            exp["harvested"] = C.utc_now()
            R.save(exp)
        else:
            log.warning("[%s] harvest failed: %s", exp["id"], msg[:300])

    def _gx_ready(self) -> Any:
        f = self.gx_future
        if f is None or not f.done() or f.cancelled() or f.exception():
            return None
        return f.result()

    async def _refresh_verifier(self, exp: Dict[str, Any], why: str) -> None:
        """Re-run the verifier (with retries) so the analyst / auditor never grade a stale or unreadable record."""
        g = self._gx_ready()
        if g is None or not exp.get("jobs"):
            return
        old = exp.get("verifier") or {}
        v = await asyncio.to_thread(g.verify_retry, exp["id"])
        if "error" in v:
            if "error" not in old and old.get("jobs"):
                return                                   # keep the older readable record
            v = {**(old if old.get("jobs") else {"jobs": []}), "error": v["error"], "stale": True}
        if v != old:
            R.event(exp, f"verifier re-run {why}: n_ok {old.get('n_ok')} -> {v.get('n_ok')}"
                         + (" (still unreadable)" if "error" in v else ""))
        exp["verifier"] = v
        R.save(exp)
        await self._harvest(g, exp)

    async def _teardown_harvest(self, done: List[Dict[str, Any]]) -> None:
        """Before the instances are destroyed: copy every job folder of the day to the EC2 (finished output and the
        partial output of jobs still running), and record unfinished experiments / jobs instead of losing them silently
        (2026-12-08: a finished t=2000 run was deleted ungraded; 2026-12-09/11: budget stops left records 'approved'/'ran')."""
        exps = {e["id"]: e for e in done}
        if self.current is not None:
            exps.setdefault(self.current["id"], self.current)
        for e in exps.values():
            if e.get("status") in ("planning", "approved", "ran", "no_jobs"):
                e["status"] = "unfinished"
                R.event(e, f"unfinished at day end ({self.stop_reason or 'day ended'})")
        g = self._gx_ready()
        if g is None:
            return
        try:
            ok, msg = await asyncio.to_thread(g.harvest, None, 1200)
        except Exception as ex:
            ok, msg = False, f"{type(ex).__name__}: {ex}"
        if not ok:
            self.infra_errors.append(f"teardown harvest failed: {msg[:300]}")
        log.info("teardown harvest to %s: %s", C.OUTPUTS, "ok" if ok else msg[:200])
        for e in exps.values():
            if not e.get("jobs"):
                continue
            v = await asyncio.to_thread(g.verify, e["id"])
            if "error" in v:
                self.infra_errors.append(f"{e['id']}: job state unknown at teardown ({v['error'][:150]})")
                continue
            left = [f"{j['job']} ({j.get('status')})" for j in v.get("jobs", [])
                    if j.get("status") in ("running", "queued", "not_started")]
            if left:
                e["unfinished_at_teardown"] = left
                m = f"{e['id']}: jobs unfinished at teardown, partial output harvested: {', '.join(left)}"
                self.infra_errors.append(m)
                R.event(e, m)
            if ok:
                e["harvested"] = C.utc_now()
            R.save(e)

    # ---------------------------------------------------------- one loop
    def _ctx(self, exp: Dict[str, Any], extra: str = "") -> str:
        parts = [f"Experiment id: {exp['id']} (loop {exp['loop']}, problem {exp.get('problem', '').upper()}). JST date {self.paths.date}.",
                 f"Budget left for this problem today: {self.ledger.remaining():.2f} USD (day cap {self.ledger.cap:.2f})."]
        if exp.get("plan"):
            parts.append("APPROVED PLAN (pre-registered rule is frozen):\n" + json.dumps(exp["plan"], indent=1, ensure_ascii=False))
        return "\n\n".join(parts + ([extra] if extra else []))

    async def agent(self, role: str, exp: Dict[str, Any], loop: int, extra: str = "", attempt: str = "") -> Dict[str, Any]:
        if self.ledger.remaining() < 0.02:
            raise BudgetExceeded("no budget for the next agent")
        log.info("[%s] %s start (left %.2f USD)", exp["id"], role, self.ledger.remaining())
        fb = N.feedback_digest(exp.get("problem", ""), role)
        r = await run_agent(role, exp, self.ledger, self.paths, self.goal, self._ctx(exp, "\n\n".join(x for x in (fb, extra) if x)), loop,
                            gx_future=self.gx_future, reranker_url=self.reranker_url, attempt=attempt)
        rec = r["record"]
        log.info("[%s] %s done: %.0fs, %d steps, %d+%d tok, %.4f USD, stop=%s, notes in=%d written=%d, err=%s",
                 exp["id"], role, rec["duration_s"], rec["n_steps"], rec["input_tokens"], rec["output_tokens"],
                 rec["usd_total"], rec["stop_reason"], len(rec["notes_inserted"]), len(rec["notes_written"]), rec["error"])
        return r

    async def loop(self, k: int) -> Dict[str, Any]:
        exp = R.new(self.paths.date, k, self.goal, self.problem.key)
        self.current = exp
        R.event(exp, "planning")
        feedback = ""
        approved = None
        for attempt in ("", "_r2"):
            exp["plans"] = []
            pl = await self.agent("planner", exp, k, extra=(f"Registry digest (problem {self.problem.key.upper()}):\n" +
                                                                 R.digest(problem=self.problem.key) + feedback), attempt=attempt)
            plans = exp.get("plans") or []
            if not plans:
                R.event(exp, f"planner{attempt} produced no valid plan")
                feedback = "\n\nYour previous attempt submitted no valid plan: use submit_plan with valid JSON."
                continue
            rv = await self.agent("reviewer", exp, k, attempt=attempt, extra="PLANS TO REVIEW:\n" + "\n\n".join(
                f"Plan {i + 1}:\n{json.dumps(p, indent=1, ensure_ascii=False)}" for i, p in enumerate(plans)))
            review = rv["submitted"].get("review")
            exp["review"] = review
            R.save(exp)
            if review and review.get("decision") == "approve":
                approved = plans[review["choice"] - 1]
                break
            feedback = ("\n\nREVIEWER REJECTED the previous plans. Requested changes:\n" +
                        str((review or {}).get("requested_changes") or "no review submitted") +
                        "\nClosest prior work found: " + json.dumps((review or {}).get("closest_prior_work", []))[:1500])
            R.event(exp, "plans rejected")
        if approved is None:
            exp["status"] = "rejected"
            R.event(exp, "no plan approved; loop ends without GPU")
            return exp
        exp["plan"], exp["preregistered"], exp["status"] = approved, approved.get("preregistered"), "approved"
        R.event(exp, f"approved: {approved.get('title')}")

        try:
            await self.ensure_gx()
        except Exception as e:
            exp["status"] = "infra_failed"
            exp["verdict"] = {"status": "failed", "summary": f"GPU instance could not be provisioned: {str(e)[:700]}",
                              "checks": [], "lessons": ["infrastructure failure, not a scientific result; fix the GX build first"]}
            R.event(exp, "infra failure: no GPU; day stops")
            self.stop_reason = f"GPU provisioning failed: {str(e)[:200]}"
            notify("gx-agent: GPU provisioning failed", self.stop_reason[:180])
            return exp
        sim = await self.agent("simulator", exp, k)
        if not exp["jobs"]:
            exp["status"] = "no_jobs"
            R.event(exp, "simulator queued no job")
            return await self._grade(exp, k, note="The simulator queued no job (see its run record).")
        v = await self.wait_jobs(exp)
        exp["verifier"] = v
        exp["gx"] = {**self.gx_info, "build_check": await self.build_check()}
        R.save(exp)
        if exp["gx"]["build_check"] and not exp["gx"]["build_check"].get("pass"):
            R.event(exp, f"BUILD CHECK FAILED: {exp['gx']['build_check']}")
        failed = [j for j in v.get("jobs", []) if j.get("status") in ("failed", "killed")]
        used = sum(j["est_min"] for j in exp["jobs"])
        if failed and used < C.LOOP_GPU_MIN and not self.stop_reason and self.ledger.remaining() > 0.3:
            R.event(exp, f"fix round for {len(failed)} failed jobs")
            await self.agent("simulator", exp, k, attempt="_fix", extra="VERIFIER OUTPUT (fix the failed jobs):\n" +
                             json.dumps({"jobs": failed}, default=float)[:5000])
            v = await self.wait_jobs(exp)
            exp["verifier"] = v
            R.save(exp)
        exp["status"] = "ran"
        return await self._grade(exp, k)

    async def _grade(self, exp: Dict[str, Any], k: int, note: str = "") -> Dict[str, Any]:
        if "error" in (exp.get("verifier") or {}):
            await self._refresh_verifier(exp, "before the analyst")
        vtxt = json.dumps(exp.get("verifier") or {"jobs": []}, default=float)[:6000]
        an = await self.agent("analyst", exp, k, extra=f"{note}\nVERIFIER OUTPUT:\n{vtxt}")
        exp["results"] = an["submitted"].get("result")
        R.save(exp)
        await self._refresh_verifier(exp, "before the auditor")
        vtxt = json.dumps(exp.get("verifier") or {"jobs": []}, default=float)[:6000]
        au = await self.agent("auditor", exp, k, extra=(f"{note}\nVERIFIER OUTPUT:\n{vtxt}\n\nANALYST RESULT:\n" +
                                                         json.dumps(exp["results"], ensure_ascii=False, default=str)[:4000]))
        if not au["submitted"].get("verdict"):     # seen 2026-12-03 (offline test): verdict written as prose, tool never called
            R.event(exp, "auditor submitted no verdict; one retry")
            au = await self.agent("auditor", exp, k, attempt="_r2", extra=(
                "YOUR PREVIOUS RUN ENDED WITHOUT CALLING submit_verdict. Its final text was:\n" +
                str(au.get("record", {}).get("final_text") or "")[:3000] +
                "\n\nCall submit_verdict now (status, summary, checks, lessons); do not redo the analysis."))
        exp["verdict"] = au["submitted"].get("verdict") or {"status": "no_verdict"}
        exp["status"] = "done"
        R.event(exp, f"verdict: {exp['verdict'].get('status')}")
        return exp

    # ---------------------------------------------------------- the day
    async def run(self) -> None:
        hb = Heartbeat()
        hb.start()
        done: List[Dict[str, Any]] = []
        try:
            notify(f"gx-agent {self.paths.date}: day started",
                   "problems: " + ", ".join(f"{p.key.upper()} up to {p.loops} loops / {p.usd:.2f} USD" for p in self.problems) +
                   f"; at most {self.loops} loops, {self.ledger.cap:.0f} USD cap ({self.ledger.remaining():.2f} USD left); "
                   f"reranker {'on' if self.use_reranker else 'off'}. A push follows every loop.")
            self._adopt()
            rr = asyncio.ensure_future(self._provision_reranker())
            self.ensure_gx()                      # boots + builds while planner/reviewer read the local GX source
            if self.use_reranker and not C.FAKE:
                # wait up to 45 min for the notes reranker, but stop waiting at once if GX has failed for good
                # (2026-12-06: GX was dead long before the wait ended and the day only noticed at 45 min)
                deadline = time.time() + 45 * 60
                while not rr.done() and time.time() < deadline and not (self.gx_future.done() and self.gx_future.exception()):
                    pend = {rr} | (set() if self.gx_future.done() else {self.gx_future})
                    await asyncio.wait(pend, timeout=deadline - time.time(), return_when=asyncio.FIRST_COMPLETED)
                if not rr.done() and not (self.gx_future.done() and self.gx_future.exception()):
                    log.error("reranker not ready after 45 min; first agents run without notes")
            if self.gx_future.done() and self.gx_future.exception():
                self.stop_reason = f"GPU provisioning failed before any agent ran: {str(self.gx_future.exception())[:600]}"
                notify("gx-agent: GPU provisioning failed", self.stop_reason[:180])
            k = 0
            for prob in self.problems:
                if self.stop_reason or k >= self.loops:
                    break
                self.problem, self.goal = prob, prob.goal
                self.ledger.set_scope(prob.key, prob.usd)
                tag = prob.key.upper()
                st = self.problem_stats.setdefault(prob.key, {"loops": 0, "usd": 0.0, "limit_usd": prob.usd,
                                                              "max_loops": prob.loops, "stop": ""})
                log.info("problem %s: up to %d loops, %.2f USD (%s)", tag, prob.loops, prob.usd, prob.idea)
                for _ in range(prob.loops):
                    if self.stop_reason or k >= self.loops:
                        break
                    if self.ledger.global_remaining() < MIN_LOOP_USD:
                        self.stop_reason = f"budget: {self.ledger.global_remaining():.2f} USD left < {MIN_LOOP_USD}"
                        break
                    if self.ledger.remaining() < MIN_LOOP_USD:
                        st["stop"] = (f"problem budget: {self.ledger.remaining():.2f} USD of its {prob.usd:.2f} left "
                                      f"< {MIN_LOOP_USD}")
                        break
                    k += 1
                    t_loop, usd0 = time.time(), self.ledger.spent()
                    try:
                        exp = await self.loop(k)
                    except BudgetExceeded as e:
                        if self.ledger.global_remaining() < MIN_LOOP_USD:
                            self.stop_reason = f"budget: {e}"
                        else:
                            st["stop"] = f"problem budget: {e}"
                        notify(f"gx-agent {self.paths.date} loop {k}/{self.loops} [{tag}]: STOPPED (budget)",
                               f"{'daily cap' if self.stop_reason else tag + ' share'} reached inside the loop: "
                               f"{str(e)[:150]}; day {self.ledger.spent():.2f} of {self.ledger.cap:.0f} USD")
                        break
                    except Exception as e:
                        self.stop_reason = f"error in loop {k}: {type(e).__name__}: {e}"
                        log.exception("loop %d crashed", k)
                        notify(f"gx-agent {self.paths.date} loop {k}/{self.loops} [{tag}]: FAILED (loop crashed)",
                               f"{type(e).__name__}: {str(e)[:200]}. Day stops; instances are destroyed. "
                               f"Log .agentloop/{self.paths.date}/day.log", "high")
                        break
                    done.append(exp)
                    st["loops"] += 1
                    cost = {kk: round(v, 4) for kk, v in self.ledger.by_kind().items()}
                    exp["cost_usd_day_so_far"] = cost
                    label, prio = loop_outcome(exp)
                    exp["outcome"] = label
                    R.save(exp)
                    if self.use_git:
                        git_push(f"agentloop {self.paths.date} loop {k} [{tag}]: {exp['id']} {exp['status']} "
                                 f"({(exp.get('verdict') or {}).get('status', '-')})")
                    notify(f"gx-agent {self.paths.date} loop {k}/{self.loops} [{tag}]: {label}",
                           loop_message(exp, label, (time.time() - t_loop) / 60, self.ledger.spent() - usd0, self.ledger), prio)
                st["usd"] = round(self.ledger.scope_spent(), 4)
                st["stop"] = st["stop"] or (f"day stopped: {self.stop_reason}" if self.stop_reason else f"{st['loops']} loops done")
                self.ledger.set_scope(None)
            self.stop_reason = self.stop_reason or f"{len(done)} loops finished"
        except Exception as e:
            self.stop_reason = f"error: {type(e).__name__}: {e}"
            log.exception("day failed")
        finally:
            hb.stop.set()
            V.CANCEL.set()          # provisioning threads still polling (e.g. a booting reranker) stop within ~1 min
            if self.gx_future and not self.gx_future.done():
                self.gx_future.cancel()
            await self._teardown_harvest(done)
            if not C.FAKE:
                self._book_unbooked()
                try:
                    ids = await asyncio.to_thread(V.teardown)
                    log.info("teardown destroyed %s", ids)
                except Exception as e:
                    log.error("TEARDOWN FAILED: %s", e)
                    notify("gx-agent: TEARDOWN FAILED", f"destroy the {C.LABEL_PREFIX}-* Vast instances by hand")
            for key in list(self.ledger.live):
                self.ledger.gpu_stop(key)
            summary = {**self.ledger.summary(), "stop_reason": self.stop_reason, "infra_errors": self.infra_errors,
                       "problems": self.problem_stats,
                       "experiments": [{"id": e["id"], "problem": e.get("problem"), "status": e["status"],
                                        "verdict": (e.get("verdict") or {}).get("status"), "outcome": e.get("outcome"),
                                        "title": (e.get("plan") or {}).get("title")} for e in done],
                       "uncounted_reranker_gpu_usd": round(sum(x["usd"] for x in self.ledger.entries()
                                                               if x["kind"] == "gpu_uncounted"), 4),
                       "finished_at": C.utc_now()}
            (self.paths.results / "day_summary.json").write_text(json.dumps(summary, indent=1))
            log.info("DAY SUMMARY %s", json.dumps(summary))
            if self.use_git:
                git_push(f"agentloop {self.paths.date}: day summary ({self.stop_reason})")
            tally: Dict[str, int] = {}
            for e in done:
                key = (e.get("outcome") or loop_outcome(e)[0]).split(" (")[0]
                tally[key] = tally.get(key, 0) + 1
            per = "; ".join(f"{pk.upper()} {v['loops']} loops {v['usd']:.2f} USD" for pk, v in self.problem_stats.items())
            notify(f"gx-agent {self.paths.date}: day done",
                   f"{len(done)} loops ({per}): " + (", ".join(f"{n} {k}" for k, n in tally.items()) or "none") +
                   f". {summary['spent_usd']:.2f} USD of {self.ledger.cap:.0f} counted (+{summary['uncounted_reranker_gpu_usd']:.2f} "
                   f"reranker GPU, uncounted). Stop: {self.stop_reason[:120]}. Instances destroyed.")


def diagnose_gx(g: GXBackend) -> Dict[str, Any]:
    """GX does not start on the instance: collect package/driver facts and try fixes, each judged by a 25 s start of the benchmark."""
    def sh(cmd: str, t: int = 240) -> str:
        return g.exec(cmd, t)[1][-1500:]
    d: Dict[str, Any] = {}
    d["dpkg_nccl"] = sh("dpkg -l | grep -iE 'nccl|cutensor' | awk '{print $2, $3}'; apt-cache policy libnccl2 | head -8")
    d["driver"] = sh("nvidia-smi --query-gpu=name,driver_version --format=csv,noheader; nvcc --version | tail -2")
    d["ldd"] = sh("ldd /workspace/gx/gx | grep -iE 'nccl|cutensor|cudart'")
    d["madison"] = sh("apt-cache madison libnccl2 | head -6")
    job = sh("ls -d /workspace/agent_runs/_system/*/ | head -1").strip()
    start = f"cd {job} && rm -f *.nc && (timeout 25 /workspace/gx/gx job.in 2>&1 | grep -iE 'error|nccl|warn|Running|step' | head -8)"
    d["baseline_NCCL_DEBUG"] = sh(f"export NCCL_DEBUG=INFO; {start}", 60)
    for name, env in (("CUMEM_OFF", "NCCL_CUMEM_ENABLE=0"), ("P2P_SHM_OFF", "NCCL_P2P_DISABLE=1 NCCL_SHM_DISABLE=1"),
                      ("CUMEM_OFF_P2P_SHM_OFF", "NCCL_CUMEM_ENABLE=0 NCCL_P2P_DISABLE=1 NCCL_SHM_DISABLE=1")):
        d[f"variant_{name}"] = sh(f"export {env}; {start}", 60)
    d["pin_nccl_2.21.5"] = sh("apt-mark unhold libnccl2 libnccl-dev; apt-get install -y --allow-change-held-packages "
                              "--allow-downgrades libnccl2=2.21.5-1+cuda12.4 libnccl-dev=2.21.5-1+cuda12.4 2>&1 | tail -4; "
                              "dpkg -l | grep -i nccl | awk '{print $2, $3}'", 300)
    d["after_pin"] = sh(start, 60)
    return d


async def check(use_reranker: bool) -> None:
    """Infrastructure test, no agents: build GX on a fresh instance, run the Cyclone build check, boot the reranker, tear down."""
    d = Day(0, use_reranker, False)
    hb = Heartbeat()
    hb.start()
    out: Dict[str, Any] = {}
    try:
        d._adopt()
        rr = asyncio.ensure_future(d._provision_reranker())
        g = await d.ensure_gx()
        out["gx"] = d.gx_info
        t0 = time.time()
        while time.time() - t0 < 1200:
            bc = await d.build_check()
            if bc.get("status") in ("ok", "failed", "killed"):
                out["build_check"] = bc
                break
            await asyncio.sleep(20)
        out["build_check_raw"] = await asyncio.to_thread(g.verify, "_system")
        if not out.get("build_check", {}).get("pass"):
            out["diagnosis"] = await asyncio.to_thread(diagnose_gx, g)
        await rr
        out["reranker_url_ready"] = bool(d.reranker_url)
        if d.reranker_url:
            import urllib.request
            req = urllib.request.Request(d.reranker_url, data=json.dumps({"queries": ["q"], "keys": ["a", "b"], "k": 2}).encode(),
                                         headers={"Content-Type": "application/json"})
            out["reranker_reply"] = json.loads(urllib.request.urlopen(req, timeout=60).read())["output"][0]["keys"]
    except Exception as e:
        out["error"] = f"{type(e).__name__}: {str(e)[:800]}"
    finally:
        hb.stop.set()
        out["destroyed"] = await asyncio.to_thread(V.teardown)
        for key in list(d.ledger.live):
            d.ledger.gpu_stop(key)
        out["ledger"] = d.ledger.summary()
        print("CHECK RESULT " + json.dumps(out, default=float)[:6000])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--loops", type=int, default=2, help="max loops in total (the per-problem limits also apply)")
    ap.add_argument("--problems", default=",".join(SCHEDULE), help=f"comma-separated, in order; known: {','.join(PROBLEMS)}")
    ap.add_argument("--no-reranker", action="store_true")
    ap.add_argument("--no-git", action="store_true")
    ap.add_argument("--check", action="store_true", help="infrastructure test only (GX build + reranker), no agents")
    a = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    for n in ("httpx", "openai", "seimei", "urllib3"):
        logging.getLogger(n).setLevel(logging.WARNING)
    if a.check:
        asyncio.run(check(not a.no_reranker))
        return
    asyncio.run(Day(a.loops, not a.no_reranker, not a.no_git, [x.strip() for x in a.problems.split(",") if x.strip()]).run())


if __name__ == "__main__":
    main()
