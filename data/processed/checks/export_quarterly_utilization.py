import pathlib, openpyxl, pandas as pd, numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[3]                 # project folder
PROC, XL = ROOT / "data" / "processed", ROOT / "excel"
wb = openpyxl.load_workbook(XL / "utilization_build.xlsx", data_only=True)
qc, qu = wb["Quarterly Capacity"], wb["Quarterly Utilization"]
rows = []
for r in range(2, qc.max_row + 1):
    q = qc.cell(r, 1).value
    if not q: continue
    rows.append(dict(quarter=q, shipment_m_12in=qc.cell(r, 4).value,
                     capacity_low_m=qc.cell(r, 7).value, capacity_high_m=qc.cell(r, 10).value,
                     util_low_pct=qc.cell(r, 11).value * 100, util_high_pct=qc.cell(r, 12).value * 100))
u = pd.DataFrame(rows)
off = {qu.cell(r, 1).value: qu.cell(r, 3).value * 100 for r in range(3, 12)}       # 2012–2020 only
base = pd.read_csv(PROC / "tsmc_quarterly.csv")
lab = pd.DataFrame(openpyxl.load_workbook(XL / "direction_test_labels.xlsx").active.iter_rows(min_row=2, max_col=3, values_only=True),
                   columns=["quarter", "_t", "tsmc_stated_util_direction"]).drop(columns="_t")
df = u.merge(base[["quarter", "year", "q", "wafer_shipment_12in_k", "gross_margin_pct", "inventory_days"]], on="quarter", how="left", validate="1:1")
df = df.merge(lab, on="quarter", how="left")
df["tsmc_stated_util_direction"] = df["tsmc_stated_util_direction"].fillna("n/a (no prior quarter in range)")
df["util_mid_pct"] = (df.util_low_pct + df.util_high_pct) / 2
df["official_annual_util_pct"] = df.year.map(off)                  # blank outside 2012–2020 on purpose (no official number)
# independent recompute: Excel formulas vs Python
chk_ship = (df.wafer_shipment_12in_k / 1000 - df.shipment_m_12in).abs().max()
chk_lo = (df.shipment_m_12in / df.capacity_low_m * 100 - df.util_low_pct).abs().max()
chk_hi = (df.shipment_m_12in / df.capacity_high_m * 100 - df.util_high_pct).abs().max()
print("max diff shipment / util_low / util_high:", chk_ship, chk_lo, chk_hi)
df = df.drop(columns="wafer_shipment_12in_k")
df["capacity_source"] = np.where(df.year <= 2020, "implied = shipment / official utilization (20-F)",
                         np.where(df.year <= 2025, "20-F stated capacity +/- 0.5 rounding", "extrapolated 2025 + 0.875/yr, +/- 1"))
cols = ["quarter","year","q","shipment_m_12in","capacity_low_m","capacity_high_m","util_low_pct","util_mid_pct","util_high_pct",
        "official_annual_util_pct","gross_margin_pct","inventory_days","tsmc_stated_util_direction","capacity_source"]
df = df[cols]
core = [c for c in cols if c not in ("official_annual_util_pct", "tsmc_stated_util_direction")]
print("rows:", len(df), df.quarter.iloc[0], "->", df.quarter.iloc[-1])
print("blank cells in core columns:", int(df[core].isna().sum().sum()))
print("official_annual_util_pct filled:", int(df.official_annual_util_pct.notna().sum()), "quarters (2012-2020 = 36 expected)")
print("direction labels: ", df.tsmc_stated_util_direction.value_counts(dropna=False).to_dict())
df.round(4).to_csv(PROC / "tsmc_quarterly_utilization.csv", index=False)
print(df.head(3).to_string()); print(df.tail(2).to_string())
