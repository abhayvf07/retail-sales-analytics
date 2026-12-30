# Abhay’s three-hour build guide

Use one Antigravity conversation in the extracted retail-sales folder. Each quoted block is a separate prompt. The source is already written. Ask the agent to run, inspect and fix it in place. Use Windows PowerShell for fallback commands in README.md. The time targets assume a working internet connection and Python installation.

## 00:00–00:15 | Open the project and get the data

**You** — Extract the ZIP. In Antigravity open the folder containing main.py and app.py. Visit [Rossmann on Kaggle](https://www.kaggle.com/competitions/rossmann-store-sales/data), sign in and accept terms if requested. Extract the download separately. Copy train.csv and store.csv into data/raw. Avoid nested folders and names like train (1).csv. Skip test.csv. If access takes time, start the next step while waiting.

**Prompt 1**

> Inspect the current folder without changing it. Confirm that main.py, app.py, analysis.sql, requirements.txt, verify.py and smoke.py exist. Check installed Python versions and Git on Windows. Inspect only the headers of data/raw/train.csv and store.csv if present. Report missing inputs. Use this existing SQLite and Streamlit implementation throughout. Never substitute synthetic data for real results, overwrite raw inputs, add unrelated tools or publish anything.

**Check** — The correct project folder is open. Only the two Kaggle files belong in data/raw. No password or .env is needed.

## 00:15–00:35 | Environment and first test

**You** — Review the install command. If Python is missing, install Python 3.12 from python.org and reopen the terminal.

**Prompt 2**

> Create .venv with Python 3.12 if available, otherwise use a compatible Python 3.11 or 3.13. Use the Windows .venv Python executable explicitly for all further commands. Install requirements.txt, run pip check, then run smoke.py. Fix installation or compatibility errors minimally. Do not modify the expected checks to force a pass. Report the actual exit status, Python version and test results. The temporary synthetic test must stay separate from the portfolio.

**Check** — Look for PASS after the synthetic run. If package installation fails, use the error prompt below. No permanent dashboard data should come from this test.

## 00:35–00:55 | Clean real data and build SQLite

**You** — Verify that both CSVs are extracted before starting. This step runs the whole pipeline once. The next steps examine its results.

**Prompt 3**

> Run main.py using .venv on my real Rossmann inputs. Inspect outputs/run.txt and retail.db. Report original rows, selected rows, exact duplicates removed, cleaned rows, stores, first and last dates, missing competition distances, closed rows and zero-sales rows. Check that store-date keys are unique and history joins preserve the sales row count. Confirm that there are 50 stores or explain why. If errors occur, show the reason and fix the code without inventing records. Never change the raw files.

**Check** — Open outputs/run.txt. The selected count less exact duplicates should equal clean rows. If main.py failed, resolve it before moving on.

## 00:55–01:15 | SQL and exploratory analysis

**You** — Open analysis.sql and outputs/eda.png. Read queries 01, 02, 04 and 10. Learn which ones use joins, window functions and open-day filters.

**Prompt 4**

> Inspect the ten SQLite query exports, statistics.csv, correlation.csv and eda.png. Reconcile total sales between SQL and Pandas. Explain monthly LAG, store RANK and the prediction LEFT JOIN using real output. Write reports/analysis.md with actual values for the leading store, average daily network sales, highest open-day weekday, promo and regular means with counts, and holiday opening rates. Include the median and standard deviation of sales. Flag incomplete months, missing dates and unequal store coverage. Describe associations only. Do not commit raw rows.

**Check** — Average daily network sales means sum sales for each date first, then average those totals. Promo comparisons use open store-days.

## 01:15–01:35 | Validate machine learning

**You** — Open outputs/metrics.csv. Identify which model has lower MAE. A stronger baseline is a valid finding.

**Prompt 5**

> Run verify.py on this actual build. Check that training precedes testing across all stores, customers and same-day sales are excluded, preprocessing is fitted on training only, and the seasonal comparison uses the same store exactly seven calendar days earlier. Independently count eligible test rows. Reload only our locally generated model.joblib and compare its clipped predictions against several matching database records. Write reports/model.md with train and test dates, excluded rows, MAE and RMSE for both models, limitations and the honest winner per metric. Explain the difference between rolling daily evaluation and forecasting a whole week in advance.

**Check** — Both models must have the same evaluation count. The prior week can include a previously observed test day. This is not a fixed seven-day-ahead forecast.

## 01:35–02:05 | Launch and inspect the dashboard

**Prompt 6**

> Start the existing app with .venv Python using -m streamlit run app.py in a separate terminal. Return the actual local URL. Check startup logs. Explain what the four tabs measure. If you cannot open a browser, use AppTest and identify manual checks. If a chart or filter fails, fix the smallest relevant part, rerun verify.py and preserve the original model.

**You** — Open the URL printed by Streamlit. Check each tab.

| Action | Expected behavior |
|---|---|
| Clear all filters | Sales total matches SQL, model errors match metrics.csv |
| Select one store | Store card reads 1 and ranking shows that store |
| Filter by store type | Only matching stores contribute |
| Select Promotional | Only promotion rows contribute and two-group comparison disappears |
| Select early training dates | Sales remain visible and prediction tab explains missing results |
| Pick incompatible store and type | Friendly empty selection message |
| Clear filters again | Original totals return |

Save a full overview screenshot and a model screenshot in screenshots/overview.png and screenshots/model.png using Win + Shift + S. Crop private tabs and personal paths. Leave the app open until finished checking.

## 02:05–02:25 | Business story and README

**You** — Confirm that screenshots are readable. Decide which finding you can explain most confidently.

**Prompt 7**

> Use the verified database, reports and actual screenshots to finish README.md and create reports/executive-summary.md. Include scope, data coverage, model comparison and three evidence-based actions for store managers. Separate observations from hypotheses and include uncertainty. Link existing screenshots using relative paths. Preserve setup and limitations. Write three concise resume bullets in reports/resume.md with measured results only. Do not claim deployment, causal lift, Power BI, PostgreSQL or future-week forecasting.

**Check** — Each claim must trace to a number, chart or working feature. Do not use the synthetic test numbers.

## 02:25–02:45 | Reproducibility and buffer

**You** — Stop Streamlit in its terminal with Ctrl+C. Close any database viewer before rebuilding.

**Prompt 8**

> Record current SQLite row counts, total sales and both models’ metrics. Run main.py again and then verify.py. Compare counts, revenue and metrics to the first real build using an appropriate numerical tolerance. Check that all ten SQL exports and EDA files exist. Write reports/verification.md listing actual passes, failures and any manual checks you could not verify. Reconcile README figures if necessary. Do not silently skip failures.

**Check** — Counts should stay fixed across runs. Fix failures before publishing. Use this time for setup delays if needed.

## 02:45–03:00 | GitHub and interview preparation

**Prompt 9**

> Review .gitignore and show which files Git would track. Exclude data, outputs, environments, secrets, raw extracts, private paths and model binaries. Check screenshot links. Do not commit, push or create a remote. Give me a 45-second walkthrough using only verified facts and five interview questions about the code.

**You** — Create an empty GitHub repository named retail-sales-analytics if desired. Open the project terminal. For a new local repository run the first block. Inspect the staged files before continuing.

~~~powershell
git init
git add .
git diff --cached --name-only
~~~

If files are safe to publish, replace YOUR_USERNAME below. If a remote already exists, inspect git remote -v first.

~~~powershell
git commit -m "Build retail sales analytics and prediction dashboard"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/retail-sales-analytics.git
git push -u origin main
~~~

Verify the README and screenshots on GitHub. A GitHub repository hosts source code. It does not host a running Streamlit app by itself.

## Troubleshooting prompt

> Read the first failing command and full traceback. Confirm the working directory, .venv interpreter, package versions and exact input paths. Reproduce the failure, apply the smallest fix, rerun the failed command and report evidence. Do not delete inputs, relax validations, hide exceptions or fabricate metrics. If a local action is needed, give me exact Windows steps.

If your deadline slips, keep the working pipeline, model comparison, interactive dashboard and concise README. Defer extra reports and cosmetic edits. Never replace the Rossmann input with synthetic numbers on your resume.
