# Executive Summary: Retail Sales Analytics & Prediction

**Scope:** Local historical analysis of the first **50 Rossmann stores** (`Store` 1–50) across **942 calendar dates** (`2013-01-01` to `2015-07-31`), using `45,812` cleaned store-days (`37,877` open; `7,935` closed) stored in SQLite (`outputs/retail.db`). All findings describe historical associations rather than causal effects, and no live deployment or future-week forecasting is claimed.

---

## 1. Data Coverage & Key Observations

- **Network volume (`outputs/retail.db`):** Total reconciled sales equal **`250,843,188`** (`266,287.89` mean daily network sales across `942` observed dates). Store-day sales have a median of **`5,598.5`** and standard deviation of **`3,412.81`** across all rows (`6,217.0` median and `2,547.65` std on the `37,877` open store-days).
- **Unequal store coverage:** `43` stores have full `942`-day coverage, while `7` stores (**`13, 20, 22, 32, 36, 41, 46`**) have **`758`** days each—all missing the exact **`184`-day** window from **`2014-07-01` to `2014-12-31`**. This lowers network totals in `2014-07`–`2014-12` (`43` reporting stores vs. `50`) and depresses cumulative revenue rankings for those `7` stores.
- **Leading store & traffic relationship:** **Store `25`** leads total revenue at **`8,376,557`** (`942` days) and highest footfall (`1,566.19` mean open-day customers). Across all store-days, `Customers` and `Sales` correlate strongly ($r = 0.9270$).
- **Calendar & promotion associations (open store-days):**
  - **Monday (`DayOfWeek = 1`)** has the highest open-day mean sales at **`7,902.13`** (`n = 6,191`), compared with Saturday at **`5,449.66`** (`n = 6,490`); Sunday (`DayOfWeek = 7`) has `0` open observations (`0 / 6,518`).
  - **Promotional days (`Promo = 1`)** average **`7,931.56`** (`n = 16,995`) vs. **`5,557.24`** on regular days (`n = 20,882`)—an observed difference of `+2,374.31`.
  - **Public holidays (all rows):** Non-holidays (`0`) are `85.23%` open; general public holidays (`a`) are `1.11%` open; Easter (`b`) and Christmas (`c`) are `0.00%` open.

---

## 2. Model Comparison (Rolling Daily Evaluation)

Trained once on `36,362` store-days (`2013-01-01`–`2015-01-23`) using pre-known features (`Store`, `DayOfWeek`, `Month`, `StateHoliday`, `Year`, `Promo`, `SchoolHoliday`) and evaluated on **`9,450`** held-out store-days (`2015-01-24`–`2015-07-31`, `0` excluded):

| Model | Evaluated Rows | MAE | RMSE |
|---|---:|---:|---:|
| **Linear Regression (`Prediction`)** | 9,450 | **955.44** | **1,367.68** |
| **7-Day Lag (`LastWeek`)** | 9,450 | 2,078.77 | 3,077.76 |

- **Result:** Linear Regression beats the 7-day lag baseline on both metrics (`-54.0%` MAE, `-55.6%` RMSE).
- **Evaluation scope:** Because `182` of the `189` test dates look back to `LastWeek` sales observed earlier inside the test window, this is a **rolling daily historical backtest** on one split—not a fixed whole-week-in-advance forecast.

---

## 3. Observations vs. Hypotheses & Uncertainty

| Topic | Verified Observation | Plausible Hypothesis (Unverified) | Key Uncertainty / Limitation |
|---|---|---|---|
| **Promo & Monday differences** | Promotional open days average `+2,374.31` higher sales than regular open days; Mondays average `7,902.13` vs. `5,449.66` on Saturdays. | Shoppers may consolidate weekend purchases onto Mondays (since Sundays are closed) and shift timing into promotional weeks. | Associations only—could reflect store mix, promotional scheduling on higher-demand weeks, or cannibalization rather than net causal lift. |
| **Store error concentration** | Linear model MAE varies from `2,301.73` (Store `35`) and `1,828.24` (Store `25`) down to `530.65` (Store `32`). | High-volume stores and stores with stronger promo sensitivity or irregular closures likely diverge from a single additive linear effect. | Model excludes `Open` status (`1,634` closed test rows have `670.40` MAE) and required clipping `882` negative raw predictions to `0`. |
| **2014 H2 gap** | `7` stores (`13, 20, 22, 32, 36, 41, 46`) have `0` rows from `2014-07-01` to `2014-12-31`, dropping monthly reporting stores from `50` to `43`. | Could reflect temporary store refurbishments, regional system outages, or sample truncation in the source extract. | Without operational logs, true store status during those `184` days is unknown; cumulative totals underestimate these `7` stores. |

---

## 4. Three Evidence-Based Actions for Store Managers

1. **Audit Monday and promotional shift coverage against hourly footfall before adjusting headcount.**  
   *Evidence:* Open-day sales peak on Mondays (`7,902.13` vs. `5,449.66` on Saturdays) and on promotional days (`7,931.56` vs. `5,557.24`), and `Customers` correlate strongly with `Sales` ($r = 0.9270$). High-traffic stores such as Store `25` (`1,566.19` mean open-day customers) and Store `4` (`1,321.75`) face the largest volume swings.  
   *Caution:* Verify local hourly customer arrival patterns and net margin before adding permanent labor hours, since promotional revenue differences are observational.

2. **Use the Linear Regression benchmark—rather than raw prior-week sales—to flag anomalous days, and manually screen closed dates and high-MAE stores.**  
   *Evidence:* The linear model reduces store-day MAE by `54.0%` (`955.44` vs. `2,078.77` for `LastWeek`), avoiding distortions when promotional weeks alternate or public holidays occur. Focus exception reviews on the highest-error stores (`Store 35` MAE `2,301.73`, `Store 25` MAE `1,828.24`, `Store 42` MAE `1,698.09`).  
   *Caution:* Because the model does not observe store `Open` status (`1,634` closed test days), managers must filter out scheduled closures when reviewing variance flags.

3. **Benchmark stores on open-day averages rather than raw cumulative sales when coverage or holidays differ.**  
   *Evidence:* `7` stores lack `184` days in `2014-07`–`2014-12` (`758` vs. `942` observed days), which pushes Store `36` down to `rank = 13` (`5,824,183`) despite strong daily sales, and public holidays close almost all stores (`1.11%` open on `StateHoliday = a`, `0.00%` on `b` and `c`).  
   *Caution:* This `50`-store subset is a convenience sample; verify full-network coverage before rolling out store-level KPI targets.
