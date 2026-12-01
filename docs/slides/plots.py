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

# 1. keep rate by kind of memory: dot plot, size = number of memories, with a real example per kind
X = pd.read_csv(A + "joined.csv")
names = {"value/trait": "Traits / values", "preference/interest": "Preferences",
         "identity/expertise": "Identity / expertise", "about_other": "About someone else", "activity/task": "Concrete activity"}
ex = {"value/trait": "“is detail-oriented”", "preference/interest": "“enjoys R&B music”", "identity/expertise": "“is a skilled Python developer”",
      "about_other": "“girlfriend is passionate about traveling”", "activity/task": "“is working on a multi-threaded program”"}
g = X[X.type != "other"].groupby("type").keep.agg(["mean", "size"]).sort_values("mean")
fig, ax = plt.subplots(figsize=(7.4, 4.6), dpi=200)
fig.subplots_adjust(left=0.43, right=0.97, top=0.93, bottom=0.15)
cols = [CORAL if m < 0.43 else (TEAL if m > 0.6 else MUTED) for m in g["mean"]]
y = np.arange(len(g))
ax.hlines(y, 0, g["mean"], color="#D5DEE3", lw=2, zorder=1)
ax.scatter(g["mean"], y, s=g["size"] * 9, c=cols, zorder=2, edgecolor="white", lw=1.5)
for yi, (m, n) in zip(y, g.values): ax.text(m + 0.045, yi, f"{m:.0%}", va="center", fontsize=15, fontweight="bold", bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
ax.axvline(X.keep.mean(), color=INK, ls="--", lw=1.2, zorder=0); ax.text(X.keep.mean() + 0.01, len(g) - 0.45, f"all: {X.keep.mean():.0%}", color=INK, fontsize=14)
ax.set_yticks(y, [""] * len(y))
for yi, t, n in zip(y, g.index, g["size"]):
    ax.text(-0.03, yi + 0.04, f"{names[t]} ({int(n)})", transform=ax.get_yaxis_transform(), ha="right", va="bottom", fontsize=15)
    ax.text(-0.03, yi + 0.0, ex[t], transform=ax.get_yaxis_transform(), ha="right", va="top", fontsize=11.5, style="italic", color=MUTED)
ax.set_xlim(0, 1.05); ax.set_xlabel("share of memories humans kept")
ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0)); ax.set_ylim(-0.6, len(g) - 0.2)
plt.savefig("fig_keep_by_kind.png", facecolor="white"); plt.close()

# 2. agreement dot plot
pairs = [("Human – human", [0.63], TEAL), ("Gemma – human", [0.37], MUTED), ("Qwen – human", [0.25], MUTED), ("Gemma – Qwen", [0.45], AMBER)]
fig, ax = plt.subplots(figsize=(5.6, 4.3), dpi=200)
for i, (lab, vals, c) in enumerate(pairs[::-1]):
    ax.hlines(i, min(vals), max(vals), color=c, lw=3, alpha=0.5)
    ax.scatter(vals, [i] * len(vals), s=160, color=c, zorder=3, edgecolor="white", lw=1.5)
    ax.text(max(vals) + 0.035, i, " / ".join(f"{v:.2f}" for v in vals), va="center", fontsize=15, fontweight="bold")
ax.set_yticks(range(len(pairs)), [p[0] for p in pairs[::-1]]); ax.set_xlim(0, 0.8); ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8]); ax.set_xlabel("agreement on keep vs drop (Krippendorff α)")
ax.set_ylim(-0.6, len(pairs) - 0.4)
plt.tight_layout(); plt.savefig("fig_agreement.png", facecolor="white"); plt.close()

# 3. per-request scatter: memory vs full history, colored by who wins
P = pd.read_csv(A + "rq6/results_per_probe.csv")
rng = np.random.default_rng(0)
jx = P["mem"] + rng.uniform(-0.025, 0.025, len(P)); jy = P["hist_mean"] + rng.uniform(-0.025, 0.025, len(P))
win_h = P["hist_mean"] > P["mem"]; win_m = P["hist_mean"] < P["mem"]; tie = ~(win_h | win_m)
fig, ax = plt.subplots(figsize=(5.6, 4.6), dpi=200)
ax.fill_between([0, 1], [0, 1], [1, 1], color=CORAL, alpha=0.07)
ax.fill_between([0, 1], [0, 0], [0, 1], color=TEAL, alpha=0.07)
ax.plot([0, 1], [0, 1], color="#B8C4CB", lw=1.5, ls="--")
ax.scatter(jx[tie], jy[tie], s=58, color="#9AA7B0", alpha=0.8, edgecolor="white", lw=0.8)
ax.scatter(jx[win_h], jy[win_h], s=62, color=CORAL, alpha=0.85, edgecolor="white", lw=0.8)
ax.scatter(jx[win_m], jy[win_m], s=62, color=TEAL, alpha=0.95, edgecolor="white", lw=0.8)
ax.text(0.04, 0.9, f"full history wins: {win_h.mean():.0%}", color=CORAL, fontsize=15, va="top", fontweight="bold")
ax.text(0.97, 0.14, f"memory wins: {win_m.mean():.0%}", color=TEAL, fontsize=14, ha="right", fontweight="bold")
ax.text(0.97, 0.05, "detail buried in a long history", color=TEAL, fontsize=12, ha="right")
ax.text(0.62, 0.69, f"tie: {tie.mean():.0%}", color="#7D8B95", fontsize=13, rotation=39, ha="center")
ax.set_xlabel("correct from memory only"); ax.set_ylabel("correct with full history")
for a in (ax.xaxis, ax.yaxis): a.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
ax.set_xlim(-0.05, 1.05); ax.set_ylim(-0.05, 1.05)
plt.tight_layout(); plt.savefig("fig_memory_vs_history.png", facecolor="white"); plt.close()
print("history wins", round(win_h.mean(), 2), "memory wins", round(win_m.mean(), 2), "tie", round(tie.mean(), 2))
