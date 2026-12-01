"""Summarize GX linear runs. gamma(ky) is a log-fit of Phi2_kyt over the last 30% of output times
(robust); omega(ky) is the average of GX's omega diagnostic over the same window. The omega_kxkyt
growth-rate output is NOT used for gamma: for stable cases it returns noise (e.g. 0.09 at R/LT=2.2).
A case is marked stable when total Phi2 does not grow over that window.
Usage: python analyze_linear.py <run_dir_glob> [--plot out.png] [--json out.json]
Each run dir must contain one *.out.nc. tprim is parsed from the dir name tprim_<v> if present.
"""
import argparse, glob, json, os, re
import numpy as np
from netCDF4 import Dataset

ap = argparse.ArgumentParser()
ap.add_argument("pattern"); ap.add_argument("--plot"); ap.add_argument("--json")
ap.add_argument("--rmaj", type=float, default=2.77778, help="R/a, to report R/L_T")
a = ap.parse_args()

rows = []
for d in sorted(glob.glob(a.pattern)):
    nc = [f for f in glob.glob(os.path.join(d, "*.out.nc")) if "correct" not in f]
    if not nc:
        print("skip (no out.nc):", d); continue
    ds = Dataset(nc[0])
    t = ds["Grids"]["time"][:]; ky = np.array(ds["Grids"]["ky"][1:])
    om = np.array(ds["Diagnostics"]["omega_kxkyt"][:, 1:, 0, :])
    w = slice(int(0.7 * len(t)), None)
    m = re.search(r"tprim_([0-9.]+)", d)
    tp = float(m.group(1)) if m else None
    i1, i2 = int(0.7 * len(t)), len(t) - 1
    pky = np.array(ds["Diagnostics"]["Phi2_kyt"][:])[:, 1:]
    gam = 0.5 * np.log(pky[i2] / pky[i1]) / (t[i2] - t[i1]); omg = om[w, :, 0].mean(0)
    p = np.array(ds["Diagnostics"]["Phi2_t"][:])
    g_tot = float(0.5 * np.log(p[i2] / p[i1]) / (t[i2] - t[i1]))
    stable = g_tot < 0.005
    i = int(np.argmax(gam))
    rows.append(dict(dir=d, tprim=tp, R_LT=None if tp is None else round(tp * a.rmaj, 3),
                     ky=ky.tolist(), gamma=gam.tolist(), omega=omg.tolist(),
                     gamma_max=0.0 if stable else float(gam[i]), ky_at_max=None if stable else float(ky[i]),
                     gamma_total_phi2=g_tot, stable=bool(stable), t_end=float(t[-1])))
rows.sort(key=lambda r: (r["tprim"] is None, r["tprim"]))
print(f"{'tprim':>6} {'R/LT':>6} {'gamma_max':>10} {'ky_max':>7} {'omega@max':>10}  gamma(Phi2 total)")
for r in rows:
    if r["stable"]:
        print(f"{r['tprim']!s:>6} {r['R_LT']!s:>6} {'stable':>10} {'-':>7} {'-':>10}  {r['gamma_total_phi2']:+.4f}"); continue
    i = r["ky"].index(r["ky_at_max"])
    print(f"{r['tprim']!s:>6} {r['R_LT']!s:>6} {r['gamma_max']:>10.5f} {r['ky_at_max']:>7.3f} {r['omega'][i]:>10.5f}  {r['gamma_total_phi2']:+.4f}")
if a.json:
    json.dump(rows, open(a.json, "w"), indent=1)
if a.plot:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.2))
    for r in rows:
        lab = f"R/LT={r['R_LT']}" if r["R_LT"] else os.path.basename(r["dir"])
        if r["stable"]:
            lab += " (stable)"
        ax[0].plot(r["ky"], r["gamma"], "o-", ms=3, label=lab)
        if not r["stable"]:
            ax[1].plot(r["ky"], r["omega"], "o-", ms=3, label=lab)
    ax[0].set_xlabel(r"$k_y\rho_i$"); ax[0].set_ylabel(r"$\gamma\,a/v_{ti}$"); ax[0].axhline(0, c="k", lw=.5)
    ax[1].set_xlabel(r"$k_y\rho_i$"); ax[1].set_ylabel(r"$\omega\,a/v_{ti}$"); ax[0].legend(fontsize=7)
    xs = [r["R_LT"] for r in rows if r["R_LT"]]; ys = [r["gamma_max"] for r in rows if r["R_LT"]]
    ax[2].plot(xs, ys, "s-"); ax[2].axhline(0, c="k", lw=.5)
    ax[2].set_xlabel(r"$R/L_{T_i}$"); ax[2].set_ylabel(r"max$_{k_y}\,\gamma\,a/v_{ti}$")
    ax[2].set_title("Cyclone base case, adiabatic e$^-$")
    fig.tight_layout(); fig.savefig(a.plot, dpi=130); print("wrote", a.plot)
