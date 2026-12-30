# Native Excel enhancements
1. Unzip the project. In Excel Desktop, open the model, then Data > Get Data > From Other Sources > Blank Query.
2. Open Advanced Editor. Paste MonthlyFinance.pq and replace the ProjectRoot path. Set privacy according to your local file policy and load the query to a new sheet or the Data Model.
3. Insert a PivotTable from the imported query. Place year/month in Rows; add SUM of revenue, COGS, overhead and operating_profit in Values. Calculate operating margin as a ratio of sums, not an average of monthly percentages.
4. Insert a PivotChart for revenue and profit from that pivot. For Power Pivot, create the DAX measure Operating Margin := DIVIDE(SUM(MonthlyFinance[operating_profit]),SUM(MonthlyFinance[revenue])).
5. Refresh All and compare against the Validation Checks tab. The original workbook uses formula-driven schedules; native Power Query/Power Pivot/PivotTable were not embedded or tested.
