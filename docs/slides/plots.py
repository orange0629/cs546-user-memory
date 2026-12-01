"""Figures for the deck (matplotlib). Run from docs/slides: python plots.py"""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
for f in font_manager.findSystemFonts(): 
    if "Carlito" in f: font_manager.fontManager.addfont(f)
plt.rcParams.update({"font.family": "Carlito", "font.size": 15, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#B8C4CB", "axes.labelcolor": "#1E2A33", "xtick.color": "#1E2A33", "ytick.color": "#1E2A33"})
INK, TEAL, CORAL, AMBER, MUTED = "#13293D", "#1B998B", "#E4572E", "#F3A712", "#5B6770"
A = "../../analysis/"

# 1. keep rate by kind of memory: dot plot, size = number of memories
X = pd.read_csv(A + "joined.csv")
names = {"value/trait": "Traits / values", "preference/interest": "Preferences", "other": "Other",
         "identity/expertise": "Identity / expertise", "about_other": "About someone else", "activity/task": "Concrete activity"}
g = X[X.type != "other"].groupby("type").keep.agg(["mean", "size"]).sort_values("mean")
fig, ax = plt.subplots(figsize=(6.6, 4.3), dpi=200)
cols = [CORAL if m < 0.43 else (TEAL if m > 0.6 else MUTED) for m in g["mean"]]
y = np.arange(len(g))
ax.hlines(y, 0, g["mean"], color="#D5DEE3", lw=2, zorder=1)
ax.scatter(g["mean"], y, s=g["size"] * 9, c=cols, zorder=2, edgecolor="white", lw=1.5)
for yi, (m, n) in zip(y, g.values): ax.text(m + 0.045, yi, f"{m:.0%}", va="center", fontsize=15, fontweight="bold", bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
ax.axvline(X.keep.mean(), color=INK, ls="--", lw=1.2, zorder=0); ax.text(X.keep.mean() + 0.01, len(g) - 0.45, f"all: {X.keep.mean():.0%}", color=INK, fontsize=14)
ax.set_yticks(y, [f"{names[t]} ({int(n)})" for t, n in zip(g.index, g["size"])]); ax.set_xlim(0, 1.05); ax.set_xlabel("share of memories people kept")
ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0)); ax.set_ylim(-0.6, len(g) - 0.2)
plt.tight_layout(); plt.savefig("fig_keep_by_kind.png", transparent=False, facecolor="white"); plt.close()

# 2. agreement dot plot
pairs = [("Person – person", [0.63], TEAL), ("Gemma – person", [0.35, 0.39], MUTED), ("Qwen – person", [0.22, 0.28], MUTED), ("Gemma – Qwen", [0.45], AMBER)]
fig, ax = plt.subplots(figsize=(5.6, 4.3), dpi=200)
for i, (lab, vals, c) in enumerate(pairs[::-1]):
    ax.hlines(i, min(vals), max(vals), color=c, lw=3, alpha=0.5)
    ax.scatter(vals, [i] * len(vals), s=160, color=c, zorder=3, edgecolor="white", lw=1.5)
    ax.text(max(vals) + 0.035, i, " / ".join(f"{v:.2f}" for v in vals), va="center", fontsize=15, fontweight="bold")
ax.set_yticks(range(len(pairs)), [p[0] for p in pairs[::-1]]); ax.set_xlim(0, 0.8); ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8]); ax.set_xlabel("agreement on keep vs drop (Krippendorff α)")
ax.set_ylim(-0.6, len(pairs) - 0.4)
plt.tight_layout(); plt.savefig("fig_agreement.png", facecolor="white"); plt.close()

# 3. per-request scatter: memory vs full history
P = pd.read_csv(A + "rq6/results_per_probe.csv")
rng = np.random.default_rng(0)
jx = P["mem"] + rng.uniform(-0.025, 0.025, len(P)); jy = P["hist_mean"] + rng.uniform(-0.025, 0.025, len(P))
fig, ax = plt.subplots(figsize=(5.6, 4.6), dpi=200)
ax.fill_between([0, 1], [0, 1], [1, 1], color=CORAL, alpha=0.07)
ax.plot([0, 1], [0, 1], color="#B8C4CB", lw=1.5, ls="--")
hard = P["robust_hard"].astype(bool)
ax.scatter(jx[~hard], jy[~hard], s=55, color=MUTED, alpha=0.55, edgecolor="white", lw=0.8, label="other requests")
ax.scatter(jx[hard], jy[hard], s=75, color=CORAL, edgecolor="white", lw=0.8, label="fails from memory in every setting")
above = (P["hist_mean"] > P["mem"]).mean(); below = (P["hist_mean"] < P["mem"]).mean()
ax.text(0.03, 0.93, f"memory loses the detail\n{above:.0%} of requests", color=CORAL, fontsize=14, va="top", fontweight="bold")
ax.text(0.97, 0.06, f"memory helps\n{below:.0%}", color=MUTED, fontsize=13, ha="right")
ax.set_xlabel("correct from memory only"); ax.set_ylabel("correct with full history")
for a in (ax.xaxis, ax.yaxis): a.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
ax.set_xlim(-0.05, 1.05); ax.set_ylim(-0.05, 1.05); ax.legend(loc="lower right", bbox_to_anchor=(1.0, 0.18), fontsize=12, frameon=False)
plt.tight_layout(); plt.savefig("fig_memory_vs_history.png", facecolor="white"); plt.close()
print("above", round(above, 2), "below", round(below, 2), "hard", hard.sum())
