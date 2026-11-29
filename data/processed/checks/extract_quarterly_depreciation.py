"""Pull quarterly depreciation & amortization and capex (NT$ billion) from each TSMC Management Report.

Source table (every report 2009Q1–2026Q3): "Cash Flow Analysis (In NT$ billions)", rows
"Depreciation & Amortization" and "Capital Expenditure(s)". First number = this quarter.
Q4 reports also carry a full-year table (about 4× bigger), so the quarter = the smallest match;
the full-year line is kept as a check. Nothing is filled in: a report without the row stays blank.
"""
import pathlib, re
import pypdf, pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[3]                 # Project 2/
RAW = ROOT / "data" / "raw" / "management_reports"
OUT = ROOT / "data" / "processed" / "tsmc_quarterly_depreciation.csv"
NUM = r"\(?[\d,]+\.\d+\)?"
DA = re.compile(r"(?i)Depreciation\s*(?:&|and)\s*Amortization\s+(" + NUM + r")\s+(" + NUM + ")")
CX = re.compile(r"(?i)Capital Expenditures?\s+(\([\d,]+\.\d+\))\s+(" + NUM + ")")   # cash-flow row is in brackets
val = lambda s: float(s.strip("()").replace(",", ""))

rows = []
for f in sorted(RAW.glob("MR_*.pdf")):
    text = re.sub(r"\s+", " ", " ".join(p.extract_text() or "" for p in pypdf.PdfReader(f).pages))
    da = sorted((val(a), val(b)) for a, b in DA.findall(text))
    cx = sorted((val(a), val(b)) for a, b in CX.findall(text))
    rows.append({"quarter": f.stem[3:],
                 "depreciation_amortization_ntd_bn": da[0][0] if da else None,
                 "da_prior_quarter_column": da[0][1] if da else None,
                 "da_full_year_line": da[-1][0] if f.stem.endswith("Q4") and len(da) > 1 else None,
                 "capex_ntd_bn": cx[0][0] if cx else None,
                 "capex_full_year_line": cx[-1][0] if f.stem.endswith("Q4") and len(cx) > 1 else None,
                 "source": f.name})

df = pd.DataFrame(rows)
print(df.shape, "| blanks D&A:", int(df.depreciation_amortization_ntd_bn.isna().sum()),
      "| blanks capex:", int(df.capex_ntd_bn.isna().sum()))

# check 1: each report's "prior quarter" column should equal the previous report's own number
prev = df.depreciation_amortization_ntd_bn.shift(1)
gap = (df.da_prior_quarter_column - prev).abs()
print("chain check (prior-quarter column vs previous report), gaps > 0.05:")
print(df.loc[gap > 0.05, ["quarter", "da_prior_quarter_column"]].assign(previous_report=prev[gap > 0.05]).to_string(index=False))

# check 2: 4 quarters should add up to the full-year line in the Q4 report
df["year"] = df.quarter.str[:4].astype(int)
y = df.groupby("year").agg(n=("quarter", "size"), da_sum=("depreciation_amortization_ntd_bn", "sum"),
                           da_line=("da_full_year_line", "max"), cx_sum=("capex_ntd_bn", "sum"),
                           cx_line=("capex_full_year_line", "max"))
y = y[y.n == 4]
y["da_gap"] = (y.da_sum - y.da_line).round(2); y["capex_gap"] = (y.cx_sum - y.cx_line).round(2)
print("\nfull-year check (sum of 4 quarters − Q4 report's full-year line):")
print(y[["da_sum", "da_line", "da_gap", "cx_sum", "cx_line", "capex_gap"]].round(2).to_string())

df.drop(columns=["year", "da_prior_quarter_column"]).to_csv(OUT, index=False)
print("\nsaved", OUT)
