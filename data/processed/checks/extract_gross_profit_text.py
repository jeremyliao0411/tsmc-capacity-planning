import sys, re, os
sys.path.insert(0, sys.argv[1])
from pypdf import PdfReader
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

src, out = sys.argv[2], sys.argv[3]
ENDS = ["II - 1", "II-1", "Operating Expenses", "Operating Income", "Operating Margin", "Non-Operating", "Total operating expenses", "Wafer Sales Analysis", "By Application", "By Technology"]
quarters = [f"{y}Q{q}" for y in range(2012, 2027) for q in range(1, 5)]
quarters = [x for x in quarters if "2012Q2" <= x <= "2026Q3"]

rows = []
for qt in quarters:
    t = "\n".join(p.extract_text() for p in PdfReader(os.path.join(src, f"MR_{qt}.pdf")).pages)
    m = re.search(r"Gross Profit Analysis\s*:", t)
    if not m:
        rows.append((qt, "", "NOT FOUND")); continue
    body = t[m.end():]
    cut = min([i for i in (body.find(e) for e in ENDS) if i > 0] + [1200])
    foot = re.search(r"TSMC\s+\w+\s+\d+,\s*\d{4}\s+Page|III\s*[.-]|\(In NT", body)
    if foot and foot.start() > 0: cut = min(cut, foot.start())
    txt = re.sub(r"\s+", " ", body[:cut]).strip()
    txt = txt[:txt.rfind(".") + 1] if "." in txt else txt
    rows.append((qt, txt, ""))

wb = openpyxl.Workbook(); ws = wb.active; ws.title = "Direction Labels"
hdr = ["Quarter", "Gross Profit Analysis (original text, management report section II)",
       "Utilization Direction Stated by TSMC (Jeremy label: higher / lower / not stated)", "Note"]
ws.append(hdr)
for qt, txt, flag in rows:
    ws.append([qt, txt, None, flag or None])
for c in ws[1]:
    c.font = Font(bold=True); c.fill = PatternFill("solid", fgColor="FBF0D9")
    c.alignment = Alignment(wrap_text=True, vertical="top")
ws.column_dimensions["A"].width = 10; ws.column_dimensions["B"].width = 95
ws.column_dimensions["C"].width = 26; ws.column_dimensions["D"].width = 30
for r in ws.iter_rows(min_row=2):
    for c in r: c.alignment = Alignment(wrap_text=True, vertical="top")
dv = DataValidation(type="list", formula1='"higher,lower,not stated"', allow_blank=True)
ws.add_data_validation(dv); dv.add(f"C2:C{len(rows)+1}")
ws.freeze_panes = "B2"
wb.save(out)
print(len(rows), "quarters; not found:", [q for q, t, f in rows if f])
print("shortest:", sorted((len(t), q) for q, t, f in rows)[:3])
print("longest:", sorted((len(t), q) for q, t, f in rows)[-3:])
