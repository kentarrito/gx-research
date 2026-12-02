"""Deterministic verifier for GX jobs (runs ON the GX instance; no LLM). Prints one JSON object.

usage: python3 verify_gx.py <exp_dir>        (exp_dir/<job>/ with job.in, run.log, exit_code, started, done, *.out.nc)

Per job: status ok | failed | killed | cancelled | running | queued, and checks:
  out_nc        a *.out.nc exists (GX exits 0 without output when geometry fails: gotcha #1)
  finite        no NaN/inf in Phi2_t (and HeatFlux_st if present)
  log_errors    lines in run.log containing error / nan / not found
  linear        (no HeatFlux in output) total Phi2 trend over the last 30 % of times: growing / decaying, with
                the robust gamma(ky) from Phi2_kyt (gotcha #2: omega_kxkyt is noise for stable modes)
  nonlinear     (HeatFlux_st present) Q time average over the second half, block-averaged sigma (5 blocks),
                saturation test |mean(3rd quarter) - mean(4th quarter)| < 2 sigma_block
  gpu_s         wall time between started and done
"""
import glob
import json
import math
import os
import re
import sys

try:
    import numpy as np
    from netCDF4 import Dataset
except Exception as e:  # pragma: no cover
    print(json.dumps({"error": f"import: {e}"}))
    sys.exit(0)


def rd(p):
    try:
        return open(p).read().strip()
    except Exception:
        return None


def var(ds, group, name):
    try:
        return np.array(ds[group][name][:])
    except Exception:
        return None


def check_job(d):
    r = {"job": os.path.basename(d), "checks": {}, "problems": []}
    ec, st, dn, q = rd(f"{d}/exit_code"), rd(f"{d}/started"), rd(f"{d}/done"), rd(f"{d}/queued")
    if dn is None:
        r["status"] = "running" if st else ("queued" if q else "not_started")
        return r
    if ec == "cancelled":
        r["status"] = "cancelled"
        return r
    r["exit_code"] = int(ec) if ec and ec.lstrip("-").isdigit() else ec
    if st and dn:
        r["gpu_s"] = int(dn) - int(st)
    if r["exit_code"] in (124, 137, 130):
        r["problems"].append("killed by the time limit (2x the estimate)")
    log = rd(f"{d}/run.log") or ""
    errs = [l.strip()[:160] for l in log.splitlines() if re.search(r"error|nan\b|not found|cannot open|abort", l, re.I)]
    r["checks"]["log_errors"] = errs[:5]
    ncs = [f for f in glob.glob(f"{d}/*.out.nc")]
    r["checks"]["out_nc"] = bool(ncs)
    if not ncs:
        r["problems"].append("no *.out.nc (GX can exit 0 without output; see run.log)")
        r["status"] = "failed"
        return r
    try:
        ds = Dataset(ncs[0])
        t = var(ds, "Grids", "time")
        ky = var(ds, "Grids", "ky")
        p2 = var(ds, "Diagnostics", "Phi2_t")
        q = var(ds, "Diagnostics", "HeatFlux_st")
        r["n_times"] = int(len(t)) if t is not None else 0
        r["t_end"] = float(t[-1]) if t is not None and len(t) else None
        fin = all(x is None or np.all(np.isfinite(x)) for x in (p2, q))
        r["checks"]["finite"] = bool(fin)
        if not fin:
            r["problems"].append("NaN/inf in Phi2_t or HeatFlux_st")
        if t is None or len(t) < 8:
            r["problems"].append("fewer than 8 output times")
        elif q is not None and q.size:
            qt = q.reshape(len(t), -1)[:, 0] if q.ndim > 1 else q
            n = len(qt)
            h = qt[n // 2:]
            blocks = np.array_split(h, 5)
            bm = np.array([b.mean() for b in blocks if len(b)])
            bstd = float(bm.std(ddof=1)) if len(bm) > 1 else float("nan")
            sig = bstd / math.sqrt(len(bm)) if len(bm) > 1 else float("nan")
            q3, q4 = qt[n // 2: 3 * n // 4].mean(), qt[3 * n // 4:].mean()
            # each quarter ~2.5 blocks: sd of (q3 - q4) ~ bstd * sqrt(2 / 2.5)
            sat = bool(math.isfinite(bstd) and abs(q3 - q4) < 2 * max(bstd * math.sqrt(0.8), 1e-12))
            r["nonlinear"] = {"Q_mean_2nd_half": float(h.mean()), "Q_sigma_block": sig, "Q_3rd_quarter": float(q3),
                              "Q_4th_quarter": float(q4), "saturated": sat}
            if not sat:
                r["problems"].append("heat flux not saturated (3rd vs 4th quarter differ by > 2 sigma)")
        else:
            pky = var(ds, "Diagnostics", "Phi2_kyt")
            i1, i2 = int(0.7 * len(t)), len(t) - 1
            lin = {}
            if p2 is not None and p2[i1] > 0 and p2[i2] > 0 and t[i2] > t[i1]:
                g_tot = 0.5 * math.log(p2[i2] / p2[i1]) / (t[i2] - t[i1])
                lin["gamma_total"] = g_tot
                lin["trend"] = "growing" if g_tot > 0 else "decaying"
            if pky is not None and ky is not None and pky.ndim == 2:
                with np.errstate(divide="ignore", invalid="ignore"):
                    g = 0.5 * np.log(pky[i2] / pky[i1]) / (t[i2] - t[i1])
                g = [None if not np.isfinite(x) else float(x) for x in g]
                lin["ky"] = [float(x) for x in ky]
                lin["gamma_ky"] = g
                ok = [(k, x) for k, x in zip(lin["ky"], g) if x is not None and k > 0]
                if ok:
                    k, x = max(ok, key=lambda kv: kv[1])
                    lin["gamma_max"], lin["ky_at_max"] = x, k
            r["linear"] = lin
        ds.close()
    except Exception as e:
        r["problems"].append(f"could not read out.nc: {type(e).__name__}: {e}")
    r["status"] = "ok" if not r["problems"] else ("killed" if r.get("exit_code") in (124, 137, 130) else "failed")
    return r


def main():
    exp = sys.argv[1]
    jobs = sorted(d for d in glob.glob(f"{exp}/*") if os.path.isdir(d))
    res = [check_job(d) for d in jobs]
    out = {"exp_dir": exp, "n_jobs": len(res), "n_ok": sum(r.get("status") == "ok" for r in res),
           "gpu_s_total": sum(r.get("gpu_s", 0) for r in res), "jobs": res}
    print(json.dumps(out, default=float))


if __name__ == "__main__":
    main()
