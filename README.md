# TSMC Capacity Planning: How Much Should TSMC Build Next Year?

TSMC stopped publishing how full its fabs run after 2020. I rebuilt that number from 71 quarterly reports and found that in 2023–24, in the middle of the AI boom, TSMC's fabs ran only about 72–77% full, emptier than in the 2019 downturn (81%). Then I used it to answer a planning question: how much capacity should TSMC add next year?

## The answer

Plan +5% to +9.5% more capacity next year, centered around +7%. Before arguing over the exact number, pin down the real capacity figure: that one input moves the answer more than demand does.

![Summary](figures/00_summary.png)

## What I found

### 1. Same dip, different company (`notebooks/02`)
2019 and 2023 bottomed at the same utilization, about 71–72%. TSMC came out of them very differently.
- Gross margin in 2023 ran about 12 points higher than in 2019 at the same utilization
- 2023 shipments fell 21%, revenue only 9%: revenue per wafer rose 16%. TSMC was selling fewer, pricier wafers
- Mixing the two eras hides the link: margin tracks utilization within each era, but across all 59 quarters the link almost disappears. So every model below treats the AI era (2023 on) separately

### 2. How much margin does a busy fab buy? (`notebooks/03`)
- +10 points of utilization ≈ +3.3 points of gross margin, within an era
- Tested a machine-learning model (random forest) against it on 2024–2026, quarters neither had seen: average miss 6.5 points vs 3.9. The tree could not predict margins above anything in its training data
- Neither beat "same as last quarter" (1.5 points). The model's job is the slope for capacity planning, not forecasting next quarter's margin

### 3. Add too little or too much? (`notebooks/04`)
Starting from the last 4 quarters (93% utilization), I simulated next year's demand 10,000 times for each capacity option, using TSMC's actual growth rates from 2013–2025.
- Add nothing: 46% chance demand outruns capacity
- Add 10%: shortage risk falls to 8%, idle risk rises to 16%
- The two risks cross at about +9.5%. Each extra 5% of capacity costs about 1.3 points of margin
- My own capacity estimate moves the answer as much as demand does: the low and high versions put the crossing at +14.8% and +4.5%

### Side check: capex is a poor guide to capacity (`notebooks/05`)
- Capital spending did not predict how much capacity came online in the following 0–2 years (13 years of data)
- Each wafer of new capacity now costs about 3.7× what it did 10 years ago, so dollars of capex can't stand in for wafers

### 4. Which mistake costs more? (`notebooks/06`)
Risk in step 3 was a probability. Planners pay in money, so I put both mistakes in NT$ per wafer.
- A wafer short costs about 5× a wafer of idle capacity: lost margin vs the depreciation of an unused machine
- Lowest expected cost: add about +7%. The curve is flat from +5% to +9.5%, where the difference is about 0.1–0.2% of a year's gross profit

## How I built the utilization number

TSMC reports shipments every quarter, but capacity only as a rounded annual figure. Most of the work was rebuilding that denominator, and proving it before using it.

- Collected 71 quarterly reports (2009Q1–2026Q3) and the 20-F annual reports; automated the extraction and cross-checked 210 prior-quarter pairs (2 differed, both explained)
- Matched quarterly shipments to the 20-F annual totals: 12 of 12 years within rounding
- Found why a simple shipments ÷ capacity ran 2.9 points high: the 20-F uses two definitions of capacity. Switched to ranges; the official value fell inside 6 of 6 years
- Split annual capacity into quarters with a straight-line method, tested on 16 quarters with known capacity: 2.0% average error, vs 3.7% for an equal split
- Built low and high utilization for 59 quarters (2012Q1–2026Q3), and reported readings above 100% as they came out
- Set an independent test in advance: match TSMC's own "higher / lower utilization" wording in at least 80% of quarters. Result: 72.5% (n = 40), a miss. Big moves (5% or more) matched 20 of 20; small moves 9 of 20

Every step, assumption and check: [METHOD.md](METHOD.md)

## Recommendations

1. **Plan +5% to +9.5%, around +7%.** The cost curve is flat inside this range, so the exact pick barely matters. For reference, TSMC actually added +2.1% to +11.8% a year in 2013–2025
2. **Pin down the real capacity number first.** My low and high estimates move the best answer from +2% to +12%. Inside TSMC, with the real figure, this range collapses
3. **Plan in wafers by process node, and include advanced packaging.** Capex dollars don't predict wafers, and the 2023 bottleneck was CoWoS packaging, which wafer utilization doesn't see
4. **Watch inventory days and big swings.** Inventory days rose before both dips (2018 and 2021–22). That is only 2 episodes, so it is a warning sign, not a tested rule

A one-page version for a planning lead: [reports/recommendations.md](reports/recommendations.md)

## Limits

- Utilization after 2020 is estimated, not official; quarter-to-quarter moves under about 5% are noise
- From 2021 on, utilization may read about 1 point high, because the 20-F counts capacity two ways
- 2026 capacity is extrapolated (±1 million wafers)
- Front-end wafers only: packaging capacity (CoWoS) is not counted
- The margin model has no prices, exchange rates or node mix, and under-predicted 2026 margin by about 7 points. The AI-era shift measures everything that changed from 2023, not the effect of AI alone
- The demand simulation draws on 13 real years, and 2021–22 demand was capped by capacity. It looks one year ahead only
- Customers leaving after a shortage, and price rises during one, are not modeled; they push the answer in opposite directions

## Files

| Path | What it is |
|---|---|
| `notebooks/01`–`06` | Extraction (01) and the analysis steps 1–4 (02–06) |
| `excel/utilization_build.xlsx` | Utilization built step by step: annual check, quarterly split, quarterly capacity and utilization |
| `excel/direction_test_labels.xlsx` | The direction test (72.5%) |
| `data/processed/` | Cleaned data; notebooks 02–06 read `tsmc_quarterly_utilization.csv` |
| `data/raw/` | Source reports: 71 Management Reports and 10 20-F filings (PDF) |
| `data/processed/checks/` | Helper scripts: text extraction from the PDFs, and the Excel -> CSV export |
| `figures/` | All charts |
| `reports/recommendations.md` | One-page recommendation |
| `METHOD.md` | Full method |

## How to run

```
pip install -r requirements.txt
cd notebooks
jupyter notebook
```

Run the notebooks in order, 01 to 06. Notebooks 02–06 read the CSVs in `data/processed/`, so they run without the PDFs; notebook 01 needs the 71 reports in `data/raw/management_reports/`.

**Data sources:** TSMC quarterly Management Reports (investor.tsmc.com); TSMC 20-F annual reports (SEC EDGAR).
