"""Nonlinear GX run summary: ion heat flux Q_i/Q_GB vs time, saturated average, and ky spectra.
Usage: python analyze_nonlinear.py run.out.nc [--tavg 200] [--plot out.png] [--json out.json]
"""
import argparse, json
import numpy as np
from netCDF4 import Dataset

ap = argparse.ArgumentParser()
ap.add_argument("nc"); ap.add_argument("--tavg", type=float, default=200.0, help="average over t >= tavg")
ap.add_argument("--plot"); ap.add_argument("--json")
a = ap.parse_args()
d = Dataset(a.nc); D = d["Diagnostics"]
t = np.array(d["Grids"]["time"][:]); ky = np.array(d["Grids"]["ky"][:])
q = np.array(D["HeatFlux_st"][:, 0])
m = t >= a.tavg
# block-average error bar (5 blocks) is more honest than std for a correlated signal
blocks = np.array_split(q[m], 5)
qavg = float(q[m].mean()); qerr = float(np.std([b.mean() for b in blocks]) / np.sqrt(len(blocks)))
out = dict(file=a.nc, t_end=float(t[-1]), tavg_from=a.tavg, n_samples=int(m.sum()),
           Q_i_avg=qavg, Q_i_std=float(q[m].std()), Q_i_blockerr=qerr)
qky = np.array(D["HeatFlux_kyst"][:, 0, :]) if "HeatFlux_kyst" in D.variables else None
p2ky = np.array(D["Phi2_kyt"][:]) if "Phi2_kyt" in D.variables else None
if qky is not None:
    out["Q_ky_avg"] = qky[m].mean(0).tolist(); out["ky"] = ky.tolist()
    out["ky_peak_Q"] = float(ky[int(np.argmax(qky[m].mean(0)))])
print(json.dumps({k: v for k, v in out.items() if not isinstance(v, list)}, indent=1))
if a.json: json.dump(out, open(a.json, "w"), indent=1)
if a.plot:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.2))
    ax[0].plot(t, q, lw=.8); ax[0].axvspan(a.tavg, t[-1], color="C1", alpha=.12)
    ax[0].axhline(qavg, c="C1", ls="--", label=f"<Q_i> = {qavg:.2f} ± {qerr:.2f} (t≥{a.tavg:g})")
    ax[0].set_xlabel(r"$t\,v_{ti}/a$"); ax[0].set_ylabel(r"$Q_i/Q_{GB}$"); ax[0].legend(fontsize=8)
    if qky is not None:
        ax[1].plot(ky[1:], qky[m].mean(0)[1:], "o-", ms=3); ax[1].set_xlabel(r"$k_y\rho_i$"); ax[1].set_ylabel(r"$\langle Q_i(k_y)\rangle$")
    if p2ky is not None:
        ax[2].loglog(ky[1:], p2ky[m].mean(0)[1:], "o-", ms=3); ax[2].set_xlabel(r"$k_y\rho_i$"); ax[2].set_ylabel(r"$\langle|\Phi|^2(k_y)\rangle$")
    ax[1].set_title("Nonlinear Cyclone base case (GX, adiabatic e$^-$)")
    fig.tight_layout(); fig.savefig(a.plot, dpi=130); print("wrote", a.plot)
