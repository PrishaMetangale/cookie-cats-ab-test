from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import binomtest, chi2_contingency

ROOT = Path(__file__).parents[1]


def pval(d, col):
    return chi2_contingency(pd.crosstab(d.version, d[col]), correction=False)[1]


def boot_diff(d, col, n=2000, seed=1):
    rng = np.random.default_rng(seed)
    a = d.loc[d.version == "gate_30", col].to_numpy()
    b = d.loc[d.version == "gate_40", col].to_numpy()
    diffs = [rng.choice(a, len(a)).mean() - rng.choice(b, len(b)).mean() for _ in range(n)]
    return np.array(diffs) * 100


def main():
    d = pd.read_csv(ROOT / "data" / "cookie_cats.csv")
    # print(d.head())
    # print(d.describe())

    counts = d.version.value_counts()
    print(counts, (counts / len(d)).round(3))
    print("srm p", binomtest(int(counts["gate_30"]), len(d), 0.5).pvalue)
    print("never played %", d.groupby("version").sum_gamerounds.apply(lambda s: (s == 0).mean() * 100).round(1).to_dict())

    print("top rounds", d.sum_gamerounds.nlargest(3).tolist())
    played = d[d.sum_gamerounds < d.sum_gamerounds.max()]

    r = d.groupby("version").agg(players=("userid", "size"), day1=("retention_1", "mean"), day7=("retention_7", "mean"))
    r["median_rounds"] = played.groupby("version").sum_gamerounds.median()
    print(r.round(4))
    print("p day1", round(pval(d, "retention_1"), 4), "p day7", round(pval(d, "retention_7"), 4))

    d7 = boot_diff(d, "retention_7")
    d1 = boot_diff(d, "retention_1")
    print("day7 gap 95% ci", np.percentile(d7, [2.5, 97.5]).round(2))
    print("extra players per 100k:", round((r.day7["gate_30"] - r.day7["gate_40"]) * 100000))

    print("under 30 rounds %", round((d.sum_gamerounds < 30).mean() * 100, 1))
    # don't use this one, reaching level 30 depends on the gate itself
    reached = d[d.sum_gamerounds >= 30]
    print(reached.groupby("version")[["retention_1", "retention_7"]].mean().round(3))

    fig, ax = plt.subplots(figsize=(7.5, 3.4), dpi=200)
    ax.hist(d1, bins=50, color="#f47230", alpha=0.8, label="Day-1 retention")
    ax.hist(d7, bins=50, color="#257de0", alpha=0.8, label="Day-7 retention")
    ax.axvline(0, color="#191919", linewidth=1)
    ax.set_xlabel("gate_30 minus gate_40 (percentage points), 2,000 bootstrap samples", color="#666666", fontsize=8)
    for s in ["top", "right", "left"]:
        ax.spines[s].set_visible(False)
    ax.set_yticks([])
    ax.tick_params(axis="x", colors="#666666", labelsize=8)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    fig.suptitle("Day-7 retention is clearly higher with the gate at level 30", x=0.02, ha="left", fontsize=11, fontweight="bold")
    fig.text(0.02, 0.88, "Day-1 overlaps zero; day-7 doesn't", color="#666666", fontsize=8)
    fig.subplots_adjust(top=0.8, bottom=0.18)
    fig.savefig(ROOT / "reports" / "retention_gap.png")


if __name__ == "__main__":
    main()
