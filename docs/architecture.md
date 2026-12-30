# Architecture and data model

~~~mermaid
flowchart LR
    A[Seeded synthetic transactions and dimensions] --> B[Python ETL and normalized USD]
    B --> C[(SQLite star schema)]
    C --> D[Financial views and reconciliations]
    D --> E[Tableau packaged CSV sources]
    D --> F[Excel financial and scenario models]
    D --> G[Forecast and customer models]
    G --> E
    G --> F
    D --> H[Executive report and analytical previews]
~~~

~~~mermaid
erDiagram
    DimDate ||--o{ FactSales : date_id
    DimProduct ||--o{ FactSales : product_id
    DimCustomer ||--o{ FactSales : customer_id
    DimGeography ||--o{ FactSales : country_id
    DimChannel ||--o{ FactSales : channel_id
    DimCurrency ||--o{ FactSales : currency_id
    DimSupplier ||--o{ DimProduct : supplier_id
    FactSales ||--o| FactReturns : sale_id
    DimDate ||--o{ FactExpenses : date_id
    DimDepartment ||--o{ FactExpenses : department_id
    DimDate ||--o{ FactBudget : date_id
    DimScenario ||--o{ FactBudget : scenario_id
    DimDate ||--o{ FactForecast : date_id
    DimScenario ||--o{ FactForecast : scenario_id
    DimDate ||--o{ FactInventory : date_id
    DimProduct ||--o{ FactInventory : product_id
    DimDate ||--o{ FactProcurement : date_id
    DimSupplier ||--o{ FactProcurement : supplier_id
    DimDate ||--o| FactCashFlow : date_id
~~~

All 2021–2026 records are fictional simulated completed periods, including December 2026; 2027 is a forecast. Generated FX rates are USD per local currency unit. No external public data or real entity financials were used. Return concessions reduce recognized revenue; COGS assumes no recoverable returned stock. Shared overhead (including D&A) is allocated monthly by recognized revenue. Expenses are not joined directly to sales. Departments are represented for overhead; the budget is enterprise-level. Tax is a simplified 25% positive pretax-income assumption, not tax advice.

EBIT = net revenue − COGS − logistics − variable service − allocated overhead. EBITDA adds the simulated D&A already included in overhead. Contribution margin excludes overhead. Fixed and marketing are the two overhead components in scenarios. Opening cash, working capital, net PPE, debt and equity are explicitly seeded. Equity rolls forward by net income; debt is constant, no dividends or equity raises. CFO = net income + D&A − change in NWC; cash closes after capex. Inventory is a point-in-time synthetic value. CCC uses month-end balances divided by period flows and calendar days; interpret as an estimate.

The database is rebuilt deterministically rather than incrementally merged. Tableau chart CSVs are aggregated at chart-specific grains and therefore cannot support a workbook-wide filter without remodeling. Do not sum month-end balances across time.
