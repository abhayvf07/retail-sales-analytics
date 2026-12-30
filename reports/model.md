# Model Validation & Evaluation Report

**Build verified:** `outputs/retail.db`, `outputs/model.joblib`, and `outputs/metrics.csv`  
**Verification script:** `.venv\Scripts\python.exe verify.py` exited with code `0` (`PASS | SQLite joins, dates, weekly baseline, metrics, four tabs, store and early-date filters`).

---

## 1. Chronological Split & Row Counts

- **Distinct dates in dataset:** `942` (`2013-01-01` through `2015-07-31`)
- **Split rule (`main.py`):** Earliest `80%` of unique dates (`int(0.8 * 942) = 753` dates) form training; remaining dates (`dates[753] = 2015-01-24` onward) form testing.
- **Training window:** `2013-01-01` to `2015-01-23` (`753` dates, **`36,362`** rows)
- **Testing window:** `2015-01-24` to `2015-07-31` (`189` dates, **`9,450`** rows across `50` stores)
- **Excluded test rows (missing `Date - 7 days`):** **`0`** (all `9,450` test rows independently matched a prior-week observation for the same `Store` exactly `7` calendar days earlier; eligible test rows = **`9,450`**).
- **Per-store temporal ordering check:** Verified across all `50` stores that `max(train.Date) < min(test.Date)` holds for every store (`True` for `50 / 50` stores).

---

## 2. Leakage & Preprocessing Audit

- **Excluded post-event / target columns:** Inspected `model.joblib` (`feature_names_in_`) and `main.py`. The pipeline uses only `7` pre-known features:
  - Categorical (`OneHotEncoder`): `Store`, `DayOfWeek`, `Month`, `StateHoliday`
  - Numeric (`passthrough`): `Year`, `Promo`, `SchoolHoliday`
  - `Customers`, actual `Open` status, and same-day `Sales` are **excluded**.
- **Training-only preprocessing:** `ColumnTransformer` (`OneHotEncoder(handle_unknown="ignore")`) and `LinearRegression` are wrapped inside `sklearn.pipeline.make_pipeline` and fitted solely on `train[FEATURES]` (`36,362` rows). Learned encoder category counts match training (`[50, 7, 12, 4]`).
- **7-day lag baseline check (`LastWeek`):** Independently verified against `sales` indexed by `(Store, Date - 7 days)` across all `9,450` rows (`np.allclose` passed with `0` mismatches).
- **Prediction clipping:** `np.maximum(0, model.predict(...))` clipped `882` negative raw predictions (minimum raw value `-2,821.68`) to `0.0`, leaving `0` negative values in `outputs/retail.db`.

---

## 3. Reloaded `model.joblib` vs. SQLite `predictions` Spot Check

Reloaded `outputs/model.joblib` directly, recomputed clipped predictions on the `9,450` test records, and compared against `outputs/retail.db`:
- **Maximum absolute difference across all `9,450` records:** `0.0`

Sample matching records:

| Store | Date | Actual Sales | DB `Prediction` | Reloaded Clipped `Prediction` | `LastWeek` |
|---:|---|---:|---:|---:|---:|
| 1 | 2015-01-24 | 4,840 | 3,757.291068 | 3,757.291068 | 5,255 |
| 1 | 2015-01-26 | 4,781 | 7,136.275056 | 7,136.275056 | 3,721 |
| 1 | 2015-02-13 | 4,726 | 3,822.751892 | 3,822.751892 | 5,022 |
| 1 | 2015-05-04 | 5,591 | 7,450.283040 | 7,450.283040 | 5,575 |
| 50 | 2015-07-31 | 5,729 | 5,955.830461 | 5,955.830461 | 3,682 |

---

## 4. Model Comparison (`outputs/metrics.csv`)

Both models are evaluated on the exact same **`9,450`** held-out store-days (`2015-01-24` to `2015-07-31`). Lower error is better.

| Model | Evaluated Rows | MAE | RMSE |
|---|---:|---:|---:|
| **Linear Regression (`Prediction`)** | 9,450 | **955.44** (`955.440671`) | **1,367.68** (`1,367.681853`) |
| **7-Day Lag (`LastWeek`)** | 9,450 | 2,078.77 (`2,078.766032`) | 3,077.76 (`3,077.755100`) |

- **Honest winner per metric:**
  - **MAE:** **Linear Regression (`Prediction`)** wins (`955.44` vs. `2,078.77`, lower by `1,123.33` or `54.0%`).
  - **RMSE:** **Linear Regression (`Prediction`)** wins (`1,367.68` vs. `3,077.76`, lower by `1,710.07` or `55.6%`).

---

## 5. Rolling Daily Evaluation vs. Whole-Week-in-Advance Forecasting

- **What this evaluation actually measures (rolling daily evaluation):**
  - The linear model scores each date independently using known calendar and promotional attributes (`Store`, `DayOfWeek`, `Month`, `StateHoliday`, `Year`, `Promo`, `SchoolHoliday`).
  - The `LastWeek` baseline uses observed sales from `Date - 7 days`. Out of the `189` test dates (`2015-01-24` to `2015-07-31`), only the first `7` dates (`2015-01-24`–`2015-01-30`) look back into the training window; the remaining `182` test dates (`2015-01-31`–`2015-07-31`) look back at sales already observed earlier inside the test window.
- **How this differs from forecasting a whole week in advance:**
  - A fixed 7-day-ahead forecast issued at a weekly origin must generate an entire future week before any outcomes from that week are observed, and must handle uncertainty in promotional execution, unexpected store closures, and multi-horizon drift without updating on intermediate test days. Therefore, this backtest should be interpreted as a historical daily backtest over one split, not a live multi-week production forecast.

---

## 6. Key Limitations

1. **Additive linear structure:** One-hot encoding `Store`, `DayOfWeek`, `Month`, and `StateHoliday` with linear `Year`, `Promo`, and `SchoolHoliday` cannot capture store-specific promotional uplift, weekday-by-store interactions, or non-linear seasonal trends.
2. **Closed-day predictions & clipping:** Because `Open` is excluded as a predictor, the model predicts non-zero values on some closed store-days (`1,634` of `9,450` test rows have `Open = 0`, where linear-model MAE is `670.40`, compared with `1,015.03` on open test rows) and produced `882` negative raw values that required clipping to `0`.
3. **Promo-alternating baseline sensitivity:** Rossmann promotions often run on alternating weeks; `LastWeek` compares a promotional week directly against a non-promotional prior week (and vice versa) or a holiday closure against a regular week, which inflates `LastWeek` MAE/RMSE.
4. **Sample & split constraints:** Evaluates only the first `50` stores over one chronological `80/20` split (`7` stores also lacked `184` training days in `2014-07`–`2014-12`). Metrics measure revenue error, not unit demand or inventory cost.
