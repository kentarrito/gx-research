"""Vast.ai lifecycle for the agent loop: one GX instance (counted against the cap) and one reranker pod (not counted,
user rule: reranker billed per token). Everything this module creates is labelled `kentarrito-gx-agent-*` (config.LABEL_PREFIX); it never touches
other instances. The CLI is keyed through ~/.config/vastai, so the API key never shows up in `ps`.
"""
from __future__ import annotations

import json
import logging
import shlex
import subprocess
import tarfile
import tempfile
import threading
import time
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional

from . import config as C

log = logging.getLogger("agentloop.vast")


class VastError(RuntimeError):
    pass


BAD_MACHINES: set = set()      # machine_ids that never became ready or where the GX smoke start failed; skipped by create()
# Rented hosts are throw-away and Vast reuses public IP:port pairs across machines: never pin their host keys in
# ~/.ssh/known_hosts (with accept-new a reused pair with a new key fails every ssh = "not ready", suspected 2026-12-05).
HOSTKEY_OPTS = ["-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null"]
READY_TIMEOUT_S = 1500         # 900 s was too short on 2026-12-02 (1 of 2) and 2026-12-05 (2 of 2 GX, 1 reranker)
# A host that cannot reach the image registry never recovers (2026-12-06: machine 138174 showed `Error response from daemon:
# Get "https://registry-1.docker.io/v2/": ... connection refused` for 25 min for both pods). Give up after PULL_FAIL_S of such
# messages without pull progress, blacklist the machine and let the caller rent another one.
PULL_FAIL_S = 240
PULL_ERR = ("error response from daemon", "retries exceeded", "connection refused", "unexpected eof", "tls handshake",
            "i/o timeout", "no such host", "toomanyrequests")
PULL_PROGRESS = ("download complete", "pull complete", "verifying checksum", "downloading", "extracting", "already exists")
CANCEL = threading.Event()     # set by the orchestrator at teardown: provisioning threads stop polling a destroyed host
_RENT_LOCK = threading.Lock()
IN_USE: Dict[str, Any] = {}    # role -> machine_id rented today; GX and reranker never share a machine (12-06: one bad host killed both)


def _check_cancel() -> None:
    if CANCEL.is_set():
        raise VastError("cancelled (day is tearing down)")


def _cli(*args: str, timeout: int = 120) -> str:
    p = subprocess.run([str(C.VASTAI), *args], capture_output=True, text=True, timeout=timeout)
    if p.returncode != 0:
        raise VastError(f"vastai {' '.join(args[:3])}: {p.stderr.strip()[:300] or p.stdout.strip()[:300]}")
    return p.stdout


def list_instances() -> List[Dict[str, Any]]:
    return json.loads(_cli("show", "instances", "--raw") or "[]")


def ours(instances: Optional[List[Dict[str, Any]]] = None) -> List[Dict[str, Any]]:
    return [d for d in (instances if instances is not None else list_instances())
            if str(d.get("label") or "").startswith(C.LABEL_PREFIX)]


def destroy(iid: int) -> None:
    _cli("destroy", "instance", str(iid), "-y")


def ssh_port(d: Dict[str, Any]) -> Optional[int]:
    p = (d.get("ports") or {}).get("22/tcp") or []
    return int(p[0]["HostPort"]) if p else (int(d["ssh_port"]) if d.get("ssh_port") and d.get("direct_port_start") is None else None)


def host_port(d: Dict[str, Any], port: int) -> Optional[int]:
    p = (d.get("ports") or {}).get(f"{port}/tcp") or []
    return int(p[0]["HostPort"]) if p else None


@dataclass
class Host:
    iid: int
    ip: str
    port: int
    gpu_name: str
    dph: float
    label: str

    def ssh_cmd(self) -> List[str]:
        return ["ssh", "-i", str(C.SSH_KEY), "-p", str(self.port), *HOSTKEY_OPTS,
                "-o", "ConnectTimeout=20", "-o", "ServerAliveInterval=15", "-o", "LogLevel=ERROR", f"root@{self.ip}"]

    def run(self, cmd: str, timeout: int = 120, check: bool = False) -> subprocess.CompletedProcess:
        p = subprocess.run(self.ssh_cmd() + [cmd], capture_output=True, text=True, timeout=timeout)
        if check and p.returncode != 0:
            raise VastError(f"ssh rc={p.returncode}: {p.stderr.strip()[-300:]}")
        return p

    def put(self, local: Path, remote: str, timeout: int = 300) -> None:
        p = subprocess.run(["scp", "-i", str(C.SSH_KEY), "-P", str(self.port), *HOSTKEY_OPTS,
                            "-o", "LogLevel=ERROR", "-r", str(local), f"root@{self.ip}:{remote}"],
                           capture_output=True, text=True, timeout=timeout)
        if p.returncode != 0:
            raise VastError(f"scp {local}: {p.stderr.strip()[-300:]}")

    def get(self, remote: str, local: Path, timeout: int = 300) -> None:
        p = subprocess.run(["scp", "-i", str(C.SSH_KEY), "-P", str(self.port), *HOSTKEY_OPTS,
                            "-o", "LogLevel=ERROR", f"root@{self.ip}:{remote}", str(local)],
                           capture_output=True, text=True, timeout=timeout)
        if p.returncode != 0:
            raise VastError(f"scp get {remote}: {p.stderr.strip()[-300:]}")


def _save_hosts(hosts: Dict[str, Dict[str, Any]]) -> None:
    C.INSTANCES_FILE.parent.mkdir(parents=True, exist_ok=True)
    C.INSTANCES_FILE.write_text(json.dumps(hosts, indent=1))
    C.INSTANCES_FILE.chmod(0o600)


def load_hosts() -> Dict[str, Dict[str, Any]]:
    try:
        return json.loads(C.INSTANCES_FILE.read_text())
    except Exception:
        return {}


def search_offers(max_dph: float, gpu_names: List[str], disk: int, cuda: float = 12.4) -> List[Dict[str, Any]]:
    q = (f"num_gpus={C.MAX_GPUS_PER_INSTANCE} verified=true rentable=true direct_port_count>=1 disk_space>={disk} "
         f"reliability>0.98 inet_down>=300 dph_total<={max_dph} cuda_max_good>={cuda} gpu_name in [{','.join(gpu_names)}]")
    offers = json.loads(_cli("search", "offers", q, "-o", "dph_total", "--raw") or "[]")
    return [o for o in offers if int(o.get("num_gpus", 9)) <= C.MAX_GPUS_PER_INSTANCE]


def create(role: str, label: str, image: str, disk: int, max_dph: float, env: str = "", cuda: float = 12.4) -> Dict[str, Any]:
    if not C.SSH_KEY.exists():
        raise VastError("no ~/.ssh/id_ed25519")
    keys = _cli("show", "ssh-keys")
    if "ssh-ed25519" not in keys:
        _cli("create", "ssh-key", C.SSH_KEY.with_suffix(".pub").read_text().strip())
    with _RENT_LOCK:      # serialised so GX and reranker (created in parallel threads) see each other's machine
        return _create_locked(role, label, image, disk, max_dph, env, cuda)


def _create_locked(role: str, label: str, image: str, disk: int, max_dph: float, env: str, cuda: float) -> Dict[str, Any]:
    _check_cancel()
    avoid = BAD_MACHINES | {m for r, m in IN_USE.items() if r != role}
    offers = [o for o in search_offers(max_dph, C.GPU_NAMES, disk, cuda) if o.get("machine_id") not in avoid]
    if not offers:
        raise VastError(f"no offer <= {max_dph} USD/h for {role}")
    last = ""
    for o in offers[:5]:
        args = ["create", "instance", str(o["id"]), "--image", image, "--disk", str(disk), "--label", label, "--ssh",
                "--direct", "--raw"]
        if env:
            args += ["--env", env]
        try:
            out = _cli(*args)
        except VastError as e:
            last = str(e)
            continue
        try:
            iid = int(json.loads(out)["new_contract"])
        except Exception:
            last = out[:200]
            continue
        IN_USE[role] = o.get("machine_id")
        log.info("created %s instance %s (%s, %.3f USD/h, machine %s)", role, iid, o.get("gpu_name"), o.get("dph_total", 0),
                 o.get("machine_id"))
        return {"iid": iid, "gpu_name": o.get("gpu_name"), "dph": float(o.get("dph_total") or max_dph)}
    raise VastError(f"could not rent any offer for {role}: {last}")


def wait_ready(iid: int, label: str, timeout_s: int = READY_TIMEOUT_S, http_port: Optional[int] = None) -> Host:
    """Poll until the instance runs and answers ssh. On timeout the error says what was seen last (Vast status +
    status_msg, last ssh stderr, container log tail) and the machine is blacklisted so a retry rents another one."""
    t0 = time.time()
    last: Dict[str, Any] = {"status": "not listed", "msg": "", "ssh": "never tried", "machine": None}
    prev = None
    pull_err_since: Optional[float] = None
    while time.time() - t0 < timeout_s:
        _check_cancel()
        try:
            d = next((x for x in list_instances() if int(x["id"]) == iid), None)
        except Exception as e:  # transient API error
            log.warning("list_instances: %s", e)
            d = None
        if d:
            last.update(status=d.get("actual_status"), msg=str(d.get("status_msg") or "")[:200], machine=d.get("machine_id"))
            if (last["status"], last["msg"]) != prev:
                prev = (last["status"], last["msg"])
                log.info("%s %s: %s %s (%.0f s)", label, iid, last["status"], last["msg"][:120], time.time() - t0)
            m = last["msg"].lower()
            if last["status"] == "running" or any(k in m for k in PULL_PROGRESS):
                pull_err_since = None
            elif any(k in m for k in PULL_ERR) and pull_err_since is None:
                pull_err_since = time.time()
            if pull_err_since is not None and time.time() - pull_err_since > PULL_FAIL_S:
                if last["machine"] is not None:
                    BAD_MACHINES.add(last["machine"])
                raise VastError(f"instance {iid} cannot pull its image (machine {last['machine']} blacklisted): registry/network "
                                f"errors for {PULL_FAIL_S} s without progress, last status {last['status']} '{last['msg']}'")
        if d and d.get("actual_status") == "running" and d.get("public_ipaddr"):
            port = ssh_port(d)
            if port:
                h = Host(iid, d["public_ipaddr"].strip(), port, d.get("gpu_name", ""), float(d.get("dph_total") or 0), label)
                try:
                    r = h.run("true", timeout=30)
                    if r.returncode == 0:
                        log.info("%s %s ready after %.0f s", label, iid, time.time() - t0)
                        return h
                    last["ssh"] = f"rc={r.returncode} {r.stderr.strip()[-200:]}"
                except subprocess.TimeoutExpired:
                    last["ssh"] = "timeout"
            else:
                last["ssh"] = "no 22/tcp port mapped"
        time.sleep(15)
    if last["machine"] is not None:
        BAD_MACHINES.add(last["machine"])
    try:
        tail = _cli("logs", str(iid), "--tail", "8", timeout=60).strip().replace("\n", " | ")[-400:]
    except Exception as e:
        tail = f"(no logs: {str(e)[:80]})"
    raise VastError(f"instance {iid} not ready after {timeout_s}s (machine {last['machine']}, status {last['status']} "
                    f"'{last['msg']}', ssh {last['ssh']}; container log: {tail})")


# ------------------------------------------------------------------------------------------------ GX instance
def provision_gx(date: str) -> Host:
    """Create (or reuse) today's GX instance and build GX on it. Caller has already reserved budget."""
    label = f"{C.LABEL_PREFIX}-gx-{date}"
    existing = [d for d in ours() if d.get("label") == label and d.get("actual_status") in ("running", "loading", None)]
    if existing:
        info = {"iid": int(existing[0]["id"]), "gpu_name": existing[0].get("gpu_name"), "dph": float(existing[0].get("dph_total") or 0)}
    else:
        info = create("gx", label, C.GX_IMAGE, C.GX_DISK_GB, C.MAX_DPH)
    hosts = load_hosts()
    hosts["gx"] = {**info, "label": label, "created": time.time(), "state": "booting"}
    _save_hosts(hosts)
    h = wait_ready(info["iid"], label)
    arch = C.CUDA_ARCH.get(h.gpu_name, 86)
    h.run("mkdir -p /workspace/agentloop /workspace/scripts /workspace/agent_runs", check=True)
    for f in ("setup_gx_vast.sh", "analyze_linear.py", "analyze_nonlinear.py"):
        h.put(C.REPO / "scripts" / f, "/workspace/scripts/")
    for f in (Path(__file__).parent / "remote").iterdir():
        if f.is_file():
            h.put(f, "/workspace/agentloop/")
    r = h.run("test -x /workspace/gx/gx && echo BUILT || echo NO", timeout=30)
    if "BUILT" not in r.stdout:
        commit = subprocess.run(["git", "-C", str(C.GX_SRC), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
        h.run(f"rm -f /workspace/setup.rc; nohup sh -c 'GX_COMMIT={commit} bash /workspace/scripts/setup_gx_vast.sh {arch} > /workspace/setup.log 2>&1;"
              f" echo $? > /workspace/setup.rc' > /dev/null 2>&1 < /dev/null &", timeout=60, check=True)
        t0, rc = time.time(), ""
        log.info("%s %s: building GX %s (arch %s)", label, info["iid"], commit[:10], arch)
        while time.time() - t0 < 1800:
            _check_cancel()
            rc = h.run("cat /workspace/setup.rc 2>/dev/null", timeout=30).stdout.strip()
            if rc:
                break
            time.sleep(20)
        if rc != "0" or "BUILT" not in h.run("test -x /workspace/gx/gx && echo BUILT", timeout=30).stdout:
            tail = h.run("tail -15 /workspace/setup.log", timeout=30).stdout
            raise VastError(f"GX build failed (rc={rc}): {tail[-800:]}")
        log.info("%s %s: GX built in %.0f s", label, info["iid"], time.time() - t0)
    _smoke(h, info["iid"], label)
    gx_commit = h.run("git -C /workspace/gx log -1 --format=%h", timeout=30).stdout.strip()
    hosts = load_hosts()
    hosts["gx"].update({"ip": h.ip, "port": h.port, "gpu_name": h.gpu_name, "dph": h.dph or info["dph"], "state": "ready",
                        "arch": arch, "gx_commit": gx_commit})
    _save_hosts(hosts)
    return h


# smoke start (40 s of the Cyclone benchmark): rc 124 = still running = GX started fine. A host where GX cannot start
# (seen: ncclCommInitRank error at src/grids.cu:174 on one 3090 host) is blacklisted and the caller retries elsewhere.
# No `&&` chain before the GX call: on 2026-12-06 the old chain returned empty stdout ("RC=?") and the cause (ssh drop or a
# failed cp) could not be told apart. Now a missing input prints NO_INPUT, and a missing RC line is retried once with the ssh
# returncode + stderr kept for the error.
SMOKE_CMD = ("mkdir -p /workspace/smoke; cd /workspace/smoke || { echo NO_DIR; exit 3; }; rm -f *.nc; "
             "cp /workspace/gx/benchmarks/linear/ITG_cyclone/itg_miller_adiabatic_electrons.in smoke.in || { echo NO_INPUT; exit 4; }; "
             "(timeout 40 /workspace/gx/gx smoke.in > smoke.log 2>&1; echo RC=$?); grep -iE 'error|nccl' smoke.log | head -3")


def _smoke(h: Host, iid: int, label: str) -> None:
    out, diag = "", ""
    for attempt in (1, 2):
        _check_cancel()
        try:
            sm = h.run(SMOKE_CMD, timeout=150)
            out, diag = sm.stdout, f"ssh rc={sm.returncode} stderr '{sm.stderr.strip()[-300:]}'"
        except subprocess.TimeoutExpired:
            out, diag = "", "ssh timeout after 150 s"
        if "RC=" in out or "NO_INPUT" in out or "NO_DIR" in out:
            break
        log.warning("%s %s: GX smoke attempt %d gave no RC line (%s)%s", label, iid, attempt, diag,
                    "; retrying" if attempt == 1 else "")
        if attempt == 1:
            time.sleep(20)
    rc_line = next((l for l in out.splitlines() if l.startswith("RC=")), "RC=?")
    log.info("%s %s: GX smoke %s (%s)", label, iid, rc_line, diag)
    if "NO_INPUT" in out or "NO_DIR" in out:   # our setup's fault, not the host's: no blacklist
        raise VastError(f"GX smoke could not start: {out.strip()[-200:]} (benchmark input missing in /workspace/gx?)")
    if rc_line not in ("RC=124", "RC=0") or "error" in out.lower().split("rc=", 1)[-1]:
        d = next((x for x in list_instances() if int(x["id"]) == iid), {})
        if d.get("machine_id") is not None:
            BAD_MACHINES.add(d["machine_id"])
        raise VastError(f"GX smoke start failed on machine {d.get('machine_id')} ({rc_line}; {diag}): {out[-400:]}")


# ------------------------------------------------------------------------------------------------ reranker pod
def provision_reranker() -> str:
    """Qwen3-Reranker-4B behind rmsearch (SEIMEI_plasma/scripts/vast_remote.sh reranker). Returns the /rmsearch URL."""
    existing = [d for d in ours() if d.get("label") == C.RERANKER_LABEL]
    if existing:
        info = {"iid": int(existing[0]["id"]), "gpu_name": existing[0].get("gpu_name"), "dph": float(existing[0].get("dph_total") or 0)}
    else:
        info = create("reranker", C.RERANKER_LABEL, C.RERANKER_IMAGE, C.RERANKER_DISK_GB, C.RERANKER_MAX_DPH, env="-p 8000:8000",
                      cuda=12.8)
    hosts = load_hosts()
    hosts["reranker"] = {**info, "label": C.RERANKER_LABEL, "created": time.time(), "state": "booting"}
    _save_hosts(hosts)
    h = wait_ready(info["iid"], C.RERANKER_LABEL)
    if "REMOTE_OK" not in h.run("cat /workspace/boot.ok 2>/dev/null", timeout=30).stdout:
        # ship seimei/ + scripts/ + setup.py only (no exp*, notes, .env*): same rule as SEIMEI_plasma/scripts/vast_up.sh
        with tempfile.TemporaryDirectory() as td:
            tgz = Path(td) / "s.tgz"
            with tarfile.open(tgz, "w:gz") as tar:
                for name in ("seimei", "scripts", "setup.py", "requirements.txt", "requirements_developer.txt", "README.md"):
                    p = C.SEIMEI_DIR / name
                    if p.exists():
                        tar.add(p, arcname=name, filter=lambda ti: None if ("__pycache__" in ti.name or "/.env" in ti.name
                                                                             or ti.name.endswith(".egg-info")) else ti)
            h.put(tgz, "/workspace/s.tgz")
        h.run("mkdir -p /workspace/SEIMEI_ && tar xzf /workspace/s.tgz -C /workspace/SEIMEI_ && : > /workspace/.env.keys && "
              "chmod 600 /workspace/.env.keys && rm -f /workspace/boot.rc; cd /workspace/SEIMEI_; "   # ';' before nohup: only nohup is backgrounded
              "nohup sh -c 'bash scripts/vast_remote.sh reranker > /workspace/boot.log 2>&1; echo $? > /workspace/boot.rc' "
              "> /dev/null 2>&1 < /dev/null &", timeout=120, check=True)
        t0, rc = time.time(), ""
        while time.time() - t0 < 2400:
            _check_cancel()
            rc = h.run("cat /workspace/boot.rc 2>/dev/null", timeout=30).stdout.strip()
            if rc:
                break
            time.sleep(30)
        if rc != "0":
            # vast_remote.sh's wait loops (vLLM 10 min, rmsearch 60 s) fall through silently, so a slow host fails at the
            # final smoke curl with an empty body (2026-12-05: JSONDecodeError). Give the servers up to 10 more min.
            smoke = ("curl -sf -m 60 localhost:8000/rmsearch -H 'Content-Type: application/json' -d '{\"queries\":[\"q\"],"
                     "\"keys\":[\"a\",\"b\"],\"k\":2}' | python3 -c 'import json,sys; json.load(sys.stdin)[\"output\"]; print(\"SMOKE_OK\")'")
            t1 = time.time()
            while time.time() - t1 < 600:
                _check_cancel()
                if "SMOKE_OK" in h.run(smoke, timeout=90).stdout:
                    log.info("reranker answered %.0f s after its boot script gave up (rc=%s)", time.time() - t1, rc)
                    rc = "0"
                    break
                time.sleep(30)
        if rc != "0":
            tail = h.run("tail -6 /workspace/boot.log; echo '--- vllm'; tail -8 /workspace/server-vllm-reranker.log; "
                         "echo '--- rmsearch'; tail -8 /workspace/server-rmsearch.log; nvidia-smi --query-gpu=memory.used,memory.total "
                         "--format=csv,noheader", timeout=30).stdout
            raise VastError(f"reranker boot failed (rc={rc}): {tail[-1500:]}")
        h.run("echo REMOTE_OK > /workspace/boot.ok", timeout=30)
    d = next(x for x in list_instances() if int(x["id"]) == info["iid"])
    hp = host_port(d, 8000)
    if not hp:
        raise VastError("reranker pod has no mapped 8000/tcp")
    url = f"http://{h.ip}:{hp}/rmsearch"
    hosts = load_hosts()
    hosts["reranker"].update({"ip": h.ip, "port": h.port, "url": url, "dph": h.dph or info["dph"], "state": "ready"})
    _save_hosts(hosts)
    return url


def teardown(keys=("gx", "reranker")) -> List[int]:
    """Destroy this system's instances (by the saved ids and by label). Returns destroyed ids."""
    hosts = load_hosts()
    done: List[int] = []
    for k in keys:
        if k in hosts and hosts[k].get("iid"):
            try:
                destroy(int(hosts[k]["iid"]))
                done.append(int(hosts[k]["iid"]))
            except VastError as e:
                log.warning("destroy %s: %s", k, e)
            hosts.pop(k, None)
    _save_hosts(hosts)
    want = {"gx": f"{C.LABEL_PREFIX}-gx-", "reranker": C.RERANKER_LABEL}
    for d in ours():
        if any(str(d.get("label", "")).startswith(want[k]) for k in keys) and int(d["id"]) not in done:
            try:
                destroy(int(d["id"]))
                done.append(int(d["id"]))
            except VastError as e:
                log.warning("destroy %s: %s", d["id"], e)
    return done


def host_from_saved(key: str) -> Optional[Host]:
    h = load_hosts().get(key)
    if not h or h.get("state") != "ready":
        return None
    return Host(int(h["iid"]), h["ip"], int(h["port"]), h.get("gpu_name", ""), float(h.get("dph") or 0), h.get("label", ""))
