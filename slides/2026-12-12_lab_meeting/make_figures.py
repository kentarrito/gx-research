"""Figures for the 2026-12-12 lab-meeting deck (GX agent loop, Dec 1-12).

usage: ~/.venv-gxagent/bin/python slides/2026-12-12_lab_meeting/make_figures.py      (from ~/gx-research)

Reads the experiment registry (results/agent_loop/) and the hand-run summaries (results/*.json). Numbers that only exist
in a verdict text are typed in below with the experiment id they come from (the raw *.out.nc files are not kept).
Writes PNGs (2x their slide size) to figures/.
"""
import glob
import json
import os
from collections import Counter, defaultdict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figures")
REG = os.path.join(REPO, "results", "agent_loop")
os.makedirs(OUT, exist_ok=True)
CUTOFF = "12-12"   # data cut-off of this talk (MM-DD, JST); later agent days are left out

INK, SOFT, GRID, BG = "#222222", "#666666", "#E6E6E6", "#FFFFFF"   # KyotoAI slide format (white)
BLUE, ORANGE, TEAL, GREY = "#4181B8", "#FF741F", "#9CC3E6", "#9A9B9A"
plt.rcParams.update({
    "font.family": ["IPAexGothic", "DejaVu Sans"], "font.size": 15, "axes.edgecolor": SOFT, "axes.labelcolor": INK,
    "xtick.color": SOFT, "ytick.color": SOFT, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False, "figure.facecolor": BG, "axes.facecolor": BG,
    "savefig.facecolor": BG, "legend.frameon": False, "axes.titlesize": 16, "axes.titlecolor": INK,
    "axes.titleweight": "bold", "axes.titlelocation": "left",
})


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("wrote", name)


def exp(eid):
    with open(os.path.join(REG, "experiments", f"{eid}.json")) as f:
        return json.load(f)


# ------------------------------------------------------------------ 1. validation (hand runs, 2026-12-01)
def fig_validation():
    scan = json.load(open(os.path.join(REPO, "results", "tprim_scan_summary.json")))
    nl = json.load(open(os.path.join(REPO, "results", "nl_summary.json")))
    fig, ax = plt.subplots(1, 3, figsize=(16, 4.8), gridspec_kw={"wspace": 0.32})
    cols = {1.6: GREY, 2.0: TEAL, 2.49: BLUE, 3.0: ORANGE}
    for c in scan:
        if c["tprim"] in cols:
            g = np.array([np.nan if x is None else x for x in c["gamma"]], float)
            ax[0].plot(c["ky"], g, "o-", ms=4, color=cols[c["tprim"]], label=f"R/L_T = {c['R_LT']:.1f}")
    ax[0].set(xlabel=r"$k_y\rho_i$", ylabel=r"$\gamma\ (v_{ti}/a)$", title="(a) 線形 ITG γ(ky)", ylim=(-0.01, 0.22))
    ax[0].legend(fontsize=12)
    r = [c["R_LT"] for c in scan]
    gm = [0 if c["stable"] else c["gamma_max"] for c in scan]
    ax[1].plot(r, gm, "o-", color=BLUE)
    ax[1].axvspan(3.33, 4.44, color=ORANGE, alpha=0.15, lw=0)
    ax[1].text(3.4, 0.17, "臨界勾配\n3.3–4.4", color=ORANGE, fontsize=13)
    ax[1].set(xlabel=r"$R/L_T$", ylabel=r"$\gamma_{max}$", title="(b) 駆動スキャン")
    ax[2].plot(nl["ky"], nl["Q_ky_avg"], "o-", ms=4, color=BLUE)
    ax[2].set(xlabel=r"$k_y\rho_i$", ylabel=r"$\langle Q_i(k_y)\rangle$", title="(c) 非線形 Q スペクトル")
    ax[2].text(0.33, 0.8, f"⟨Q_i⟩ = {nl['Q_i_avg']:.2f} Q_GB\n(t = 200–400)", fontsize=13, color=INK)
    save(fig, "validation_cbc.png")


# ------------------------------------------------------------------ 2. the loop in numbers
def outcome(e):
    v = (e.get("verdict") or {}).get("status") if isinstance(e.get("verdict"), dict) else None
    if v in ("supported", "refuted"):
        return v
    if v == "inconclusive":
        return "inconclusive"
    return "failed / no run"


def fig_ops():
    per_day = defaultdict(Counter)
    for f in sorted(glob.glob(os.path.join(REG, "experiments", "E*.json"))):
        e = json.load(open(f))
        per_day[e["date_jst"][5:]][outcome(e)] += 1
    cost = {}
    for f in sorted(glob.glob(os.path.join(REG, "2026-12-*", "day_summary.json"))):
        s = json.load(open(f))
        cost[s["date_jst"][5:]] = s.get("by_kind", {})
    days = sorted(d for d in set(per_day) | set(cost) if d <= CUTOFF)
    fig, ax = plt.subplots(1, 2, figsize=(16, 5.2), gridspec_kw={"wspace": 0.22})
    x = np.arange(len(days))
    bottom = np.zeros(len(days))
    for k, c in (("supported", BLUE), ("refuted", TEAL), ("inconclusive", GREY), ("failed / no run", ORANGE)):
        v = np.array([per_day[d][k] for d in days])
        ax[0].bar(x, v, bottom=bottom, color=c, label=k, width=0.7)
        bottom += v
    ax[0].set_xticks(x, days, rotation=45, fontsize=12)
    ax[0].set(ylabel="実験数 / 日", title="(a) 実験の判定（日別）", ylim=(0, 10.8))
    ax[0].legend(fontsize=12, loc="upper left", ncol=2)
    bottom = np.zeros(len(days))
    for k, c, lab in (("gpu", BLUE, "GX GPU"), ("llm", TEAL, "LLM (GLM-5.3 Flash)"), ("reranker", ORANGE, "リランカー (トークン計上)"),
                      ("web", GREY, "web 検索")):
        v = np.array([cost.get(d, {}).get(k, 0) for d in days])
        ax[1].bar(x, v, bottom=bottom, color=c, label=lab, width=0.7)
        bottom += v
    ax[1].axhline(5.0, color=INK, lw=1.2, ls="--")
    ax[1].text(len(days) - 0.5, 5.12, "日次キャップ 5 USD", ha="right", fontsize=12, color=INK)
    ax[1].set_xticks(x, days, rotation=45, fontsize=12)
    ax[1].set(ylabel="USD / 日", title="(b) コスト内訳（キャップに計上される分）", ylim=(0, 7.6))
    ax[1].legend(fontsize=12, loc="upper left", ncol=2)
    save(fig, "ops_outcomes_cost.png")


# ------------------------------------------------------------------ 3. BC linear (E20261203-03, W7-X, npol=10)
def fig_bc_linear():
    e = exp("E20261203-03")
    fig, ax = plt.subplots(figsize=(10, 5.6))
    style = {"linked": (INK, "o-", "linked (twist-and-shift)"), "periodic": (TEAL, "s--", "periodic"),
             "fix_aspect": (BLUE, "^:", "fix aspect"), "exact_periodic": (ORANGE, "D-", "exact periodic")}
    for j in e["verifier"]["jobs"]:
        name = j["job"].replace("w7x_lin_npol10_", "")
        ky = np.array(j["linear"]["ky"])
        g = np.array([np.nan if x is None else x for x in j["linear"]["gamma_ky"]], float)
        m = (ky >= 0.2) & (ky <= 2.0)
        c, ls, lab = style[name]
        ax.plot(ky[m], g[m], ls, color=c, ms=5, lw=2 if name == "exact_periodic" else 1.4, label=lab)
    ax.axvspan(0.3, 0.9, color=ORANGE, alpha=0.10, lw=0)
    ax.annotate("ky 0.3–0.5 で\nexact periodic だけ +17〜37 %", xy=(0.4, 0.071), xytext=(0.75, 0.035), fontsize=13,
                color=ORANGE, arrowprops=dict(arrowstyle="->", color=ORANGE))
    ax.set(xlabel=r"$k_y\rho_i$", ylabel=r"$\gamma\ (v_{ti}/a)$", ylim=(0, 0.27))
    ax.legend(fontsize=13, loc="lower right")
    save(fig, "bc_linear_w7x.png")


# ------------------------------------------------------------------ 4. BC nonlinear
def fig_bc_nonlinear():
    fig, ax = plt.subplots(1, 3, figsize=(18, 5.4), gridspec_kw={"wspace": 0.3, "width_ratios": [1, 1.15, 0.7]})
    # Miller shat=0.08, linked, full benchmark resolution, t=[360,600] block SEM.
    # np1: E20261206-02 (x0 not matched), np2/np3: E20261206-03, np4: E20261206-04; periodic np4: E20261207-01
    n = [1, 2, 3, 4]
    q = [5.739, 7.312, 8.769, 9.442]
    s = [0.076, 0.067, 0.118, 0.058]
    ax[0].errorbar(n, q, yerr=[2 * x for x in s], fmt="o-", color=INK, capsize=4, label="linked")
    ax[0].plot([1], [5.739], "o", mfc=BG, mec=INK, ms=9)
    ax[0].errorbar([4.08], [8.692], yerr=[2 * 0.031], fmt="s", color=TEAL, capsize=4, label="periodic (np4)")
    ax[0].set(xlabel="nperiod（チューブ長）", ylabel=r"$\langle Q_i\rangle / Q_{GB}$", xticks=n,
              title="(a) 低シア Miller (ŝ=0.08)", ylim=(4.5, 10.5))
    ax[0].text(1.1, 5.3, "np1 は x0 未統一", fontsize=12, color=SOFT)
    ax[0].legend(fontsize=13, loc="lower right")
    # W7-X VMEC, ny64/nx96, t=[800,1200], 10x40-t block SEM. ep np1: E20261209-01, fa: E20261209-01,
    # per: E20261210-01, cd: E20261210-02, ep np2: E20261210-03, ep np3: E20261212-01
    labs = ["exact\nperiodic", "fix\naspect", "periodic", "continuous\ndrifts"]
    vals = [7.353, 6.334, 6.460, 7.6545]
    errs = [0.073, 0.118, 0.121, 0.1068]
    cols = [ORANGE, BLUE, TEAL, GREY]
    xb = np.arange(4)
    ax[1].bar(xb, vals, yerr=[2 * x for x in errs], color=cols, capsize=4, width=0.62)
    for i, v in enumerate(vals):
        d = (v - vals[0]) / vals[0] * 100
        ax[1].text(i, v + 0.35, "基準" if i == 0 else f"{d:+.0f} %".replace("-", "−"), ha="center", fontsize=13, color=INK)
    ax[1].set_xticks(xb, labs, fontsize=13)
    ax[1].set(ylabel=r"$\langle Q_i\rangle / Q_{GB}$", ylim=(0, 9.2), title="(b) W7-X npol=1：BC 別")
    ax[2].errorbar([1, 2, 3], [7.353, 6.532, 7.290], yerr=[0.146, 0.223, 0.156], fmt="o-", color=ORANGE, capsize=4)
    ax[2].set(xticks=[1, 2, 3], xlabel="npol", ylim=(6.0, 7.8), title="(c) W7-X exact periodic：npol 依存")
    save(fig, "bc_nonlinear.png")


# ------------------------------------------------------------------ 5. NT linear (E20261206-05, E20261206-06)
def fig_nt_linear():
    fig, ax = plt.subplots(1, 2, figsize=(16, 5.2), gridspec_kw={"wspace": 0.28})
    tri = [-0.6, -0.4, -0.2, 0.0, 0.2, 0.4, 0.6]
    gm = [0.08434, 0.11322, 0.13352, 0.14312, 0.14496, 0.14208, 0.13734]
    ax[0].plot(tri, gm, "o-", color=INK)
    ax[0].plot([-0.4], [0.11322], "o", color=ORANGE, ms=10)
    ax[0].plot([0.0], [0.14312], "o", color=BLUE, ms=10)
    ax[0].set(xlabel="三角度 δ (tri)", ylabel=r"$\gamma_{max}\ (v_{ti}/a)$", title="(a) ŝ=0.8：δ<0 で γ が下がる")
    sh = [0.2, 0.5, 0.8, 1.2, 1.6]
    pt = [0.10832, 0.14359, 0.14312, 0.09405, 0.04264]
    nt = [0.07117, 0.13445, 0.11322, 0.05343, 0.03566]
    ax[1].plot(sh, pt, "o-", color=BLUE, label="PT (δ=0)")
    ax[1].plot(sh, nt, "D-", color=ORANGE, label="NT (δ=−0.4)")
    for x, a, b in zip(sh, pt, nt):
        ax[1].text(x, a + 0.008, f"−{(1 - b / a) * 100:.0f}%", ha="center", fontsize=12, color=SOFT)
    ax[1].set(xlabel="磁気シア ŝ", ylabel=r"$\gamma_{max}$", ylim=(0, 0.17), title="(b) シア依存：線形の低減は単調でない")
    ax[1].legend(fontsize=13, loc="lower left")
    save(fig, "nt_linear.png")


# ------------------------------------------------------------------ 6. NT nonlinear (the main result)
def fig_nt_nonlinear():
    # Q_i +- 2 SEM. 0.5: E20261210-05 (PT) / E20261210-06 (NT), window [1600,2000]
    # 0.8: E20261212-03 / E20261212-04, window [2000,3000)  (t=2000-2200 runs gave R 0.89-0.98, saturation gate failed)
    # 1.2: E20261208-06 (PT) / E20261210-05 (NT), [1600,2000]
    # 1.6: E20261210-08 (PT, [1600,2200)) / E20261211-02 (NT, [1800,2400); analyst only, not audited)
    sh = np.array([0.5, 0.8, 1.2, 1.6])
    pt, pte = np.array([7.119, 6.850, 5.044, 2.785]), np.array([0.580, 0.312, 0.145, 0.077])
    nt, nte = np.array([7.710, 5.853, 3.548, 2.048]), np.array([0.597, 0.266, 0.102, 0.058])
    R = nt / pt
    Re = R * np.sqrt((nte / nt) ** 2 + (pte / pt) ** 2)
    fig, ax = plt.subplots(1, 2, figsize=(16, 5.4), gridspec_kw={"wspace": 0.26})
    ax[0].errorbar(sh - 0.02, pt, yerr=pte, fmt="o-", color=BLUE, capsize=4, label="PT (δ=0)")
    ax[0].errorbar(sh + 0.02, nt, yerr=nte, fmt="D-", color=ORANGE, capsize=4, label="NT (δ=−0.4)")
    ax[0].set(xlabel="磁気シア ŝ", ylabel=r"$\langle Q_i\rangle / Q_{GB}$", xticks=sh, ylim=(0, 9),
              title="(a) 非線形熱流束（誤差 2σ）")
    ax[0].legend(fontsize=13)
    ax[1].axhline(1.0, color=SOFT, lw=1, ls="--")
    ax[1].errorbar(sh[:3], R[:3], yerr=Re[:3], fmt="o", color=INK, capsize=5, ms=9)
    ax[1].errorbar(sh[3:], R[3:], yerr=Re[3:], fmt="o", mfc=BG, mec=INK, color=INK, capsize=5, ms=9)
    for x, r, e_ in zip(sh, R, Re):
        ax[1].text(x + 0.05, r, f"{r:.2f}", fontsize=13, va="center", color=INK)
    ax[1].text(1.6, R[3] - 0.12, "監査前", ha="center", fontsize=12, color=SOFT)
    ax[1].set(xlabel="磁気シア ŝ", ylabel=r"$R = Q_{NT}/Q_{PT}$", xticks=sh, ylim=(0.5, 1.25),
              title="(b) 低減率：高シアで約 25–30 % 低下")
    save(fig, "nt_nonlinear.png")


if __name__ == "__main__":
    fig_validation()
    fig_ops()
    fig_bc_linear()
    fig_bc_nonlinear()
    fig_nt_linear()
    fig_nt_nonlinear()
