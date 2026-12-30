-- 01 Monthly totals and change from the previous observed month
WITH m AS (SELECT substr(Date,1,7) AS month, sum(Sales) AS revenue FROM sales GROUP BY 1)
SELECT *, revenue-lag(revenue) OVER (ORDER BY month) AS change FROM m ORDER BY month;

-- 02 Rank stores and show number of observed dates
WITH t AS (SELECT Store, sum(Sales) AS revenue, count(*) AS days FROM sales GROUP BY Store)
SELECT *, rank() OVER (ORDER BY revenue DESC) AS position FROM t ORDER BY position;

-- 03 Typical open day by store format
SELECT StoreType, avg(Sales) AS mean_sales, count(*) AS observations
FROM sales JOIN stores USING(Store) WHERE Open=1 GROUP BY StoreType;

-- 04 Promotional association
SELECT Promo, avg(Sales) AS mean_sales, count(*) AS observations FROM sales WHERE Open=1 GROUP BY Promo;

-- 05 Weekday patterns
SELECT DayOfWeek, avg(Sales) AS mean_sales FROM sales WHERE Open=1 GROUP BY DayOfWeek ORDER BY DayOfWeek;

-- 06 Public holidays including closures
SELECT StateHoliday, avg(Open) AS open_share, avg(Sales) AS mean_sales FROM sales GROUP BY StateHoliday;

-- 07 School holidays
SELECT SchoolHoliday, avg(Sales) AS mean_sales FROM sales WHERE Open=1 GROUP BY SchoolHoliday;

-- 08 Footfall on open days
SELECT Store, avg(Customers) AS mean_customers FROM sales WHERE Open=1 GROUP BY Store;

-- 09 Mean daily network sales
SELECT avg(total) AS average_daily FROM (SELECT Date,sum(Sales) AS total FROM sales GROUP BY Date);

-- 10 Prediction errors including stores with no test observations
SELECT s.Store, count(p.Prediction) AS evaluated, avg(abs(s.Sales-p.Prediction)) AS mae
FROM sales s LEFT JOIN predictions p USING(Store,Date) GROUP BY s.Store ORDER BY mae DESC;
