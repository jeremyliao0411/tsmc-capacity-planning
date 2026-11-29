"""Pull quarterly capital expenditures (US$ billion) from each TSMC Management Report.

Source sentence (every report 2009Q1–2026Q3): "Capital expenditures for TSMC on a consolidated
basis totaled US$X billion/million ..." Nothing is filled in: a report without the sentence
would stay blank (none did).
"""
import glob, pathlib, re, sys
import pypdf, pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[3]                 # Project 2/
RAW = ROOT / "data" / "raw" / "management_reports"
OUT = ROOT / "data" / "processed" / "tsmc_quarterly_capex.csv"
PAT = re.compile(r"(?i)capital expenditures? for TSMC on a consolidated basis[^.]{0,40}?"
                 r"(?:totaled|were|was|amounted to)\s*US\$\s*([\d\s.,]+)\s*(billion|million)")

rows = []
for f in sorted(RAW.glob("MR_*.pdf")):
    text = re.sub(r"\s+", " ", " ".join(p.extract_text() or "" for p in pypdf.PdfReader(f).pages))
    m = PAT.search(text)
    val = None
    if m:
        num = float(m.group(1).replace(" ", "").replace(",", ""))
        val = num if m.group(2).lower() == "billion" else num / 1000
    rows.append({"quarter": f.stem[3:], "capex_usd_bn": val, "source": f.name})

df = pd.DataFrame(rows)
df.to_csv(OUT, index=False)
print(df.shape, "| blanks:", int(df.capex_usd_bn.isna().sum()))
print("2012 total (20-F table says 8.32):", round(df[df.quarter.str.startswith("2012")].capex_usd_bn.sum(), 2))
