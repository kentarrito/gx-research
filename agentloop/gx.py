"""GX job backend: real (ssh to the Vast GX instance) or fake (offline tests, AGENTLOOP_FAKE=1)."""
from __future__ import annotations

import json
import re
import shlex
import subprocess
import time
from typing import Any, Dict, List, Optional, Tuple

from . import config as C
from .vast import Host

RUNS = "/workspace/agent_runs"
OUT_LIMIT = 2800

_JOB_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,40}$")


def clip(s: str, n: int = OUT_LIMIT) -> str:
    s = s or ""
    return s if len(s) <= n else s[: n // 3] + f"\n...[{len(s) - n} chars cut]...\n" + s[-(2 * n // 3):]


class GXBackend:
    def __init__(self, host: Host) -> None:
        self.h = host

    def exec(self, cmd: str, timeout: int = 120) -> Tuple[int, str]:
        wrapped = f"cd /workspace && timeout {int(timeout)} bash -lc {shlex.quote(cmd)}"
        try:
            p = self.h.run(wrapped, timeout=timeout + 30)
        except subprocess.TimeoutExpired:
            return 124, f"[timeout after {timeout}s]"
        return p.returncode, clip((p.stdout or "") + (("\n[stderr]\n" + p.stderr) if p.stderr.strip() else ""))

    def write_file(self, remote: str, text: str) -> None:
        p = subprocess.run(self.h.ssh_cmd() + [f"mkdir -p $(dirname {shlex.quote(remote)}) && cat > {shlex.quote(remote)}"],
                           input=text, capture_output=True, text=True, timeout=60)
        if p.returncode != 0:
            raise RuntimeError(f"write {remote}: {p.stderr[-300:]}")

    def submit(self, exp_id: str, job: str, input_text: str, est_min: float) -> str:
        d = f"{RUNS}/{exp_id}/{job}"
        if self.exec(f"test -e {d} && echo EXISTS", timeout=20)[1].strip().startswith("EXISTS"):
            raise ValueError(f"job '{job}' already exists in this experiment; pick a new name")
        self.write_file(f"{d}/job.in", input_text)
        t = int(est_min * 60 * C.JOB_KILL_FACTOR) + 60
        self.h.run(f"nohup bash /workspace/agentloop/run_job.sh {d} {t} > /dev/null 2>&1 &", timeout=60, check=True)
        return d

    def verify(self, exp_id: str) -> Dict[str, Any]:
        rc, out = 0, ""
        p = self.h.run(f"python3 /workspace/agentloop/verify_gx.py {RUNS}/{exp_id}", timeout=300)
        try:
            return json.loads(p.stdout.strip().splitlines()[-1])
        except Exception:
            return {"error": f"verifier output unreadable: {p.stdout[-300:]} {p.stderr[-300:]}", "jobs": []}

    def cancel_all(self, exp_id: Optional[str] = None) -> None:
        pat = f"{RUNS}/{exp_id}" if exp_id else RUNS
        self.h.run(f"for d in {pat}/*/ {pat}/*/*/; do [ -f $d/job.in ] && [ ! -f $d/started ] && touch $d/cancel; done; "
                   f"pkill -INT -f '/workspace/gx/gx job.in' || true", timeout=60)

    def running(self, exp_id: str) -> List[str]:
        v = self.verify(exp_id)
        return [j["job"] for j in v.get("jobs", []) if j.get("status") in ("running", "queued", "not_started")]


class FakeGX:
    """Offline stand-in: every job 'runs' instantly and produces a plausible linear result."""

    def __init__(self) -> None:
        self.jobs: Dict[str, Dict[str, Dict[str, Any]]] = {}

    def exec(self, cmd: str, timeout: int = 120) -> Tuple[int, str]:
        if "ls" in cmd and "benchmarks" in cmd:
            return 0, "linear/ITG_cyclone/itg_miller_adiabatic_electrons.in\nnonlinear/w7x/w7x_adiabatic_electrons.in"
        if cmd.strip().startswith("cat ") and ".in" in cmd:
            return 0, "[Dimensions]\n ntheta = 24\n nky = 16\n[Domain]\n boundary = \"linked\"\n[Time]\n t_max = 150.0\n"
        return 0, f"(fake exec) {cmd[:200]}"

    def submit(self, exp_id: str, job: str, input_text: str, est_min: float) -> str:
        self.jobs.setdefault(exp_id, {})
        if job in self.jobs[exp_id]:
            raise ValueError(f"job '{job}' already exists in this experiment; pick a new name")
        self.jobs[exp_id][job] = {"job": job, "status": "ok", "gpu_s": int(est_min * 30), "checks": {"out_nc": True},
                                  "problems": [], "linear": {"gamma_max": 0.1 + 0.01 * len(self.jobs[exp_id]),
                                                             "ky_at_max": 0.4, "trend": "growing"}}
        return f"{RUNS}/{exp_id}/{job}"

    def verify(self, exp_id: str) -> Dict[str, Any]:
        jobs = list(self.jobs.get(exp_id, {}).values())
        return {"exp_dir": exp_id, "n_jobs": len(jobs), "n_ok": len(jobs), "gpu_s_total": sum(j["gpu_s"] for j in jobs),
                "jobs": jobs}

    def cancel_all(self, exp_id: Optional[str] = None) -> None:
        pass

    def running(self, exp_id: str) -> List[str]:
        return []


def valid_job_name(name: str) -> bool:
    return bool(_JOB_RE.match(name or ""))
