# Recommendations: how much capacity should TSMC add next year?

*One page for a capacity-planning lead. Built only from TSMC's public reports (71 quarterly Management Reports, 2009Q1–2026Q3, and the 20-F). Last updated 2026-10-24 PDT.*

![Summary](../figures/00_summary.png)

## The answer in one line

**Plan +5% to +9.5% capacity for next year, centred around +7%. Before arguing about the exact number, pin down the real capacity figure, because that one number moves the answer more than anything else.**

---

## R1 · Plan +5% to +9.5%, around +7%

| evidence | number | where |
|---|---|---|
| Where a shortfall and idle fabs are **equally likely** | +9.5% | notebook 04 |
| Where the **expected cost is lowest** (newsvendor rule) | +6.75% to +7.0% | notebook 06 |
| Cost of one unshipped wafer vs one wafer of capacity for a year | NT$192–236k vs NT$41k (5–6×) | notebook 06 |
| Extra cost of choosing +5% or +9.5% instead of +7% | NT$1–7 bn, about 0.1–0.2% of a year's gross profit | notebook 06 |
| What TSMC actually added each year, 2013–2025 | +2.1% to +11.8% (2025: +3.6%) | notebook 04 |

**Why a range, not a point:** the cost curve is flat between +5% and +9.5%, so the exact pick inside the range barely matters. A single "optimal" number would look precise but isn't.

**What would move it:**
- up: a competitor (Samsung, Intel) becomes a real option, so customers who can't get wafers leave
- down: TSMC can raise prices during a shortage and win some profit back, as it did in 2021–22

## R2 · Pin down the real capacity number first

| our capacity estimate | best add (notebook 06) | risks cross at (notebook 04) |
|---|---|---|
| high (start utilization 89%) | +2.0% | +4.5% |
| **middle** | **+7.0%** | **+9.5%** |
| low (start utilization 98%) | +12.0% | +14.8% |

TSMC stopped publishing utilization after 2020, so ours is back-solved from shipments and the 20-F's rounded capacity. The low–high gap moves the answer by about 10 points, more than the demand uncertainty does. **Inside TSMC, with the real number, this range collapses.** That's the single most valuable input.

## R3 · Count capacity in wafers by node, and include packaging

- **Dollars don't predict wafers.** Capex vs capacity added: correlation about 0 at 0, 1 or 2 years' lag (notebook 05).
- **A dollar buys 3.7× less new capacity:** last year's capex per wafer of capacity added went from US$10k (2013–17) to US$37k (2022–25).
- **Dividing all capex by new wafers overstates the cost of new capacity.** Done that way, every capacity add since 2013 would have lost money even at full use, yet gross profit per wafer went from NT$39k to NT$152k (notebook 06). Much of capex likely buys node upgrades (same wafer count, higher price per wafer), packaging and overseas fabs.
- **The 2023 bottleneck wasn't where we measured.** Front-end wafer utilization was 72–74% while CoWoS packaging was sold out.

So plan in wafers per node (N3, N2, …) plus packaging capacity, not in total wafers or total dollars.

## R4 · Watch inventory days and big swings, not small wiggles

- **Inventory days rose before both dips.** TSMC's own inventory days climbed from 83 (2021Q1) to 95 (2022Q2) while fabs were still above 100%; utilization then fell below 80% for **8 quarters in a row** (2023Q2–2025Q1), and inventory days peaked at **99** in 2023Q2. Before 2019's dip, inventory days had also risen (63 → 74 in 2018). *Two episodes only: a warning sign to watch, not a tested rule.*
- **Trust big moves, not small ones.** When quarterly shipments moved 5% or more, our utilization direction matched TSMC's own wording 20 / 20 times. Under 5%, only 9 / 20. Overall 29 / 40 = 72.5%, below the 80% bar we set beforehand, so we report it as a miss.

---

## Limits (all in one place)

1. **Utilization is estimated**, not official, after 2020. Quarter-to-quarter moves under about 5% are noise.
2. After 2021, utilization may read **about 1 point high**: the 20-F's capacity sentence and its utilization footnote count capacity differently.
3. **2026 capacity is extrapolated** (±1 million wafers).
4. **Front-end wafers only.** No CoWoS or other packaging.
5. The margin model has **no prices, exchange rates, depreciation or node mix**. It under-predicted 2026 margin by about 7 points.
6. The AI-era dummy absorbs everything that changed from 2023. It does **not** mean "AI caused +12.6 points".
7. Monte Carlo: demand dice are **13 real years**, and 2021–22 were capped by capacity (true demand was higher). One year ahead only.
8. Costs per wafer are **averages across all nodes**. Depreciation includes a little non-factory depreciation, and idle fabs also pay people and power (not counted).
9. Customers leaving after a shortage, and price rises during one, are **not modelled** (they push the answer in opposite directions).

## Where each number comes from

| step | question | notebook |
|---|---|---|
| 0 | Rebuild utilization from 71 reports | `01_extract_management_reports.ipynb`, Excel `excel/utilization_build.xlsx` |
| ① | How busy were the fabs? | `02_utilization_time_series.ipynb` |
| ② | What is a point of utilization worth? | `03_margin_regression.ipynb` |
| ③ | How much to add, given uncertain demand? | `04_capacity_monte_carlo.ipynb` |
| ④ | Does capex tell us capacity? | `05_capex_vs_capacity.ipynb` |
| ③+ | Which mistake costs more? | `06_shortage_vs_idle_cost.ipynb` |

Every rule (pass bars, models, assumptions) was written down before running. The full method is in [METHOD.md](../METHOD.md).
