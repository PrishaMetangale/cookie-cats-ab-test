from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import binomtest, chi2_contingency

ROOT = Path(__file__).parents[1]
BLUE, ORANGE, TEXT, TEXT2, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e6e6e6"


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
    out = []

    never_pct = d.groupby("version").sum_gamerounds.apply(lambda s: (s == 0).mean() * 100).round(1)
    counts = d.version.value_counts()
    srm_p = binomtest(int(counts["gate_30"]), len(d), 0.5).pvalue
    out += ["## Was the split fair?", "",
            f"gate_30: {counts['gate_30']:,} players, gate_40: {counts['gate_40']:,} "
            f"({counts['gate_30'] / len(d):.1%} / {counts['gate_40'] / len(d):.1%}).",
            f"If the split were really 50/50, a gap this big would happen by chance with p = {srm_p:.4f}. "
            "So the assignment wasn't perfectly even. Early play looks alike in both groups (players who never "
            f"played a round: {never_pct['gate_30']}% vs {never_pct['gate_40']}%), so I still read the result, "
            "but I'd ask the team how users were assigned.", ""]

    top = d.sum_gamerounds.nlargest(2).tolist()
    out += ["## One extreme player", "",
            f"One gate_30 player logged {top[0]:,} rounds in the first two weeks; the next highest is {top[1]:,}. "
            "That one row moves the average rounds for the whole group, so rounds are compared by median "
            "and that player is left out of the rounds numbers. Retention is a yes/no per player, so it stays in.", ""]

    played = d[d.sum_gamerounds < 49854]
    r = d.groupby("version").agg(players=("userid", "size"), day1=("retention_1", "mean"), day7=("retention_7", "mean"))
    r["median_rounds"] = played.groupby("version").sum_gamerounds.median()
    r[["day1", "day7"]] = (r[["day1", "day7"]] * 100).round(1)
    ci = np.percentile(boot_diff(d, "retention_7"), [2.5, 97.5])
    out += ["## Result", "", r.to_markdown(), "",
            f"- Day-1 retention: {r.day1['gate_30']}% vs {r.day1['gate_40']}%, p = {pval(d, 'retention_1'):.3f}. Not a clear difference.",
            f"- Day-7 retention: {r.day7['gate_30']}% vs {r.day7['gate_40']}%, p = {pval(d, 'retention_7'):.4f}. "
            f"Bootstrap 95% interval for the gap: {ci[0]:.2f} to {ci[1]:.2f} points, all above zero.",
            f"- Per 100,000 new players that is about {(r.day7['gate_30'] - r.day7['gate_40']) * 1000:,.0f} more still playing after a week with the gate at level 30.", ""]

    under30 = (d.sum_gamerounds < 30).mean() * 100
    out += ["## Who the change could even affect", "",
            f"- {(d.sum_gamerounds == 0).mean() * 100:.1f}% of players installed and never played a single round (same in both groups). "
            "That's an onboarding problem the gate can't fix.",
            f"- {under30:.0f}% played fewer than 30 rounds in their first two weeks, so they never reached "
            "level 30 and saw no gate in either version. For players who do reach it, the effect is "
            "probably bigger than the overall numbers show.", ""]

    reached = d[d.sum_gamerounds >= 30]
    rr = (reached.groupby("version")[["retention_1", "retention_7"]].mean() * 100).round(1)
    out += ["## A comparison I didn't trust", "",
            "My first idea was to compare only players with 30+ rounds:", "", rr.to_markdown(), "",
            "But how far a player gets can itself depend on where the gate is, so this compares two groups "
            "that were filtered differently. The main result uses everyone who was assigned.", ""]

    out += ["## Recommendation", "",
            "Keep the gate at level 30. Moving it to 40 gives the same day-1 retention and lower day-7 "
            "retention. Before the next test, check the assignment so the split comes out even."]

    (ROOT / "reports" / "results.md").write_text("# Cookie Cats: does moving the first gate hurt retention?\n\n" + "\n".join(out) + "\n")

    diffs = boot_diff(d, "retention_7")
    d1 = boot_diff(d, "retention_1")
    fig, ax = plt.subplots(figsize=(7.5, 3.4), dpi=200)
    ax.hist(d1, bins=50, color=ORANGE, alpha=0.8, label="Day-1 retention")
    ax.hist(diffs, bins=50, color=BLUE, alpha=0.8, label="Day-7 retention")
    ax.axvline(0, color=TEXT, linewidth=1)
    ax.set_xlabel("gate_30 minus gate_40 (percentage points), 2,000 bootstrap samples", color=TEXT2, fontsize=8)
    for s in ["top", "right", "left"]:
        ax.spines[s].set_visible(False)
    ax.set_yticks([])
    ax.tick_params(axis="x", colors=TEXT2, labelsize=8)
    ax.legend(frameon=False, fontsize=8, labelcolor=TEXT, loc="upper left")
    fig.suptitle("Day-7 retention is clearly higher with the gate at level 30", x=0.02, ha="left",
                 color=TEXT, fontsize=11, fontweight="bold")
    fig.text(0.02, 0.88, "Day-1 overlaps zero; day-7 doesn't", color=TEXT2, fontsize=8)
    fig.subplots_adjust(top=0.8, bottom=0.18)
    fig.savefig(ROOT / "reports" / "retention_gap.png")
    print("\n".join(out))


if __name__ == "__main__":
    main()
