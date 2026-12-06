"""Watchdog (cron, every 10 min): the safety net if the orchestrator dies or overspends.

Destroys kentarrito-gx-agent-* Vast instances (config.LABEL_PREFIX; never others) when
  * the orchestrator heartbeat is older than HEARTBEAT_STALE_MIN minutes (crash, kill, reboot), or
  * today's spend (closed ledger entries + live GX instances' dph x uptime) reached the daily cap, or
  * there are more GX instances / GPUs than the policy allows (extras only).
Install: python -m agentloop.watchdog --install   (adds one crontab line; --uninstall removes it)
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time

from . import config as C
from . import vast as V
from .ledger import Ledger

TAG = "# gx-agentloop-watchdog"


def check() -> str:
    try:
        mine = V.ours()
    except Exception as e:
        return f"vast list failed: {e}"
    if not mine:
        return "no gx-agent instances"
    hb = 0.0
    try:
        hb = float(C.HEARTBEAT.read_text())
    except Exception:
        pass
    stale = (time.time() - hb) / 60 > C.HEARTBEAT_STALE_MIN
    led = Ledger(C.Paths())
    closed = sum(e["usd"] for e in led.entries() if e["kind"] in Ledger.COUNTED)
    live = sum(float(d.get("dph_total") or 0) * (time.time() - float(d.get("start_date") or time.time())) / 3600
               for d in mine if d.get("label") != C.RERANKER_LABEL)
    over = closed + live >= led.cap
    kill = []
    if stale or over:
        kill = mine
    else:
        gx = sorted([d for d in mine if d.get("label") != C.RERANKER_LABEL], key=lambda d: d.get("start_date") or 0)
        kill = [d for d in gx if int(d.get("num_gpus") or 1) > C.MAX_GPUS_PER_INSTANCE] + gx[C.MAX_GX_INSTANCES:]
    for d in kill:
        try:
            V.destroy(int(d["id"]))
        except Exception as e:
            print("destroy failed", d.get("label"), e, file=sys.stderr)
    if kill:
        why = "heartbeat stale" if stale else ("daily cap reached" if over else "GPU policy")
        subprocess.run(["bash", str(C.NOTIFY), "send", "gx-agent watchdog",
                        f"destroyed {len(kill)} instance(s): {why}"], capture_output=True, timeout=60)
        return f"destroyed {[d.get('label') for d in kill]} ({why})"
    return f"ok: {len(mine)} instance(s), spent {closed + live:.2f}/{led.cap}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--install", action="store_true")
    ap.add_argument("--uninstall", action="store_true")
    a = ap.parse_args()
    if a.install or a.uninstall:
        cur = subprocess.run(["crontab", "-l"], capture_output=True, text=True).stdout
        lines = [l for l in cur.splitlines() if TAG not in l]
        if a.install:
            py = sys.executable
            lines.append(f"*/10 * * * * cd {C.REPO} && {py} -m agentloop.watchdog >> {C.STATE}/watchdog.log 2>&1 {TAG}")
        subprocess.run(["crontab", "-"], input="\n".join(lines) + "\n", text=True, check=True)
        print("crontab updated")
        return
    print(time.strftime("%Y-%m-%d %H:%M:%S"), check())


if __name__ == "__main__":
    main()
