# Tableau calculated fields

Monthly Finance datasource. Table calculations require chronological period addressing (CAGR: annual addressing). Stocks apply to one period only. LOD fields require dimension-aware display. Native syntax and rendering not run in Tableau.

## Gross Margin

```tableau
IF SUM([revenue]) <> 0 THEN SUM([gross_profit]) / SUM([revenue]) END
```

## Operating Margin

```tableau
IF SUM([revenue]) <> 0 THEN SUM([operating_profit]) / SUM([revenue]) END
```

## Net Margin

```tableau
IF SUM([revenue]) <> 0 THEN SUM([net_income]) / SUM([revenue]) END
```

## Contribution Margin

```tableau
IF SUM([revenue]) <> 0 THEN SUM([contribution]) / SUM([revenue]) END
```

## EBITDA Margin

```tableau
IF SUM([revenue]) <> 0 THEN SUM([ebitda]) / SUM([revenue]) END
```

## Discount Rate

```tableau
IF SUM([list_sales]) <> 0 THEN SUM([discounts]) / SUM([list_sales]) END
```

## Return Rate

```tableau
IF SUM([list_sales]) <> 0 THEN SUM([returns]) / SUM([list_sales]) END
```

## Cost of Sales Ratio

```tableau
IF SUM([revenue]) <> 0 THEN SUM([cogs]) / SUM([revenue]) END
```

## Freight Ratio

```tableau
IF SUM([revenue]) <> 0 THEN SUM([logistics]) / SUM([revenue]) END
```

## Service Ratio

```tableau
IF SUM([revenue]) <> 0 THEN SUM([service]) / SUM([revenue]) END
```

## Overhead Ratio

```tableau
IF SUM([revenue]) <> 0 THEN SUM([overhead]) / SUM([revenue]) END
```

## Price per Unit

```tableau
IF SUM([units]) <> 0 THEN SUM([revenue]) / SUM([units]) END
```

## Revenue per Order

```tableau
IF SUM([orders]) <> 0 THEN SUM([revenue]) / SUM([orders]) END
```

## Profit per Order

```tableau
IF SUM([orders]) <> 0 THEN SUM([operating_profit]) / SUM([orders]) END
```

## Tax Rate

```tableau
IF SUM([ebit])-SUM([interest])>0 THEN SUM([tax])/(SUM([ebit])-SUM([interest])) END
```

## Revenue Variance

```tableau
SUM([revenue])-SUM([budget_revenue])
```

## Profit Variance

```tableau
SUM([operating_profit])-SUM([budget_profit])
```

## Expense Variance

```tableau
SUM([cogs])+SUM([logistics])+SUM([service])+SUM([overhead])-SUM([budget_cost])
```

## Revenue Attainment

```tableau
IF SUM([budget_revenue]) <> 0 THEN SUM([revenue]) / SUM([budget_revenue]) END
```

## Profit Attainment

```tableau
IF SUM([budget_profit]) <> 0 THEN SUM([operating_profit]) / SUM([budget_profit]) END
```

## Revenue Fixed Year

```tableau
{ FIXED [year] : SUM([revenue]) }
```

## Profit Fixed Year

```tableau
{ FIXED [year] : SUM([operating_profit]) }
```

## Revenue Include Month

```tableau
{ INCLUDE [month] : SUM([revenue]) }
```

## Revenue Exclude Month

```tableau
{ EXCLUDE [month] : SUM([revenue]) }
```

## Revenue Rank

```tableau
RANK(SUM([revenue]))
```

## Profit Rank

```tableau
RANK(SUM([operating_profit]))
```

## Running Revenue

```tableau
RUNNING_SUM(SUM([revenue]))
```

## Running Profit

```tableau
RUNNING_SUM(SUM([operating_profit]))
```

## Rolling 3M Revenue

```tableau
WINDOW_AVG(SUM([revenue]),-2,0)
```

## Rolling 12M Revenue

```tableau
WINDOW_SUM(SUM([revenue]),-11,0)
```

## Rolling 3M Profit

```tableau
WINDOW_AVG(SUM([operating_profit]),-2,0)
```

## Rolling 12M Profit

```tableau
WINDOW_SUM(SUM([operating_profit]),-11,0)
```

## MoM Revenue Growth

```tableau
IF LOOKUP(SUM([revenue]),-1)<>0 THEN SUM([revenue])/LOOKUP(SUM([revenue]),-1)-1 END
```

## YoY Revenue Growth

```tableau
IF LOOKUP(SUM([revenue]),-12)<>0 THEN SUM([revenue])/LOOKUP(SUM([revenue]),-12)-1 END
```

## YoY Profit Growth

```tableau
IF LOOKUP(SUM([operating_profit]),-12)<>0 THEN SUM([operating_profit])/LOOKUP(SUM([operating_profit]),-12)-1 END
```

## Revenue Share

```tableau
SUM([revenue])/TOTAL(SUM([revenue]))
```

## Profit Share

```tableau
IF TOTAL(SUM([operating_profit]))<>0 THEN SUM([operating_profit])/TOTAL(SUM([operating_profit])) END
```

## Break-even Sales

```tableau
IF SUM([contribution])>0 THEN SUM([overhead])*SUM([revenue])/SUM([contribution]) END
```

## Break-even Units

```tableau
IF SUM([contribution])>0 THEN SUM([overhead])*SUM([units])/SUM([contribution]) END
```

## Margin of Safety

```tableau
IF SUM([revenue])>0 AND SUM([contribution])>0 THEN 1-SUM([overhead])/SUM([contribution]) END
```

## Cash Conversion Cycle

```tableau
AVG([dso])+AVG([dio])-AVG([dpo])
```

## Rolling Margin

```tableau
IF WINDOW_SUM(SUM([revenue]),-11,0)<>0 THEN WINDOW_SUM(SUM([operating_profit]),-11,0)/WINDOW_SUM(SUM([revenue]),-11,0) END
```

## Net Working Capital

```tableau
SUM([accounts_receivable])+SUM([inventory])-SUM([accounts_payable])
```

## List to Net Reconciliation

```tableau
SUM([list_sales])-SUM([discounts])-SUM([returns])-SUM([revenue])
```

## Operating Profit Reconciliation

```tableau
SUM([revenue])-SUM([cogs])-SUM([logistics])-SUM([service])-SUM([overhead])-SUM([operating_profit])
```

## Gross Profit Reconciliation

```tableau
SUM([revenue])-SUM([cogs])-SUM([gross_profit])
```

## FY CAGR

```tableau
IF LOOKUP(SUM([revenue]),-5)>0 THEN (SUM([revenue])/LOOKUP(SUM([revenue]),-5))^(1/5)-1 END
```

## Revenue YoY Change

```tableau
SUM([revenue])-LOOKUP(SUM([revenue]),-12)
```

## COGS YoY Change

```tableau
SUM([cogs])-LOOKUP(SUM([cogs]),-12)
```

## Logistics YoY Change

```tableau
SUM([logistics])-LOOKUP(SUM([logistics]),-12)
```

## Service YoY Change

```tableau
SUM([service])-LOOKUP(SUM([service]),-12)
```

## Overhead YoY Change

```tableau
SUM([overhead])-LOOKUP(SUM([overhead]),-12)
```

## Units YoY Change

```tableau
SUM([units])-LOOKUP(SUM([units]),-12)
```

## Gross Profit YoY Change

```tableau
SUM([gross_profit])-LOOKUP(SUM([gross_profit]),-12)
```

## Contribution YoY Change

```tableau
SUM([contribution])-LOOKUP(SUM([contribution]),-12)
```

## Operating Profit YoY Change

```tableau
SUM([operating_profit])-LOOKUP(SUM([operating_profit]),-12)
```

## Net Income YoY Change

```tableau
SUM([net_income])-LOOKUP(SUM([net_income]),-12)
```

## Discounts YoY Change

```tableau
SUM([discounts])-LOOKUP(SUM([discounts]),-12)
```

## Returns YoY Change

```tableau
SUM([returns])-LOOKUP(SUM([returns]),-12)
```

## Orders YoY Change

```tableau
SUM([orders])-LOOKUP(SUM([orders]),-12)
```

## EBITDA YoY Change

```tableau
SUM([ebitda])-LOOKUP(SUM([ebitda]),-12)
```


# Parameter-driven scenario calculations

## Scenario List Sales

```tableau
SUM([list_sales])*(1+[Parameters].[Price Change])*(1+[Parameters].[Volume Change])
```

## Scenario Discounts

```tableau
[Scenario List Sales]*MAX(0,MIN(0.95,SUM([discounts])/SUM([list_sales])+[Parameters].[Discount Change PP]))
```

## Scenario Returns

```tableau
([Scenario List Sales]-[Scenario Discounts])*SUM([returns])/(SUM([list_sales])-SUM([discounts]))
```

## Scenario Net Revenue

```tableau
[Scenario List Sales]-[Scenario Discounts]-[Scenario Returns]
```

## Scenario COGS

```tableau
SUM([cogs])*(1+[Parameters].[Procurement Change])*(1+[Parameters].[Volume Change])
```

## Scenario Logistics

```tableau
SUM([logistics])*(1+[Parameters].[Logistics Change])*(1+[Parameters].[Volume Change])
```

## Scenario Contribution

```tableau
[Scenario Net Revenue]-[Scenario COGS]-[Scenario Logistics]-SUM([service])*(1+[Parameters].[Volume Change])
```

## Scenario Fixed and Marketing

```tableau
SUM([marketing])*(1+[Parameters].[Marketing Change])+SUM([fixed])*(1+[Parameters].[Fixed Cost Change])
```

## Scenario Operating Profit

```tableau
[Scenario Contribution]-[Scenario Fixed and Marketing]
```

## Scenario Break Even Sales

```tableau
IF [Scenario Contribution]>0 THEN [Scenario Fixed and Marketing]*[Scenario Net Revenue]/[Scenario Contribution] END
```

## Scenario Profit Improvement

```tableau
[Scenario Operating Profit]-SUM([operating_profit])
```

