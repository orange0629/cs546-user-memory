"""Paper figures (ACL column width). Usage: python figures/make_figures.py"""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
for f in font_manager.findSystemFonts():
    if "Carlito" in f: font_manager.fontManager.addfont(f)
plt.rcParams.update({"font.family": "Carlito", "font.size": 8.5, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#9AA7B0", "pdf.fonttype": 42})
INK, TEAL, CORAL, AMBER, MUTED = "#13293D", "#1B998B", "#E4572E", "#F3A712", "#5B6770"
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent
pct = matplotlib.ticker.PercentFormatter(1.0)

# Figure: keep rate by kind of memory
X = pd.read_csv(ROOT / "audit/joined.csv")
names = {"value/trait": "Traits / values", "preference/interest": "Preferences", "identity/expertise": "Identity / expertise",
         "about_other": "About someone else", "activity/task": "Concrete activity"}
ex = {"value/trait": "“is detail-oriented”", "preference/interest": "“enjoys R&B music”", "identity/expertise": "“is a skilled Python developer”",
      "about_other": "“girlfriend loves traveling”", "activity/task": "“is working on a multi-threaded program”"}
g = X[X.type != "other"].groupby("type").keep.agg(["mean", "size"]).sort_values("mean")
fig, ax = plt.subplots(figsize=(3.15, 2.25))
fig.subplots_adjust(left=0.5, right=0.97, top=0.92, bottom=0.18)
cols = [CORAL if m < 0.43 else (TEAL if m > 0.6 else MUTED) for m in g["mean"]]
y = np.arange(len(g))
ax.hlines(y, 0, g["mean"], color="#D5DEE3", lw=1.5, zorder=1)
ax.scatter(g["mean"], y, s=g["size"] * 2.2, c=cols, zorder=2, edgecolor="white", lw=0.8)
for yi, m in zip(y, g["mean"]): ax.text(m + 0.06, yi, f"{m:.0%}", va="center", fontsize=8, fontweight="bold", bbox=dict(fc="white", ec="none", pad=0.8))
ax.axvline(X.keep.mean(), color=INK, ls="--", lw=0.8, zorder=0); ax.text(X.keep.mean() + 0.015, len(g) - 0.5, f"all: {X.keep.mean():.0%}", fontsize=7.5, color=INK)
ax.set_yticks(y, [""] * len(y))
for yi, t, n in zip(y, g.index, g["size"]):
    ax.text(-0.03, yi + 0.05, f"{names[t]} ({int(n)})", transform=ax.get_yaxis_transform(), ha="right", va="bottom", fontsize=7.8)
    ax.text(-0.03, yi + 0.0, ex[t], transform=ax.get_yaxis_transform(), ha="right", va="top", fontsize=6.3, style="italic", color=MUTED)
ax.set_xlim(0, 1.05); ax.xaxis.set_major_formatter(pct); ax.set_xlabel("share kept by annotators"); ax.set_ylim(-0.6, len(g) - 0.15)
fig.savefig(HERE / "keep_by_kind.pdf"); plt.close(fig)

# Figure: agreement
pairs = [("Human – human", 0.63, TEAL), ("Gemma-4 – human", 0.37, MUTED), ("Qwen3.5 – human", 0.25, MUTED), ("Gemma-4 – Qwen3.5", 0.45, AMBER)]
fig, ax = plt.subplots(figsize=(3.15, 1.55))
fig.subplots_adjust(left=0.36, right=0.95, top=0.95, bottom=0.27)
for i, (lab, v, c) in enumerate(pairs[::-1]):
    ax.hlines(i, 0, v, color="#D5DEE3", lw=1.5); ax.scatter([v], [i], s=40, color=c, zorder=3, edgecolor="white", lw=0.8)
    ax.text(v + 0.025, i, f"{v:.2f}", va="center", fontsize=8, fontweight="bold")
ax.set_yticks(range(len(pairs)), [p[0] for p in pairs[::-1]]); ax.set_xlim(0, 0.8); ax.set_xticks([0, .2, .4, .6, .8])
ax.set_xlabel("Krippendorff's α on keep vs. drop"); ax.set_ylim(-0.6, len(pairs) - 0.4)
fig.savefig(HERE / "agreement.pdf"); plt.close(fig)

# Figure: stress test scatter
P = pd.read_csv(ROOT / "stress_test/results_per_probe.csv")
rng = np.random.default_rng(0)
jx = P["mem"] + rng.uniform(-0.025, 0.025, len(P)); jy = P["hist_mean"] + rng.uniform(-0.025, 0.025, len(P))
wh = P["hist_mean"] > P["mem"]; wm = P["hist_mean"] < P["mem"]; tie = ~(wh | wm)
fig, ax = plt.subplots(figsize=(3.15, 2.7))
fig.subplots_adjust(left=0.17, right=0.97, top=0.97, bottom=0.15)
ax.fill_between([0, 1], [0, 1], [1, 1], color=CORAL, alpha=0.07); ax.fill_between([0, 1], [0, 0], [0, 1], color=TEAL, alpha=0.07)
ax.plot([0, 1], [0, 1], color="#B8C4CB", lw=1, ls="--")
ax.scatter(jx[tie], jy[tie], s=16, color="#9AA7B0", alpha=0.8, edgecolor="white", lw=0.4)
ax.scatter(jx[wh], jy[wh], s=18, color=CORAL, alpha=0.85, edgecolor="white", lw=0.4)
ax.scatter(jx[wm], jy[wm], s=18, color=TEAL, edgecolor="white", lw=0.4)
ax.text(0.04, 0.9, f"full history better: {wh.mean():.0%}", color=CORAL, fontsize=8.5, fontweight="bold", va="top")
ax.text(0.97, 0.1, f"memory better: {wm.mean():.0%}", color=TEAL, fontsize=8.5, fontweight="bold", ha="right")
ax.text(0.62, 0.68, f"tie: {tie.mean():.0%}", color="#7D8B95", fontsize=7.5, rotation=40, ha="center")
ax.set_xlabel("answers correct from memory only"); ax.set_ylabel("answers correct with full history")
ax.xaxis.set_major_formatter(pct); ax.yaxis.set_major_formatter(pct); ax.set_xlim(-0.05, 1.05); ax.set_ylim(-0.05, 1.05)
fig.savefig(HERE / "memory_vs_history.pdf"); plt.close(fig)
print("ok", round(wh.mean(), 2), round(wm.mean(), 2), round(tie.mean(), 2))
