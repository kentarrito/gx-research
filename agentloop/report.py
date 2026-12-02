"""Summarize tracked agent runs: python -m agentloop.report [YYYY-MM-DD ...]  (default: all days)."""
from __future__ import annotations

import json
import sys
from collections import defaultdict

from . import config as C


def load(days):
    recs = []
    dirs = [C.RESULTS_DIR / d for d in days] if days else sorted(p for p in C.RESULTS_DIR.glob("20*") if p.is_dir())
    for d in dirs:
        f = d / "agent_runs.jsonl"
        if f.exists():
            recs += [json.loads(l) for l in f.read_text().splitlines() if l.strip()]
    return recs


def main() -> None:
    recs = load(sys.argv[1:])
    if not recs:
        print("no agent runs")
        return
    by = defaultdict(list)
    for r in recs:
        by[r["role"]].append(r)
    print(f"{'role':10} {'runs':>4} {'ok':>3} {'mean s':>7} {'steps':>6} {'in tok':>9} {'out tok':>8} {'USD':>7} "
          f"{'tool err':>8} {'notes in':>8} {'written':>7}")
    tot = 0.0
    for role in C.ROLES:
        rs = by.get(role, [])
        if not rs:
            continue
        usd = sum(r["usd_total"] for r in rs)
        tot += usd
        ok = sum(1 for r in rs if r.get("output_kinds") or r.get("jobs_submitted"))
        print(f"{role:10} {len(rs):>4} {ok:>3} {sum(r['duration_s'] for r in rs) / len(rs):>7.0f} "
              f"{sum(r['n_steps'] for r in rs) / len(rs):>6.1f} {sum(r['input_tokens'] for r in rs):>9} "
              f"{sum(r['output_tokens'] for r in rs):>8} {usd:>7.4f} {sum(r['tool_errors'] for r in rs):>8} "
              f"{sum(len(r['notes_inserted']) for r in rs):>8} {sum(len(r['notes_written']) for r in rs):>7}")
    print(f"agent total (LLM + reranker + web): {tot:.4f} USD; GPU cost: see day_summary.json")


if __name__ == "__main__":
    main()
