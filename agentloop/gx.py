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
VAR = "/workspace/gx_var"          # patched GX copies, one per experiment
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

    def submit(self, exp_id: str, job: str, input_text: str, est_min: float, build: str = "stock") -> str:
        d = f"{RUNS}/{exp_id}/{job}"
        binary = "/workspace/gx/gx"
        if build == "patched":
            vd = f"{VAR}/{exp_id}"
            if not self.exec(f"test -f {vd}/.built && test ! -f {vd}/.needs_build && echo OK", timeout=20)[1].strip().startswith("OK"):
                raise ValueError("no up-to-date patched build for this experiment: gx_patch, then gx_build first")
            binary = f"{vd}/gx"
        if self.exec(f"test -e {d} && echo EXISTS", timeout=20)[1].strip().startswith("EXISTS"):
            raise ValueError(f"job '{job}' already exists in this experiment; pick a new name")
        self.write_file(f"{d}/job.in", input_text)
        t = int(est_min * 60 * C.JOB_KILL_FACTOR) + 60
        self.h.run(f"nohup bash /workspace/agentloop/run_job.sh {d} {t} {binary} > /dev/null 2>&1 &", timeout=60, check=True)
        return d

    # ---- agent code edits: a per-experiment copy of GX on the instance (agentloop/remote/patch_gx.py)
    def patch(self, exp_id: str, path: str, old_text: str, new_text: str) -> Dict[str, Any]:
        tmp = f"/workspace/agentloop/tmp_{exp_id}"
        self.write_file(f"{tmp}/old.txt", old_text)
        self.write_file(f"{tmp}/new.txt", new_text)
        rc, out = self.exec(f"python3 /workspace/agentloop/patch_gx.py apply {shlex.quote(exp_id)} {shlex.quote(path)} "
                            f"{tmp}/old.txt {tmp}/new.txt", timeout=600)    # first call copies the GX tree
        try:
            return json.loads(out.strip().splitlines()[-1])
        except Exception:
            return {"ok": False, "error": f"patch helper output unreadable (rc {rc}): {out[-500:]}"}

    def build_variant(self, exp_id: str) -> Tuple[bool, str]:
        rc, out = self.exec(f"python3 /workspace/agentloop/patch_gx.py build {shlex.quote(exp_id)}", timeout=1500)
        return rc == 0 and "BUILD_OK" in out, out[-2000:]

    def patch_diff(self, exp_id: str) -> str:
        return self.exec(f"cat {VAR}/{exp_id}/AGENT_PATCH.diff 2>/dev/null", timeout=30)[1]

    def verify(self, exp_id: str) -> Dict[str, Any]:
        """Verifier output, or {"error": ..., "jobs": []} when the instance cannot be reached or the output is unreadable.
        Callers must treat "error" as UNKNOWN job state, never as "no job pending" (2026-12-07..11: an ssh drop read as
        an empty queue started the analyst while jobs ran, and teardown then deleted the finished output)."""
        try:
            p = self.h.run(f"python3 /workspace/agentloop/verify_gx.py {RUNS}/{exp_id}", timeout=300)
        except Exception as e:
            return {"error": f"verifier unreachable: {type(e).__name__}: {str(e)[:300]}", "jobs": []}
        try:
            return json.loads(p.stdout.strip().splitlines()[-1])
        except Exception:
            return {"error": f"verifier output unreadable (ssh rc {p.returncode}): {p.stdout[-300:]} {p.stderr[-300:]}",
                    "jobs": []}

    def verify_retry(self, exp_id: str, waits: Tuple[int, ...] = (15, 45, 90, 180)) -> Dict[str, Any]:
        """verify(), retried with backoff (~5.5 min in all) while it returns an error."""
        v = self.verify(exp_id)
        for w in waits:
            if "error" not in v:
                break
            time.sleep(w)
            v = self.verify(exp_id)
        return v

    def _rsync(self, src: str, dst: str, extra: List[str], timeout: int) -> Tuple[bool, str]:
        ssh = shlex.join(self.h.ssh_cmd()[:-1])
        cmd = ["rsync", "-a", "--partial", "--exclude", "*restart*", f"--max-size={C.HARVEST_MAX_MB}m", *extra, "-e", ssh, src, dst]
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return False, f"rsync timed out after {timeout}s"
        return p.returncode == 0, (p.stderr or p.stdout or "").strip()[-400:]

    def harvest(self, exp_id: Optional[str] = None, timeout: int = 600) -> Tuple[bool, str]:
        """Copy job folders (job.in, run.log, markers, *.out.nc; no restart files, nothing over HARVEST_MAX_MB) from the
        instance to the EC2 (C.OUTPUTS/<exp_id>/<job>/, untracked), so output survives the daily teardown. Incremental."""
        user_host = self.h.ssh_cmd()[-1]
        if exp_id:
            dst = C.OUTPUTS / exp_id
            src = f"{user_host}:{RUNS}/{exp_id}/"
        else:
            dst = C.OUTPUTS
            src = f"{user_host}:{RUNS}/"
        dst.mkdir(parents=True, exist_ok=True)
        return self._rsync(src, f"{dst}/", [], timeout)

    def restore(self, exp_id: str, timeout: int = 600) -> Tuple[bool, str]:
        """Copy a harvested experiment back to /workspace/agent_runs/<exp_id>/ on this instance (existing files are kept)."""
        src = C.OUTPUTS / exp_id
        if not src.is_dir():
            return False, f"nothing harvested for {exp_id}"
        return self._rsync(f"{src}/", f"{self.h.ssh_cmd()[-1]}:{RUNS}/{exp_id}/",
                           ["--ignore-existing", f"--rsync-path=mkdir -p {RUNS}/{exp_id} && rsync"], timeout)

    def cancel_all(self, exp_id: Optional[str] = None) -> None:
        pat = f"{RUNS}/{exp_id}" if exp_id else RUNS
        self.h.run(f"for d in {pat}/*/ {pat}/*/*/; do [ -f $d/job.in ] && [ ! -f $d/started ] && touch $d/cancel; done; "
                   f"pkill -INT -f '/gx job[.]in' || true", timeout=60)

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

    def patch(self, exp_id: str, path: str, old_text: str, new_text: str) -> Dict[str, Any]:
        self.patches = getattr(self, "patches", {})
        self.patches.setdefault(exp_id, []).append(path)
        self.built = {k for k in getattr(self, "built", set()) if k != exp_id}
        return {"ok": True, "file": path, "diff_vs_stock": f"--- a/{path}\n+++ b/{path}\n-{old_text[:80]}\n+{new_text[:80]}"}

    def build_variant(self, exp_id: str) -> Tuple[bool, str]:
        self.built = getattr(self, "built", set()) | {exp_id}
        return True, "BUILD_OK (fake)"

    def patch_diff(self, exp_id: str) -> str:
        return "\n".join(getattr(self, "patches", {}).get(exp_id, []))

    def submit(self, exp_id: str, job: str, input_text: str, est_min: float, build: str = "stock") -> str:
        if build == "patched" and exp_id not in getattr(self, "built", set()):
            raise ValueError("no up-to-date patched build for this experiment: gx_patch, then gx_build first")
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

    def verify_retry(self, exp_id: str, waits: Tuple[int, ...] = ()) -> Dict[str, Any]:
        return self.verify(exp_id)

    def harvest(self, exp_id: Optional[str] = None, timeout: int = 600) -> Tuple[bool, str]:
        return True, "(fake harvest)"

    def restore(self, exp_id: str, timeout: int = 600) -> Tuple[bool, str]:
        src = C.OUTPUTS / exp_id
        return (src.is_dir(), "(fake restore)" if src.is_dir() else f"nothing harvested for {exp_id}")

    def cancel_all(self, exp_id: Optional[str] = None) -> None:
        pass

    def running(self, exp_id: str) -> List[str]:
        return []


def valid_job_name(name: str) -> bool:
    return bool(_JOB_RE.match(name or ""))
