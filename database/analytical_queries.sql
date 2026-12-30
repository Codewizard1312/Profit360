-- Profit360 analytical query library. Synthetic data, normalized USD. Each SELECT is standalone.

-- 01. Monthly P&L
SELECT * FROM v_monthly ORDER BY year,month;

-- 02. Annual growth and profit growth
WITH y AS (SELECT year,SUM(revenue) rev,SUM(operating_profit) op FROM v_monthly GROUP BY year) SELECT *,rev/NULLIF(LAG(rev) OVER(ORDER BY year),0)-1 revenue_yoy,op/NULLIF(LAG(op) OVER(ORDER BY year),0)-1 profit_yoy FROM y;

-- 03. Monthly year-over-year revenue
SELECT *,revenue/NULLIF(LAG(revenue,12) OVER(ORDER BY year,month),0)-1 yoy FROM v_monthly;

-- 04. Monthly month-over-month profit
SELECT *,operating_profit/NULLIF(LAG(operating_profit) OVER(ORDER BY year,month),0)-1 mom FROM v_monthly;

-- 05. Trailing twelve-month revenue
SELECT year,month,SUM(revenue) OVER(ORDER BY year,month ROWS BETWEEN 11 PRECEDING AND CURRENT ROW) trailing_revenue FROM v_monthly;

-- 06. Trailing three-month operating profit
SELECT year,month,AVG(operating_profit) OVER(ORDER BY year,month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) profit_3m FROM v_monthly;

-- 07. Year-to-date financials
SELECT year,month,SUM(revenue) OVER(PARTITION BY year ORDER BY month) ytd_revenue,SUM(operating_profit) OVER(PARTITION BY year ORDER BY month) ytd_profit FROM v_monthly;

-- 08. Quarterly P&L
SELECT year,quarter,SUM(revenue) revenue,SUM(operating_profit) operating_profit FROM v_sales GROUP BY year,quarter ORDER BY year,quarter;

-- 09. Annual revenue CAGR
WITH y AS (SELECT year,SUM(revenue) rev FROM v_monthly GROUP BY year) SELECT (POWER((SELECT rev FROM y WHERE year=2026)/(SELECT rev FROM y WHERE year=2021),1.0/5)-1) cagr;

-- 10. Profit bridge
WITH y AS (SELECT year,SUM(list_sales) list_sales,SUM(discounts) discounts,SUM(returns) returns,SUM(cogs) cogs,SUM(logistics) logistics,SUM(service) service,SUM(overhead) overhead,SUM(operating_profit) profit FROM v_monthly GROUP BY year) SELECT b.list_sales-a.list_sales list_gain,a.discounts-b.discounts discount_impact,a.returns-b.returns returns_impact,a.cogs-b.cogs cogs_impact,a.logistics-b.logistics logistics_impact,a.service-b.service service_impact,a.overhead-b.overhead overhead_impact,b.profit-a.profit profit_change FROM y a JOIN y b ON a.year=2025 AND b.year=2026;

-- 11. FY26 category ranking
SELECT category,SUM(revenue) revenue,SUM(operating_profit) profit,RANK() OVER(ORDER BY SUM(operating_profit) DESC) profit_rank FROM v_sales WHERE year=2026 GROUP BY category;

-- 12. category weighted margin by year
SELECT year,category,SUM(operating_profit)/NULLIF(SUM(revenue),0) margin,SUM(revenue) revenue FROM v_sales GROUP BY year,category;

-- 13. category revenue share
WITH a AS (SELECT category,SUM(revenue) revenue FROM v_sales WHERE year=2026 GROUP BY category) SELECT *,revenue/SUM(revenue) OVER() share FROM a;

-- 14. FY26 country ranking
SELECT country,SUM(revenue) revenue,SUM(operating_profit) profit,RANK() OVER(ORDER BY SUM(operating_profit) DESC) profit_rank FROM v_sales WHERE year=2026 GROUP BY country;

-- 15. country weighted margin by year
SELECT year,country,SUM(operating_profit)/NULLIF(SUM(revenue),0) margin,SUM(revenue) revenue FROM v_sales GROUP BY year,country;

-- 16. country revenue share
WITH a AS (SELECT country,SUM(revenue) revenue FROM v_sales WHERE year=2026 GROUP BY country) SELECT *,revenue/SUM(revenue) OVER() share FROM a;

-- 17. FY26 region ranking
SELECT region,SUM(revenue) revenue,SUM(operating_profit) profit,RANK() OVER(ORDER BY SUM(operating_profit) DESC) profit_rank FROM v_sales WHERE year=2026 GROUP BY region;

-- 18. region weighted margin by year
SELECT year,region,SUM(operating_profit)/NULLIF(SUM(revenue),0) margin,SUM(revenue) revenue FROM v_sales GROUP BY year,region;

-- 19. region revenue share
WITH a AS (SELECT region,SUM(revenue) revenue FROM v_sales WHERE year=2026 GROUP BY region) SELECT *,revenue/SUM(revenue) OVER() share FROM a;

-- 20. FY26 channel ranking
SELECT channel,SUM(revenue) revenue,SUM(operating_profit) profit,RANK() OVER(ORDER BY SUM(operating_profit) DESC) profit_rank FROM v_sales WHERE year=2026 GROUP BY channel;

-- 21. channel weighted margin by year
SELECT year,channel,SUM(operating_profit)/NULLIF(SUM(revenue),0) margin,SUM(revenue) revenue FROM v_sales GROUP BY year,channel;

-- 22. channel revenue share
WITH a AS (SELECT channel,SUM(revenue) revenue FROM v_sales WHERE year=2026 GROUP BY channel) SELECT *,revenue/SUM(revenue) OVER() share FROM a;

-- 23. FY26 segment ranking
SELECT segment,SUM(revenue) revenue,SUM(operating_profit) profit,RANK() OVER(ORDER BY SUM(operating_profit) DESC) profit_rank FROM v_sales WHERE year=2026 GROUP BY segment;

-- 24. segment weighted margin by year
SELECT year,segment,SUM(operating_profit)/NULLIF(SUM(revenue),0) margin,SUM(revenue) revenue FROM v_sales GROUP BY year,segment;

-- 25. segment revenue share
WITH a AS (SELECT segment,SUM(revenue) revenue FROM v_sales WHERE year=2026 GROUP BY segment) SELECT *,revenue/SUM(revenue) OVER() share FROM a;

-- 26. FY26 supplier_id ranking
SELECT supplier_id,SUM(revenue) revenue,SUM(operating_profit) profit,RANK() OVER(ORDER BY SUM(operating_profit) DESC) profit_rank FROM v_sales WHERE year=2026 GROUP BY supplier_id;

-- 27. supplier_id weighted margin by year
SELECT year,supplier_id,SUM(operating_profit)/NULLIF(SUM(revenue),0) margin,SUM(revenue) revenue FROM v_sales GROUP BY year,supplier_id;

-- 28. supplier_id revenue share
WITH a AS (SELECT supplier_id,SUM(revenue) revenue FROM v_sales WHERE year=2026 GROUP BY supplier_id) SELECT *,revenue/SUM(revenue) OVER() share FROM a;

-- 29. Product Pareto / ABC
WITH a AS (SELECT *,SUM(revenue) OVER(ORDER BY revenue DESC,product_id) / SUM(revenue) OVER() cumulative FROM v_product) SELECT *,CASE WHEN cumulative<=.8 THEN "A" WHEN cumulative<=.95 THEN "B" ELSE "C" END abc FROM a ORDER BY revenue DESC;

-- 30. Loss-making products
SELECT * FROM v_product WHERE operating_profit<0 ORDER BY operating_profit;

-- 31. High revenue low margin products
SELECT * FROM v_product WHERE margin<0.03 ORDER BY revenue DESC LIMIT 50;

-- 32. Customer concentration
WITH a AS (SELECT *,ROW_NUMBER() OVER(ORDER BY revenue DESC) rn,COUNT(*) OVER() n,SUM(revenue) OVER() total FROM v_customer) SELECT SUM(CASE WHEN rn<=MAX(1,n/100) THEN revenue ELSE 0 END)/MAX(total) AS top_percent_share FROM a;

-- 33. RFM scores
SELECT customer_id,NTILE(5) OVER(ORDER BY last_order) recency_score,NTILE(5) OVER(ORDER BY frequency) frequency_score,NTILE(5) OVER(ORDER BY revenue) monetary_score FROM v_customer;

-- 34. Customer cohort retention
WITH a AS (SELECT customer_id,MIN(year) cohort FROM v_sales GROUP BY customer_id), b AS (SELECT DISTINCT customer_id,year FROM v_sales) SELECT cohort,year,COUNT(*) active FROM a JOIN b USING(customer_id) GROUP BY cohort,year ORDER BY cohort,year;

-- 35. Repeat purchase customers
SELECT segment,COUNT(*) customers,SUM(CASE WHEN frequency>1 THEN 1 ELSE 0 END) repeat_customers FROM v_customer GROUP BY segment;

-- 36. Customer loss concentration
SELECT segment,SUM(CASE WHEN operating_profit<0 THEN operating_profit ELSE 0 END) loss FROM v_customer GROUP BY segment;

-- 37. Discount thresholds
SELECT CASE WHEN discount_usd/list_usd<.1 THEN "under 10%" WHEN discount_usd/list_usd<.2 THEN "10-20%" WHEN discount_usd/list_usd<.3 THEN "20-30%" ELSE "30%+" END band,COUNT(*) orders,SUM(operating_profit)/NULLIF(SUM(revenue),0) margin FROM FactSales GROUP BY band;

-- 38. Price by category
SELECT category,SUM(revenue)/NULLIF(SUM(units),0) realized_asp,SUM(cogs)/NULLIF(SUM(units),0) cost_per_unit FROM v_sales GROUP BY category;

-- 39. Returns by channel
SELECT channel,SUM(returns_usd)/NULLIF(SUM(list_usd),0) return_leakage FROM v_sales GROUP BY channel;

-- 40. Break-even by year
SELECT year,SUM(overhead)/NULLIF(SUM(contribution)/NULLIF(SUM(revenue),0),0) break_even_sales FROM v_monthly GROUP BY year HAVING SUM(contribution)>0;

-- 41. Monthly budget variance
SELECT m.year,m.month,m.revenue-b.revenue rev_variance,m.operating_profit-(b.revenue-b.cogs-b.logistics-b.service-b.overhead) profit_variance FROM v_monthly m JOIN DimDate d ON d.year=m.year AND d.month=m.month AND SUBSTR(d.date,9,2)="01" JOIN FactBudget b USING(date_id);

-- 42. Department overhead
SELECT d.year,dep.department,SUM(e.expense) spend FROM FactExpenses e JOIN DimDate d USING(date_id) JOIN DimDepartment dep USING(department_id) GROUP BY d.year,dep.department;

-- 43. Supplier procurement variance
SELECT supplier_id,SUM(purchase_cost-planned_cost) variance,AVG(on_time_rate) on_time FROM FactProcurement GROUP BY supplier_id ORDER BY variance DESC;

-- 44. Inventory by category
SELECT d.year,d.month,p.category,SUM(i.inventory_value) value FROM FactInventory i JOIN DimDate d USING(date_id) JOIN DimProduct p USING(product_id) GROUP BY d.year,d.month,p.category;

-- 45. Cash flow rollforward
SELECT d.date,opening_cash,operating_cash_flow,capex,closing_cash,opening_cash+operating_cash_flow-capex-closing_cash residual FROM FactCashFlow JOIN DimDate d USING(date_id);

-- 46. Balance sheet reconciliation
SELECT d.date,closing_cash+accounts_receivable+inventory+net_ppe-accounts_payable-debt-equity residual FROM FactCashFlow JOIN DimDate d USING(date_id);

-- 47. Forecast margin and interval
SELECT d.date,operating_profit/NULLIF(revenue,0) margin,lower_profit,upper_profit FROM FactForecast JOIN DimDate d USING(date_id) ORDER BY d.date;

-- 48. Return record reconciliation
SELECT SUM(s.returns_usd)-SUM(COALESCE(r.return_usd,0)) residual FROM FactSales s LEFT JOIN FactReturns r USING(sale_id);

-- 49. FX conversion reconciliation
SELECT MAX(ABS(revenue_local*fx-revenue)) max_residual FROM FactSales;

-- 50. Transaction reconciliation
SELECT MAX(ABS(revenue-cogs-logistics-variable_service-allocated_overhead-operating_profit)) residual FROM FactSales;

-- 51. Expense allocation reconciliation
SELECT (SELECT SUM(allocated_overhead) FROM FactSales)-(SELECT SUM(expense) FROM FactExpenses) residual;

-- 52. Duplicate sales identifiers
SELECT sale_id,COUNT(*) n FROM FactSales GROUP BY sale_id HAVING COUNT(*)>1;

-- 53. New customers by first year
SELECT SUBSTR(first_order,1,4) year,COUNT(*) new_customers FROM v_customer GROUP BY 1;

-- 54. Country constant currency proxy
SELECT year,country,SUM(revenue_local*base_fx) constant_fx_revenue,SUM(revenue) reported_usd FROM v_sales JOIN DimCurrency USING(currency_id) GROUP BY year,country;

