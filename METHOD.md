# Method: rebuilding TSMC's utilization, step by step

This is the full version of "How I built the utilization number" in the [README](README.md): every step, assumption and check, in the order I did them.

## 1. Is TSMC really running full?

TSMC keeps adding capacity. I wanted to know whether its fabs are actually running full, and if not, what overbuilding or underbuilding costs it. That comes down to three numbers: wafers shipped and total capacity give utilization; gross margin shows how busy the fabs need to be to make money.

- Shipments: reported every quarter in TSMC's Management Reports (2009Q1–2026Q3); converted the older 8-inch units to 12-inch equivalents (÷ 2.25)
- Capacity: reported quarterly only through 2012Q4; after that, only a rounded annual figure in the 20-F
- Official utilization: annual only, 2012–2020 (81%–97%)
- Since FY2021: no official utilization. The SEC dropped the 20-F table that carried it, so TSMC no longer reports it

From 2021 on, nobody publishes TSMC's utilization. That is the number I had to rebuild.

## 2. Getting the reports

Everything in this project comes from TSMC's own public filings, so anyone can check it. I collected every quarterly Management Report from 2009Q1 to 2026Q3, plus the 20-F annual reports.

- Collected 71 quarterly Management Reports from TSMC's investor site with a browser automation tool, run at normal browsing speed; the site blocks bulk scrapers, and I did not try to get around that
- Pulled the 20-F annual reports from SEC EDGAR, the SEC's public filing database
- Checked all 71 files: each one is a valid PDF, and the quarter printed on page 1 matches the file name

## 3. Pulling the numbers out of 71 PDFs

Copying 71 quarters by hand would be slow and full of typos, so I automated the extraction: a script reads the summary table on page 1 of each report. TSMC's labels and units changed over 17 years, so I didn't trust the output until it checked out against itself.

- Extracted wafer shipments, revenue, gross margin, operating margin, inventory days and revenue mix by process node for all 71 quarters (`notebooks/01`)
- Read the unit from each row's label instead of guessing it from the year; left a cell blank when a value was missing, never filled it in
- Cross-checked 210 pairs: each report also shows the prior quarter, so I compared that column with the previous report. 2 of 210 differed, and both had a known cause:
  - 2013: Taiwan switched accounting standards (TIFRS), and 2012 revenue was restated by 0.1%
  - 2014: shipments switched from 8-inch to 12-inch units; 3,868 ÷ 2.25 = 1,719, which confirmed the conversion factor
- Output: `data/processed/tsmc_quarterly.csv`, 71 quarters, no gaps in the core fields

## 4. Checking the program against a second source

The cross-check in step 3 only compares TSMC's quarterly reports with each other. Before building anything on these numbers, I checked them against a different document, by hand.

- Summed the 4 quarters of shipments for each year in Excel and compared the total with the annual figure in the 20-F
- Result: all 12 years (2014–2025) matched within rounding; the gaps ran from −0.089 to +0.049 million wafers, both above and below zero, the pattern rounding leaves

## 5. Why my first utilization numbers ran high

With shipments confirmed, I tried the simplest version first: annual shipments ÷ the annual capacity in the 20-F. Before using it, I tested it against the years where TSMC still published the answer.

- Compared it with official utilization for 2015–2020: my number was higher in all 6 years, by 2.9 points on average
- Ruled out rounding: rounding errors go both ways, and these all pointed up
- Found the cause in the 20-F itself: official utilization counts capacity that partners VIS and SSMC commit to TSMC, while the "annual capacity" figure covers only TSMC's own fabs. Same filing, two definitions
- Switched to a range instead of a single number, using the rounding limits of the capacity figure and adjusting down about 1 point for the definition gap. The official value fell inside the range in 6 of 6 years
- Flagged a limitation instead of quietly correcting it: from 2021 on, my utilization may still run about 1 point high
- First result: 2021–22 ran at or near 100%, but 2023–24 came in around 72–77%, lower than 2019's 81%, in the middle of the AI boom

## 6. Splitting annual capacity into quarters

Annual numbers are too few to model with, so I needed quarterly capacity, and TSMC has only reported it annually since 2013. Any split method would need proof before I used it, and getting it wrong would be costly: a capacity estimate 10% off moves utilization by about 8 points, the size of the whole 2019 downturn (91% to 81%).

- Built an answer key: copied the actual quarterly capacity for 2009Q1–2012Q4 (16 quarters) by hand from the old reports. The point was not to analyze 2009; it was to test the split method on quarters where the answer is known
- Tested 2 ways to split each year into 4 quarters:

| Method | Average error (MAPE) | Worst quarter |
|---|---|---|
| Equal split: annual ÷ 4 | 3.69% | 10.38% |
| Straight line between the mid-points of neighboring years | 2.01% | 5.35% |

- Chose the straight-line method: lower error, and more accurate in 11 of 16 quarters
- Noted where it breaks: turning points. In 2009, when the financial crisis froze expansion, the line kept climbing. Turning points are also exactly where planners care most, so this is listed as a limitation

## 7. Quarterly utilization, with honest ranges

With a tested split method, I could build quarterly capacity and utilization for 59 quarters (2012Q1–2026Q3). Since 2021, TSMC gives annual capacity only as a rounded "approximately" figure, so I carried a low and a high estimate instead of pretending to know the exact number.

- Built low and high capacity lines for every quarter; they are identical through 2020Q2 and split from 2020Q3, when the rounded years begin
- Made 2 assumptions and wrote both down:
  - 2011 capacity (needed for early 2012): applied the 2012 ratio between TSMC's two capacity definitions (1.02) back one year
  - 2026 capacity (no 20-F yet): 2025 plus the average annual increase of 2021–2025 = 18.4 million wafers, ±1 million. The ±1 is wide on purpose, because 2026 is pure extrapolation
- Reported readings above 100% as they came out (2014Q3–2015Q1, 2021–22, 2026Q2–Q3). Raising 2026 capacity to match shipments would have been circular: using shipments to estimate the number that shipments are divided by. A reading above 100% means the capacity estimate is too low, not that fabs ran past full

## 8. A sanity check, and why it is weak

Before trusting the quarterly numbers, I checked that they add back up to the official annual figures. This only catches formula mistakes: for 2012–2020, annual capacity was itself derived from the official utilization, so the check is almost guaranteed to pass.

- Averaged the 4 quarters of each year for 2012–2020 and compared with official utilization: all 9 years within ±0.8 points
- Caught one silent error along the way: a blank cell for 2019Q4 made Excel average only 3 quarters, with no warning
- Did not count this as evidence the method works; the real test is in step 9

## 9. The real test: I set a pass mark, and missed it

I needed a check that is independent of my own numbers. TSMC's quarterly reports explain each change in gross margin, and they often say utilization was "higher" or "lower" than the prior quarter. That is TSMC's own word on the direction, for quarters where it publishes no utilization number.

- Set the rules before looking at any results: pass = my estimated direction matches TSMC's wording in at least 80% of quarters; a miss gets explained, never fixed by tuning the method
- Tagged the commentary for 58 quarters (2012Q2–2026Q3) as higher, lower or not stated, using tagging rules also written in advance: 23 higher, 17 lower, 18 not stated, so n = 40
- Result: 29 of 40 = 72.5%. Below the bar. Reported as a miss
- Looked at the misses afterward: every one of the 11 was a quarter where shipments moved less than 5%. Quarters with moves of 5% or more matched 20 of 20; smaller moves matched 9 of 20, close to a coin flip
- Likely reason: my capacity estimate has about 2% error (step 6), as large as these small moves, so their direction gets lost in the noise
- What I take from it: the direction of big swings can be trusted; small ones cannot. The 5% line was found after seeing the results, so it is a hypothesis to test on future quarters, not a rule
