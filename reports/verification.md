# Reproducibility & Verification Report

**Date:** `2026-12-30`  
**Environment:** Windows PowerShell, `.\.venv\Scripts\python.exe` (`Python 3.14.3`)

---

## 1. Pre-Rebuild vs. Post-Rebuild Comparison

Before rebuilding, the idle Streamlit background server was stopped cleanly. `main.py` was then rerun (`exit code 0`), followed by `verify.py` (`exit code 0`).

### SQLite Row Counts & Total Revenue
| Check | First Real Build | Rebuild | Difference | Tolerance | Status |
|---|---:|---:|---:|---|---|
| `stores` table rows | 50 | 50 | 0 | Exact (`0`) | **PASS** |
| `sales` table rows | 45,812 | 45,812 | 0 | Exact (`0`) | **PASS** |
| `history` view rows | 45,812 | 45,812 | 0 | Exact (`0`) | **PASS** |
| `predictions` table rows | 9,450 | 9,450 | 0 | Exact (`0`) | **PASS** |
| `SUM(Sales)` (`sales`) | 250,843,188 | 250,843,188 | 0 | Exact (`0`) | **PASS** |

### Model Metrics (`outputs/metrics.csv`)
Numerical tolerance used for floating-point metrics: `rtol = 1e-9`, `atol = 1e-9`.

| Model | First Build MAE | Rebuild MAE | `|Δ MAE|` | First Build RMSE | Rebuild RMSE | `|Δ RMSE|` | Status |
|---|---:|---:|---:|---:|---:|---:|---|
| `Prediction` | 955.4406711028312 | 955.4406711028312 | `0.0` | 1367.681853498058 | 1367.681853498058 | `0.0` | **PASS** |
| `LastWeek` | 2078.766031746032 | 2078.766031746032 | `0.0` | 3077.7551003748817 | 3077.7551003748817 | `0.0` | **PASS** |

---

## 2. Automated Passes & Output Artifacts

- **`main.py` rebuild:** Exited with `0`; rebuilt `outputs/retail.db`, `outputs/model.joblib`, `outputs/run.txt`, and all derived tables/exports without errors.
- **`verify.py` check:** Exited with `0` (`PASS | SQLite joins, dates, weekly baseline, metrics, four tabs, store and early-date filters`).
- **SQLite export & EDA files check (all present and non-empty in `outputs/`):**
  - `query_01.csv` through `query_10.csv` (`10 / 10` files present)
  - `statistics.csv`, `correlation.csv`, `eda.png`, `metrics.csv`, `model.joblib`, `retail.db`, `run.txt` (`7 / 7` files present)
- **`README.md` reconciliation:** Confirmed all counts, revenue (`250,843,188`), and model metrics (`955.44` / `1,367.68` vs. `2,078.77` / `3,077.76`) in `README.md` match the rebuilt `outputs/retail.db` and `outputs/metrics.csv` with `0` discrepancies.

---

## 3. Failures & Non-Fatal Warnings

- **Automated check failures:** None (`0` failures).
- **Non-fatal warnings observed during execution:**
  1. `DeprecationWarning` on NumPy generic timedelta units (`main.py:68`, `verify.py:22`). Does not affect current outputs or exit codes.
  2. Matplotlib fallback warning (`WinError 5` access denied on the default local user matplotlib cache directory), causing Matplotlib to use a temporary cache folder inside the sandbox. `outputs/eda.png` still generated cleanly.
- **Missing optional portfolio artifacts:** `screenshots/` currently contains `0` files (`screenshots/overview.png` and `screenshots/model.png` have not been saved yet).

---

## 4. Manual Checks Not Verified Automatically

While `streamlit.testing.v1.AppTest` verified widget execution, metric updates, warning/info states, and zero exceptions across all four tabs, the following **human/browser checks** could not be verified programmatically:
1. Visual chart layout, legibility, axis formatting, and tooltip behavior in a live desktop browser (`Sales overview`, `Store analysis`, `Model performance`, `Business insights`).
2. End-to-end manual UI checklist in a live browser (`Clear all filters`, `Select one store`, `Filter by store type`, `Select Promotional`, `Select early training dates`, `Pick incompatible store and type`, `Clear filters again`).
3. Manual capture and visual inspection of `screenshots/overview.png` and `screenshots/model.png` (cropped to exclude private tabs/paths).
