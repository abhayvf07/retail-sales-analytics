# Retail Sales Analytics & Prediction

Use historical store sales to prioritize staffing reviews, benchmark store performance, and investigate high-error estimates. This local project uses **Python, SQLite, Pandas, NumPy, Matplotlib, Seaborn, scikit-learn, and Streamlit**. No database server, separate BI installation, or API key is required.

## Scope & Verified Findings

Analyzed the first **50 distinct Rossmann stores** (`Store` 1–50) across **942 dates** (`2013-01-01` to `2015-07-31`):
- **Data volume:** `1,017,209` source rows filtered to `45,812` cleaned store-days (`0` exact duplicates removed; `37,877` open store-days; `7,935` closed rows; `7,940` zero-sales rows; `0` missing competition distances).
- **Reconciled total sales:** **`250,843,188`** across SQLite (`sales`), SQL exports (`query_01.csv`, `query_02.csv`), and Pandas (`0` discrepancy).
- **Network & distribution metrics:** Mean daily network sales **`266,287.89`** across `942` observed dates; all-row median sales **`5,598.5`** (`std = 3,412.81`); open-day median **`6,217.0`** (`std = 2,547.65`); `Sales`–`Customers` Pearson correlation **`0.9270`**.
- **Top store & calendar associations:**
  - **Leading store:** **Store `25`** (`8,376,557` total sales over `942` days; `1,566.19` mean open-day customers).
  - **Highest open-day weekday:** **Monday (`DayOfWeek = 1`)** averaging **`7,902.13`** (`n = 6,191` open store-days); Sunday (`DayOfWeek = 7`) has `0` open rows out of `6,518`.
  - **Promotional association (open days):** Promotional days (`Promo = 1`) average **`7,931.56`** (`n = 16,995`) vs. regular days (`Promo = 0`) at **`5,557.24`** (`n = 20,882`) — a `+2,374.31` difference (association only, not causal lift).
  - **Public holidays (all rows):** `StateHoliday = 0` is `85.23%` open; `a` is `1.11%` open; Easter (`b`) and Christmas (`c`) are `0.00%` open.
- **Data coverage caveat:** `43` stores have full `942`-day coverage, while `7` stores (`13, 20, 22, 32, 36, 41, 46`) have `758` days each and are missing the exact `184`-day window from `2014-07-01` through `2014-12-31`.

## Model Comparison (Rolling Daily Backtest)

Evaluated on **`9,450` held-out store-days** (`2015-01-24` to `2015-07-31`, `0` excluded) after training on `36,362` earlier store-days (`2013-01-01` to `2015-01-23`):

| Model | Evaluated Rows | MAE | RMSE |
|---|---:|---:|---:|
| **Linear Regression (`Prediction`)** | 9,450 | **955.44** | **1,367.68** |
| **7-Day Lag (`LastWeek`)** | 9,450 | 2,078.77 | 3,077.76 |

- **Linear Regression** wins both metrics on this split (`-54.0%` MAE, `-55.6%` RMSE vs. `LastWeek`).
- This is a **rolling daily evaluation** on one chronological split (`182` of `189` test dates look back to `LastWeek` values observed inside the test window), **not** a fixed whole-week-in-advance forecast.

## Run on Windows

Open this folder in a PowerShell terminal with Python 3.12+ available (verified locally on Python 3.14.3). Download [Rossmann Store Sales](https://www.kaggle.com/competitions/rossmann-store-sales/data) and place `train.csv` and `store.csv` directly under `data/raw/`.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe smoke.py
.\.venv\Scripts\python.exe main.py
.\.venv\Scripts\python.exe verify.py
.\.venv\Scripts\python.exe -m streamlit run app.py
~~~

The smoke test creates a temporary synthetic dataset in isolation (`outputs/` is untouched). Only the last three commands use the real Rossmann inputs. Stop Streamlit with `Ctrl+C` before rebuilding. To refresh, run `main.py`, `verify.py`, and Streamlit again. No background job runs automatically.

## Method

1. **Clean & validate (`main.py`):** Select the first 50 distinct `Store` IDs in numeric order across all available dates. Check calendar weekday agreement, binary flags, `(Store, Date)` uniqueness, and non-negative `Sales`/`Customers`. Keep closed days and missing competition distances. Remove exact duplicates and reject conflicting keys.
2. **SQLite & SQL analysis (`analysis.sql`):** Rebuild `outputs/retail.db` with `stores`, `sales`, `predictions`, and a `history` view (`sales JOIN stores USING(Store)`). Run 10 SQL queries exported as `outputs/query_01.csv`–`query_10.csv` (covering monthly `LAG`, store `RANK`, `StoreType`/`Promo`/`DayOfWeek`/`StateHoliday`/`SchoolHoliday`/customers, daily network mean, and `predictions` `LEFT JOIN` MAE).
3. **Model training (`main.py`):** Fit a `LinearRegression` pipeline once on the earliest 80% of unique dates using one-hot encoded `Store`, `DayOfWeek`, `Month`, and `StateHoliday` plus `Year`, `Promo`, and `SchoolHoliday`. Exclude `Customers`, actual `Open` status, and same-day `Sales`. Clip negative predictions to `0` and save locally as `outputs/model.joblib`.
4. **Baseline & verification (`verify.py`):** Compare against `LastWeek` (same store `7` calendar days earlier) on identical eligible rows using MAE and RMSE, and validate the database, metrics, and all 4 dashboard tabs via Streamlit `AppTest`.
5. **Interactive dashboard (`app.py`):** Reads `outputs/retail.db` and dynamically recalculates metrics, charts, store rankings, model errors, and insights under `Store`, `Store type`, `Promotion`, and `Date range` filters.

## Reports & Screenshots

- [Exploratory SQL & Statistical Analysis](reports/analysis.md)
- [Model Validation & Evaluation Report](reports/model.md)
- [Executive Summary & Store Manager Actions](reports/executive-summary.md)
- [Resume Bullets](reports/resume.md)
- *Dashboard screenshots:* No `.png` files are currently saved in `screenshots/`. Save `screenshots/overview.png` and `screenshots/model.png` from the local dashboard to add visual previews.

## Limits

The first 50 stores are a convenience sample, and `7` of those stores lack `184` days (`2014-07-01`–`2014-12-31`). Sales measure revenue, not unit demand or profit. Promotion and weekday comparisons reflect historical associations rather than causal lift and can be influenced by store mix and calendar timing. Because `Open` is excluded from model features, closed store-days (`1,634` test rows) increase model errors and required clipping `882` negative raw predictions to `0`. This project evaluates one historical backtest split locally and does not claim live deployment or future-week forecasting.

## Portfolio

Keep raw and derived data private (`data/`, `outputs/`, `*.csv`, `*.db`, `*.joblib` are excluded via `.gitignore`) and follow the Kaggle dataset terms.
