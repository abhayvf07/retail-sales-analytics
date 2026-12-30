# Exploratory SQL & Statistical Analysis

**Scope:** First 50 Rossmann stores (`Store` 1–50) across `2013-01-01` to `2015-07-31` (`45,812` cleaned store-days; `942` observed calendar dates; `37,877` open store-days; `7,935` closed rows). All findings describe historical associations in this sample rather than causal effects.

---

## 1. SQL vs. Pandas Reconciliation

Total `Sales` reconciles exactly across SQLite, the SQL query exports, and Pandas (`0` discrepancy):

| Source | Total Sales |
|---|---|
| SQLite `SELECT SUM(Sales) FROM sales` | `250,843,188` |
| Pandas `df.Sales.sum()` | `250,843,188` |
| `outputs/query_01.csv` (sum across 31 months) | `250,843,188` |
| `outputs/query_02.csv` (sum across 50 stores) | `250,843,188` |

---

## 2. Core Descriptive Metrics

### Distribution of Sales & Customers (`outputs/statistics.csv`, `outputs/correlation.csv`)
- **All store-days (`n = 45,812`, including `7,935` closed rows):**
  - Mean sales: `5,475.49`
  - **Median sales (`50%`):** `5,598.5`
  - **Standard deviation of sales:** `3,412.81` (`variance = 11,647,244.83`)
  - Range: `0.0` to `25,737.0` (`25% = 3,718.75`, `75% = 7,603.0`)
  - Mean customers: `591.21`, median: `595.0`, std: `374.98`, max: `2,849.0`
- **Open store-days only (`Open = 1`, `n = 37,877`):**
  - Mean sales: `6,622.57`, median: `6,217.0`, std: `2,547.65` (note: `5` open rows have `Sales = 0`).
- **Sales–Customers correlation:** Pearson $r = 0.9270$ (`0.926991`), indicating a strong positive linear association between daily customer counts and daily sales across store-days.
- **EDA chart (`outputs/eda.png`):**
  - *Monthly sales:* Peaks in `2013-12` (`9,843,235`), drops sharply during `2014-07`–`2014-11` (`7,170,023`–`7,637,645`, when 7 stores are absent), and rebounds in `2014-12` (`8,881,397`) through `2015-07` (`8,984,048`).
  - *Open store-days histogram:* Right-skewed distribution concentrated around `4,000`–`8,000` with a long upper tail extending to `25,737`.

### Key Benchmarks from `outputs/query_01.csv`–`query_10.csv`
- **Leading store (`query_02.csv`, `query_08.csv`):** **Store `25`** leads total revenue at **`8,376,557`** across `942` observed days (`position = 1`), and also has the highest open-day footfall (`1,566.19` mean customers per open day).
- **Average daily network sales (`query_09.csv`):** **`266,287.89`** (`266,287.88535031845`), calculated by summing `Sales` across observed stores for each date first and averaging over the `942` observed dates (`250,843,188 / 942`).
- **Highest open-day weekday (`query_05.csv`):** **Monday (`DayOfWeek = 1`)** has the highest mean open-day sales at **`7,902.13`** (`n = 6,191` open store-days), followed by Tuesday (`6,801.49`, `n = 6,494`), Friday (`6,689.63`, `n = 6,240`), Wednesday (`6,474.97`, `n = 6,401`), Thursday (`6,466.65`, `n = 6,061`), and Saturday (`5,449.66`, `n = 6,490`). Sunday (`DayOfWeek = 7`) has `0` open rows out of `6,518` observations in this sample.
- **Promotion vs. regular open-day sales (`query_04.csv`):**
  - **Promotional (`Promo = 1`):** mean **`7,931.56`** across **`16,995`** open store-days
  - **Regular (`Promo = 0`):** mean **`5,557.24`** across **`20,882`** open store-days
  - Promotional open store-days are associated with **`+2,374.31`** higher mean sales (`+42.7%` relative to regular open store-days), which can also reflect calendar timing and store mix.
- **Public holiday opening rates (`query_06.csv`, all store-days including closed):**
  - **`0` (No public holiday):** `85.23%` open (`37,867 / 44,427` rows), mean sales `5,645.17`
  - **`a` (Public holiday):** `1.11%` open (`10 / 899` rows), mean sales `50.49`
  - **`b` (Easter holiday):** `0.00%` open (`0 / 300` rows), mean sales `0.00`
  - **`c` (Christmas):** `0.00%` open (`0 / 186` rows), mean sales `0.00`
- **Additional associations (`query_03.csv`, `query_07.csv`):**
  - *StoreType (open days):* Type `c` averages `7,402.38` (`n = 5,280`), Type `a` averages `6,531.18` (`n = 21,373`), and Type `d` averages `6,429.76` (`n = 11,224`).
  - *SchoolHoliday (open days):* `SchoolHoliday = 1` averages `6,896.66` (`n = 7,317`) vs. `6,556.95` on `SchoolHoliday = 0` (`n = 30,560`).

---

## 3. SQL Query Mechanics Explained on Real Output

### Monthly `LAG` (`query_01.csv`)
```sql
WITH m AS (SELECT substr(Date,1,7) AS month, sum(Sales) AS revenue FROM sales GROUP BY 1)
SELECT *, revenue-lag(revenue) OVER (ORDER BY month) AS change FROM m ORDER BY month;
```
- `LAG(revenue) OVER (ORDER BY month)` retrieves the prior observed month's total `Sales` in chronological order and subtracts it from the current month's `revenue`.
- **Real output behavior:** `2013-01` (`7,732,420`) has a blank (`NULL`) `change` because no preceding month exists. `2013-02` (`7,329,109`) shows `-403,311.0`, while `2013-12` (`9,843,235`) jumps `+1,527,308.0` over `2013-11` (`8,315,927`).
- Because `LAG` compares raw monthly sums without adjusting for store count or month length, `2014-07` (`7,637,645`) records a `-378,044.0` drop from `2014-06` (`8,015,689`) largely because 7 stores stop reporting during `2014-07`–`2014-12`.

### Store `RANK` (`query_02.csv`)
```sql
WITH t AS (SELECT Store, sum(Sales) AS revenue, count(*) AS days FROM sales GROUP BY Store)
SELECT *, rank() OVER (ORDER BY revenue DESC) AS position FROM t ORDER BY position;
```
- `RANK() OVER (ORDER BY revenue DESC)` assigns each store's cumulative-sales rank (`1` = highest), paired with `days` (`COUNT(*)`) so coverage differences remain visible.
- **Real output behavior:** Store `25` is `position = 1` (`8,376,557` over `942` days), Store `42` is `position = 2` (`7,928,768`, `942` days), and Store `32` is `position = 50` (`2,526,117`, `758` days). Notably, Store `36` ranks `13` (`5,824,183`) despite having only `758` days of data (`184` fewer days than `942`-day stores).

### Prediction `LEFT JOIN` (`query_10.csv`)
```sql
SELECT s.Store, count(p.Prediction) AS evaluated, avg(abs(s.Sales-p.Prediction)) AS mae
FROM sales s LEFT JOIN predictions p USING(Store,Date) GROUP BY s.Store ORDER BY mae DESC;
```
- `LEFT JOIN` retains every row from `sales` (`45,812` rows across train and test), attaching `predictions` only where `(Store, Date)` falls in the held-out evaluation window (`2015-01-24` to `2015-07-31`); all `36,362` training rows receive `NULL` for `p.Prediction`.
- SQLite's `count(p.Prediction)` and `avg(abs(s.Sales - p.Prediction))` ignore `NULL`s, so `evaluated` and `mae` summarize only matched test rows while keeping every store in the result set—even if a store had `0` test observations (`evaluated = 0`, `mae = NULL`).
- **Real output behavior:** All `50` stores appear in the test period with `evaluated = 189` each (`50 × 189 = 9,450` predictions), with linear-model MAE ranging from `2,301.73` (Store `35`) down to `530.65` (Store `32`).

---

## 4. Data Coverage Flags & Caveats

- **Network-level calendar completeness:** All `942` calendar days from `2013-01-01` through `2015-07-31` appear at the network level (`0` missing network dates), and all `31` months contain their full count of calendar days (`28`, `30`, or `31` days).
- **Incomplete store coverage in 6 months (`2014-07` through `2014-12`):** Only `43` of `50` stores are present in `2014-07`, `2014-08`, `2014-09`, `2014-10`, `2014-11`, and `2014-12` (`1,290`–`1,333` rows per month vs. `1,400`–`1,550` rows when all `50` stores report).
- **Missing dates & unequal store coverage:**
  - `43` stores have complete `942`-day coverage (`2013-01-01` to `2015-07-31`).
  - `7` stores (**Stores `13, 20, 22, 32, 36, 41, 46`**) have only **`758`** rows each—every one of these 7 stores is missing the exact **`184`-day** span from **`2014-07-01` through `2014-12-31`**.
- **Analytical impact:** Monthly `LAG` comparisons entering (`2014-07`) and exiting (`2015-01`) the 43-store gap, as well as store `RANK` totals for the 7 shorter-coverage stores, are directly affected by missing store-days rather than pure demand shifts.
- **Association-only caveat:** All comparisons (promotions, weekdays, store types, school holidays, customer correlation) reflect observed historical associations in these 50 stores, not causal effects.
