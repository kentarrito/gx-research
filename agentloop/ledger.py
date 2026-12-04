"""Daily cost ledger (JST date) with reservations.

Spent today = closed entries (llm, reranker, web, gpu for destroyed instances) + live accrual of running GX instances
(dph_total x uptime). Before spending, a caller asks `can_spend(estimate)`, which also counts the reserved cost of queued
GPU jobs and a teardown margin. The ledger is append-only jsonl in the untracked state dir.
"""
from __future__ import annotations

import json
import threading
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from . import config as C

_LOCK = threading.Lock()


class BudgetExceeded(RuntimeError):
    pass


class Ledger:
    def __init__(self, paths: C.Paths, cap: float = C.DAILY_CAP_USD) -> None:
        self.paths = paths
        self.cap = cap
        self.file: Path = paths.ledger
        self.live: Dict[str, Dict[str, Any]] = {}       # instance key -> {dph, start (epoch), counted (bool)}
        self.reserved: Dict[str, float] = {}             # reservation id -> usd
        self.scope: Optional[Dict[str, Any]] = None      # per-problem sub-cap (user 2026-12-05: half the day's cap each)

    # ------------------------------------------------------------- entries
    def add(self, kind: str, usd: float, **meta: Any) -> None:
        rec = {"t": C.utc_now(), "kind": kind, "usd": round(float(usd), 6), **meta}
        with _LOCK, open(self.file, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    def entries(self) -> List[Dict[str, Any]]:
        if not self.file.exists():
            return []
        return [json.loads(l) for l in self.file.read_text(encoding="utf-8").splitlines() if l.strip()]

    # ------------------------------------------------------------- GPU instances
    def gpu_start(self, key: str, dph: float, start_epoch: Optional[float] = None, counted: bool = True) -> None:
        """counted=False: the instance bills, but by user rule not against the cap (the reranker pod)."""
        self.live[key] = {"dph": float(dph), "start": start_epoch or time.time(), "counted": counted}
        self.add("gpu_start", 0.0, instance=key, dph=dph, counted=counted)

    def gpu_stop(self, key: str) -> float:
        d = self.live.pop(key, None)
        if not d:
            return 0.0
        hours = (time.time() - d["start"]) / 3600
        usd = d["dph"] * hours
        self.add("gpu" if d["counted"] else "gpu_uncounted", usd, instance=key, hours=round(hours, 4), dph=d["dph"])
        return usd

    def live_usd(self, counted_only: bool = True) -> float:
        now = time.time()
        return sum(d["dph"] * (now - d["start"]) / 3600 for d in self.live.values() if d["counted"] or not counted_only)

    def live_dph(self) -> float:
        return sum(d["dph"] for d in self.live.values() if d["counted"])

    # ------------------------------------------------------------- totals
    COUNTED = ("llm", "reranker", "web", "gpu")

    def spent(self) -> float:
        closed = sum(e["usd"] for e in self.entries() if e["kind"] in self.COUNTED)
        return closed + self.live_usd()

    def by_kind(self) -> Dict[str, float]:
        out: Dict[str, float] = {}
        for e in self.entries():
            if e["usd"]:
                out[e["kind"]] = out.get(e["kind"], 0.0) + e["usd"]
        live = self.live_usd()
        if live:
            out["gpu_live"] = live
        return {k: round(v, 4) for k, v in out.items()}

    def committed(self) -> float:
        """Spent + reserved + the cost of tearing down what is running (10 min of the live dph)."""
        return self.spent() + sum(self.reserved.values()) + self.live_dph() * (10 / 60)

    def global_remaining(self) -> float:
        return self.cap - C.SAFETY_MARGIN_USD - self.committed()

    def remaining(self) -> float:
        """What may still be spent now: the day's cap, and inside a problem scope also that problem's share."""
        r = self.global_remaining()
        if self.scope:
            r = min(r, self.scope["limit"] - self.scope_spent() - sum(self.reserved.values()))
        return r

    # ------------------------------------------------------------- per-problem scope
    def set_scope(self, name: Optional[str], limit_usd: float = 0.0) -> None:
        """Spending from now on counts against `name`'s share (limit_usd) as well as the day's cap; None ends the scope."""
        self.scope = {"name": name, "limit": float(limit_usd), "base": self.spent()} if name else None
        if name:
            self.add("scope", 0.0, scope=name, limit=float(limit_usd))

    def scope_spent(self) -> float:
        return self.spent() - self.scope["base"] if self.scope else 0.0

    def can_spend(self, usd: float) -> bool:
        return usd <= self.remaining()

    def reserve(self, rid: str, usd: float) -> None:
        if not self.can_spend(usd):
            raise BudgetExceeded(f"reserve {usd:.3f} USD refused: remaining {self.remaining():.3f} of cap {self.cap}")
        self.reserved[rid] = usd

    def release(self, rid: str) -> None:
        self.reserved.pop(rid, None)

    def summary(self) -> Dict[str, Any]:
        return {"date_jst": self.paths.date, "cap_usd": self.cap, "spent_usd": round(self.spent(), 4),
                "reserved_usd": round(sum(self.reserved.values()), 4), "by_kind": self.by_kind()}
