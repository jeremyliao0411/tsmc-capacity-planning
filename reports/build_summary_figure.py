"""One-page summary figure (README main image): 4 panels, one message each.

Recomputes every number from the processed CSVs with the same rules as notebooks 02–06,
so the figure can be rebuilt without running the notebooks. Output: figures/00_summary.png
"""
import pathlib
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parents[1]               # Project 2/
PROC, FIG = ROOT / "data" / "processed", ROOT / "figures"
BLUE, ORANGE, GREEN, GREY, INK = "#2a78d6", "#eb6834", "#1baf7a", "#8a8a85", "#1b1b1a"

u = pd.read_csv(PROC / "tsmc_quarterly_utilization.csv")
rev = pd.read_csv(PROC / "tsmc_quarterly.csv")[["quarter", "revenue_ntd_bn"]]
dep = pd.read_csv(PROC / "tsmc_quarterly_depreciation.csv")
capex_usd = pd.read_csv(PROC / "tsmc_quarterly_capex.csv")
df = u.merge(rev, on="quarter").merge(dep[["quarter", "depreciation_amortization_ntd_bn"]], on="quarter")
df["capacity_mid_m"] = (df.capacity_low_m + df.capacity_high_m) / 2
df["era"] = np.select([df.year >= 2023, df.year >= 2021], ["AI era 2023+", "Shortage 2021–22"], "Base 2012–20")

fig, axes = plt.subplots(2, 2, figsize=(13, 9))
(a1, a2), (a3, a4) = axes

# 1. utilization over time (notebook 02)
x = np.arange(len(df)); ticks = [i for i, q in enumerate(df.quarter) if q.endswith("Q1") and int(q[:4]) % 2 == 0]
a1.fill_between(x, df.util_low_pct, df.util_high_pct, color=BLUE, alpha=0.25, label="low–high estimate")
a1.plot(x, df.util_mid_pct, color=BLUE, lw=2, label="midpoint")
for yr_ in (2019, 2023):
    i = df.index[df.year == yr_].to_numpy()
    a1.axvspan(i.min() - 0.5, i.max() + 0.5, color=GREY, alpha=0.15)
    a1.text(i.mean(), 62, str(yr_), ha="center", fontsize=9, color="#555")
a1.set_xticks(ticks, [df.quarter[i][:4] for i in ticks]); a1.set_ylim(60, 110)
a1.set_ylabel("Utilization (%)")
a1.set_title("1. How busy were the fabs? Two dips, 2023 as deep as 2019", fontsize=11, loc="left")
a1.legend(frameon=False, fontsize=8.5, loc="upper left")

# 2. margin vs utilization by era (notebook 03, model B)
colors = {"Base 2012–20": BLUE, "Shortage 2021–22": ORANGE, "AI era 2023+": GREEN}
d = df.assign(shortage=(df.era == "Shortage 2021–22").astype(int), ai_era=(df.era == "AI era 2023+").astype(int))
b = smf.ols("gross_margin_pct ~ util_mid_pct + shortage + ai_era", d).fit(cov_type="HAC", cov_kwds={"maxlags": 4})
for era, c in colors.items():
    g = d[d.era == era]
    a2.scatter(g.util_mid_pct, g.gross_margin_pct, s=22, color=c, alpha=0.8, label=era)
    ug = np.linspace(g.util_mid_pct.min(), g.util_mid_pct.max(), 20)
    a2.plot(ug, b.predict(pd.DataFrame({"util_mid_pct": ug, "shortage": int(era.startswith("Shortage")),
                                        "ai_era": int(era.startswith("AI"))})), color=c, lw=2)
a2.text(0.98, 0.04, f"+10 pp utilization ≈ +{b.params.util_mid_pct * 10:.1f} pp margin\nAI-era floor +{b.params.ai_era:.1f} pp",
        transform=a2.transAxes, ha="right", fontsize=9.5, color=INK)
a2.set_xlabel("Utilization (%)"); a2.set_ylabel("Gross margin (%)")
a2.set_title("2. What is busy worth? Same slope, the AI era sits higher", fontsize=11, loc="left")
a2.legend(frameon=False, fontsize=8.5, loc="upper left")

# 3. how much to add next year (notebooks 04 + 06): expected cost, idle cost A, shortfall cost v2
yr = df.groupby("year").agg(n=("q", "size"), ship=("shipment_m_12in", "sum"), cap=("capacity_mid_m", "sum"))
yr = yr[yr.n == 4]
growth = yr.ship.pct_change().dropna().to_numpy()
ceiling = (yr.ship / yr.cap).max()
last4 = df.tail(4)
ship0, cap0 = last4.shipment_m_12in.sum(), last4.capacity_mid_m.sum()
gp0 = (last4.revenue_ntd_bn * last4.gross_margin_pct / 100).sum()
da0 = last4.depreciation_amortization_ntd_bn.sum()
cu, co = (gp0 + da0) / ship0, da0 / cap0                         # NT$k per wafer
g = np.random.default_rng(42).choice(growth, size=10_000)        # same first draw as notebooks 04 / 06
grid = np.arange(0, 0.2001, 0.0025)
demand = ship0 * (1 + g)
unshipped = lambda c: (demand - np.minimum(demand, cap0 * (1 + c) * ceiling)).mean()
cost = np.array([co * cap0 * c + cu * unshipped(c) for c in grid])
cost -= cost[0]
best = grid[np.argmin(cost)] * 100
a3.axvspan(5, 9.5, color=GREY, alpha=0.15)
a3.plot(grid * 100, cost, color=BLUE, lw=2.2)
a3.plot(best, cost.min(), "o", color=BLUE, ms=8)
a3.annotate(f"cheapest ≈ +{best:.0f}%", (best, cost.min()), xytext=(best + 1.2, cost.min() + 5), fontsize=9.5, color=INK)
a3.axhline(0, color=GREY, lw=1)
a3.text(7.25, cost.max() * 0.85, "recommended\n+5% to +9.5%", ha="center", fontsize=9.5, color="#555")
a3.set_xlabel("Capacity added next year (%)"); a3.set_ylabel("Expected cost vs adding nothing (NT$ bn)")
a3.set_title(f"3. How much to add? A lost wafer costs {gp0 / ship0 / co:.0f}–{cu / co:.0f}× a year of idle capacity", fontsize=11, loc="left")

# 4. capex per wafer of new capacity (notebook 05)
capex_usd["year"] = capex_usd.quarter.str[:4].astype(int)
cx = capex_usd.groupby("year").agg(n=("quarter", "size"), capex=("capex_usd_bn", "sum"))
cx = cx[cx.n == 4].capex
added = yr.cap.diff()
cpw = (cx.shift(1).reindex(added.index) / added).dropna()      # US$ thousand per wafer of yearly capacity
a4.bar(cpw.index, cpw, color=[ORANGE if y_ >= 2022 else BLUE for y_ in cpw.index], width=0.7)
early, late = cpw.loc[2013:2017].mean(), cpw.loc[2022:2025].mean()
a4.hlines(early, 2012.6, 2017.4, colors=INK, linestyles="--", lw=1.2)
a4.hlines(late, 2021.6, 2025.4, colors=INK, linestyles="--", lw=1.2)
a4.text(2015, early + 3, f"avg {early:.0f}k", ha="center", fontsize=9, color=INK)
a4.text(2023.5, late + 3, f"avg {late:.0f}k", ha="center", fontsize=9, color=INK)
a4.set_ylabel("Last year's capex ÷ capacity added\n(US$ thousand per wafer)")
a4.set_xticks(cpw.index[::2])
a4.set_title(f"4. A dollar buys {late / early:.1f}× less new capacity than in 2013–17", fontsize=11, loc="left")

fig.suptitle("TSMC: how much capacity to add next year? Built from 71 quarterly reports, 2012Q1–2026Q3",
             fontsize=13, fontweight="bold", x=0.01, ha="left")
fig.text(0.01, 0.005, "Utilization is estimated (TSMC stopped publishing it after 2020); front-end wafers only, no CoWoS packaging. "
         "Details and limits: reports/recommendations.md", fontsize=8.5, color="grey")
plt.tight_layout(rect=(0, 0.02, 1, 0.96))
plt.savefig(FIG / "00_summary.png", dpi=150)
print(f"slope {b.params.util_mid_pct:.3f}, AI floor {b.params.ai_era:.1f}, shortfall {cu:.1f}k / idle {co:.1f}k = {cu / co:.1f}×, "
      f"best +{best:.2f}%, capex per wafer {early:.1f}k → {late:.1f}k ({late / early:.1f}×)")
