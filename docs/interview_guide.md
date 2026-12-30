# Profit360 interview guide

## 30-second introduction
Profit360 is an end-to-end synthetic profitability case study using SQLite, Python, Tableau and Excel. I built a six-year 500,000-transaction star schema, reconciled financial statements, analyzed margin leakage and compared five decision scenarios. It demonstrates the difference between revenue growth and operating-profit growth and how to communicate the risks.

## Two-minute explanation
The executive problem is rising revenue with declining margin. The reproducible generator simulates 20 countries, 25,000 customers, 1,000 products and multiple channels, with rising discounts, procurement and logistics costs. The data model separates facts from dimensions and applies allocated overhead once. I built 54 SQL analyses, transaction and monthly control checks, 17 Tableau dashboard definitions with packaged CSVs, and an Excel model that recalculates five cases. Forecasts use a 2026 chronological holdout. Margin fell from 22.9% to 1.2% despite revenue rising from $21.55M to $32.77M. I explicitly distinguish synthetic results and unverified native Tableau behavior.

## Five-minute technical walkthrough
1. Show the seed-360 generator and normalized USD transaction columns.
2. Explain the FactSales grain, foreign keys, returns, expense allocation and independent balance check.
3. Run the monthly SQL view and FY25-to-FY26 profit bridge. Demonstrate weighted margin.
4. Open the dashboard package and compare executive, leakage, product, geography and budget views.
5. Open Excel Executive Dashboard, select Profit Recovery Strategy, and trace drivers through Scenario Manager. Compare the result to Python and discuss sensitivity.
6. Show chronological forecast WAPE, loss classification metrics and why synthetic labels and residual intervals are limited.
7. State native Tableau and Excel verification limitations; demonstrate actual reproducible checks.

## Tableau questions
Q: What is a dimension? | A: A categorical descriptor such as country, category or channel.
Q: What is a measure? | A: A quantitative field aggregated by SUM, AVG or another calculation.
Q: How is weighted operating margin calculated? | A: SUM(operating profit) divided by SUM(revenue), guarded for zero revenue.
Q: Why avoid average transaction margin? | A: Equal weighting misrepresents transactions of different sizes.
Q: What does FIXED LOD do? | A: Computes an aggregation at explicitly named dimensions independent of the current view grain, subject to Tableau order of operations.
Q: What does INCLUDE LOD do? | A: Adds dimensions to the calculation grain before aggregating back to the view.
Q: What does EXCLUDE LOD do? | A: Removes specified view dimensions from the calculation grain.
Q: Why use an extract? | A: A packaged local extract can improve performance and portability, but this build uses CSV because Hyper API is unavailable.
Q: What is a TWB? | A: Editable workbook XML referencing data sources.
Q: What is a TWBX? | A: A zipped workbook with packaged local source data and other assets.
Q: Why is a Tableau parameter different from a filter? | A: A parameter is a typed value used by calculations; a filter removes or limits marks/rows.
Q: What is a dashboard action? | A: An interaction that filters, highlights, navigates or changes a parameter from another visual.
Q: What is a table calculation? | A: A computation over displayed marks; addressing and partitioning determine the result.
Q: How would you build YoY growth? | A: LOOKUP of the prior-year value at a comparable date grain, then current/prior minus one.
Q: How do you handle missing reporting periods? | A: Preserve missing periods, label incomplete coverage and avoid growth when a comparison does not exist.
Q: Why use a star schema? | A: Clear fact grain and dimensions avoid duplicate aggregations.
Q: What is a relationship versus physical join? | A: Relationships preserve logical grains; physical joins combine rows and may multiply facts.
Q: Why use discrete time versus continuous? | A: Discrete values form headers; continuous dates form axes and support chronological trends.
Q: How do you design a performance dashboard? | A: Lead with key metrics, then trends, driver comparisons and action details using consistent scale and labels.
Q: What is a dual axis? | A: Two measures on overlapping axes; synchronize only if comparable and label units.
Q: When is a waterfall useful? | A: For additive reconciled changes from baseline to current profit.
Q: When is a geographic map useful? | A: To reveal spatial pattern; use rankings for precise comparisons and avoid treating geography as cause.
Q: How would you build Pareto analysis? | A: Sort products descending revenue, calculate cumulative share, assign ABC classes.
Q: How can dashboard performance improve? | A: Aggregate to needed grain, limit unnecessary marks and expensive filters, use extracts when supported.
Q: What causes many-to-many issues? | A: Repeated join keys on both sides inflate revenue/cost when facts are joined.
Q: How would you test the scenario parameter? | A: Change each input, compare expected operating-profit result against Python and Excel, restore the default.
Q: How do you identify synthetic data? | A: Label period status, source provenance and all preview assets.
Q: What is a tooltip's purpose? | A: Show exact metric, period, unit, numerator and relevant caveat near the mark.
Q: Why package data sources? | A: Reduce broken links and allow workbook opening with relative source paths.
Q: What is not yet verified in this Tableau project? | A: Native Desktop rendering, global filters, navigation, parameter behavior and specialized native charts.

## SQL questions
Q: What is FactSales grain? | A: One unique sales transaction; returns are linked by sale ID.
Q: What is a primary key? | A: A unique non-null identifier; sale_id identifies FactSales records.
Q: What is a foreign key? | A: A reference to a parent key, enforced here in SQLite.
Q: Why enable PRAGMA foreign_keys? | A: SQLite needs it per connection to enforce referential integrity.
Q: What is a LEFT JOIN? | A: Preserve all left rows; unmatched right rows have nulls.
Q: Why not join FactExpenses directly to FactSales? | A: Different grains create repeated costs; allocate once or aggregate independently.
Q: What is a CTE? | A: A named query scope used to decompose complex logic.
Q: What does ROW_NUMBER do? | A: Assigns unique ordered row numbers within a partition.
Q: How is RANK different from DENSE_RANK? | A: RANK leaves gaps after ties; DENSE_RANK does not.
Q: How do you calculate a moving average? | A: AVG over a window with a defined preceding-row frame.
Q: How is YoY calculated? | A: LAG(revenue,12) over monthly order, then current/prior minus one.
Q: What is a window function? | A: A calculation over related rows without collapsing them.
Q: What is GROUP BY? | A: Aggregate records at a specified grain.
Q: WHERE versus HAVING? | A: WHERE filters input rows; HAVING filters groups after aggregation.
Q: Why NULLIF denominator? | A: Prevent divide-by-zero and make undefined ratios null.
Q: When use COALESCE? | A: Replace a missing right-side return amount with zero only when absence means no return.
Q: What does DISTINCT do? | A: Removes duplicate combinations; avoid using it to conceal incorrect joins.
Q: How to identify duplicate IDs? | A: GROUP BY sale_id HAVING COUNT(*) > 1.
Q: How to validate referential integrity? | A: PRAGMA foreign_key_check and failed orphan insert tests.
Q: What does an index do? | A: Speeds selected reads at the cost of storage and write maintenance.
Q: What is a composite index? | A: An index over multiple columns, useful for country/channel filters.
Q: How do you find loss products? | A: Group by SKU and HAVING SUM(operating_profit) < 0.
Q: What is cohort analysis? | A: Group customers by first purchase and track activity across later periods.
Q: What is customer concentration? | A: Share of revenue from a top fraction of customer accounts.
Q: How would you compute RFM? | A: Recency from last transaction date, frequency from counts, monetary from revenue; score by quantiles.
Q: What is a reconciliation query? | A: Compare independently derived source and reported totals; expected residual near zero.
Q: What is a transaction? | A: Atomic set of database operations that commit or roll back together.
Q: Why use SQLite? | A: Portable, free, local and sufficient for reproducible portfolio analytics.
Q: What is constant-currency analysis? | A: Convert local amounts using fixed base rates to remove simulated FX changes.
Q: How many analytical queries were run? | A: 54 standalone queries executed, including window, CTE, cohort, ranking and variance analyses.

## Excel questions
Q: Why separate assumptions and build? | A: Makes editable drivers explicit and results traceable.
Q: What is SUMIFS? | A: Conditional sum across aligned value and criteria ranges.
Q: What is COUNTIFS? | A: Counts records matching all specified criteria.
Q: When use XLOOKUP? | A: Retrieve a value for an exact key with missing-key handling.
Q: INDEX/MATCH versus VLOOKUP? | A: Flexible separate lookup and return ranges without column-index fragility.
Q: Why use a dropdown? | A: Restricts cases to defined valid values and simplifies recalculation.
Q: What does CHOOSE do? | A: Returns one case input based on the active case index.
Q: How do you verify the scenario model? | A: Recalculate all five cases and compare results with independent Python equations.
Q: What is data validation? | A: Constrain user entry to supported values or bounds.
Q: What is conditional formatting? | A: Highlight meaningful thresholds, exceptions and variance without changing values.
Q: What is a pivot table? | A: Interactive summary by selected row and column dimensions.
Q: What is Power Query? | A: Import and transform sources in refreshable steps.
Q: What is Power Pivot? | A: In-memory data model with relationships and DAX measures.
Q: Are native PivotTables embedded? | A: No; setup instructions and M script are provided.
Q: What is a native two-variable data table? | A: Excel sensitivity that recomputes one output over different values of two input cells.
Q: What is absolute referencing? | A: Dollar-sign references preserve a fixed row or column during formula copying.
Q: What does IFERROR do here? | A: Displays n.a. for mathematically undefined rates rather than misleading zero.
Q: Why use weighted ratios? | A: Aggregate dollars or units first, then compute the appropriate ratio.
Q: What are audit checks? | A: Independent source and balance comparisons; they do not feed operating results.
Q: How would you refresh the Excel actuals? | A: Update linked monthly source schedules or import the processed CSV via the supplied Power Query steps.

## Business and financial analytics questions
Q: Revenue versus profit? | A: Revenue is recognized sales; profit deducts relevant costs.
Q: Gross versus operating profit? | A: Gross subtracts COGS; operating subtracts variable operating costs and allocated overhead.
Q: What is contribution margin? | A: Revenue less variable costs divided by net revenue when stated as a rate.
Q: What is EBITDA? | A: EBIT before depreciation and amortization; here modeled D&A is added back.
Q: What is margin leakage? | A: Deterioration tied to discount, returns, costs, mix or overhead.
Q: Why might revenue rise and margins fall? | A: Costs and discount leakage may grow faster than sales.
Q: How is break-even sales estimated? | A: Fixed costs divided by positive contribution-margin ratio.
Q: What is margin of safety? | A: Actual or projected sales minus break-even sales, divided by sales.
Q: What is budget variance? | A: Actual minus planned for the same period and measurement basis.
Q: What is favorable cost variance? | A: Actual costs below budget, assuming comparable scope and service.
Q: What is DSO? | A: Receivables divided by period sales times days in period.
Q: What is DIO? | A: Inventory divided by period COGS times days in period.
Q: What is DPO? | A: Payables divided by period COGS times days in period.
Q: What is cash conversion cycle? | A: DSO plus DIO minus DPO.
Q: Why is net income different from CFO? | A: CFO adjusts noncash items and working-capital changes.
Q: What is a scenario vs forecast? | A: Scenario is conditional on user assumptions; forecast estimates future observations from historical patterns.
Q: Why chronological evaluation? | A: Simulates predicting unseen later periods without future leakage.
Q: What is WAPE? | A: Sum absolute errors divided by sum absolute actuals; unstable when actual magnitude is low.
Q: Does a discount correlation establish elasticity? | A: No. Controlled experiments or credible causal methods are needed.
Q: Is the modeled $4.06M uplift real savings? | A: No. It is the conditional synthetic outcome of a scenario, not observed results.

## Resume bullet points
- Built a reproducible 500K-transaction financial analytics case study with SQLite star schema, 54 validated SQL queries and reconciled financial statements.
- Designed 17 Tableau-format dashboard definitions and a 21-tab formula-driven Excel model, with five independent profitability scenarios and sensitivity modeling.
- Evaluated chronological revenue/cost/profit forecasts and synthetic transaction loss classification; documented model performance, data provenance and native compatibility limits.
