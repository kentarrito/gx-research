"""Provisioning probe for the agent loop: rent one GX instance exactly like the daily run does (agentloop.vast.provision_gx:
wait_ready -> GX build -> 40 s smoke start), report how long each stage took, then destroy it. No agents, no LLM, no ledger
(about 0.05-0.15 USD of GPU, not booked against the daily cap). Holds .agentloop/day.lock so it never overlaps a real day,
and keeps the orchestrator heartbeat fresh so the watchdog does not kill the instance mid-boot.

usage: ~/.venv-gxagent/bin/python scripts/probe_gx_provision.py [--attempts 2]     # from the repo root; detach it (nohup)
"""
from __future__ import annotations

import argparse
import fcntl
import logging
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agentloop import config as C  # noqa: E402
from agentloop import vast as V  # noqa: E402
from agentloop.orchestrator import Heartbeat  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--attempts", type=int, default=2)
    a = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    log = logging.getLogger("probe")
    lock = open(C.STATE / "day.lock", "w")
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        log.error("an agent day is running (day.lock held); probe skipped")
        return 2
    hb = Heartbeat()
    hb.start()
    ok = False
    try:
        for i in range(1, a.attempts + 1):
            t0 = time.time()
            try:
                h = V.provision_gx("probe")
                log.info("PROBE OK attempt %d: %s %s ready + built + smoke in %.1f min (gx %s)", i, h.gpu_name, h.iid,
                         (time.time() - t0) / 60, V.load_hosts().get("gx", {}).get("gx_commit"))
                ok = True
                break
            except Exception as e:
                log.error("PROBE attempt %d failed after %.1f min: %s", i, (time.time() - t0) / 60, e)
                log.info("destroyed %s", V.teardown(("gx",)))
    finally:
        log.info("teardown: destroyed %s", V.teardown(("gx",)))
        hb.stop.set()
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
