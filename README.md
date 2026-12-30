# Profit360 — Enterprise Profitability & Decision Intelligence

![Profit360 cover](assets/thumbnails/Profit360_GitHub_Cover.png)

**Synthetic financial analytics portfolio by Ayush Bhushan** | Tableau · Excel · SQLite · Python

## Business case
A simulated multinational enterprise grows revenue while profit deteriorates. Diagnose margin leakage and evaluate conditional recovery strategies. No real company or official FX data is used.

Revenue FY2021–FY2026: **$21.55M → $32.77M**; operating margin **22.9% → 1.2%**. FY2026 profitability is a simulated result, not an achievement claim.

## Data and technology
- 500,000 sales transactions; 25,000 customers; 1,000 SKUs; 20 countries; 72 synthetic reporting months.
- Eight facts and nine dimensions; 54 executed SQL analytical queries.
- Python ETL, reconciliations, Ridge/seasonal-naive forecasts, RFM, K-means, Isolation Forest and random forest risk classification.
- 17 Tableau dashboard definitions, 51 worksheet chart definitions and 72 documented Tableau calculations including parameter-driven measures.
- 21-tab Excel financial model and six-tab scenario model; five editable cases, native sensitivity table and native chart.

## Dashboards
Each numbered preview is data-driven Python output, not a Tableau capture.
01. **Executive Command Centre** — FY2026 financial performance and margin erosion.
02. **Revenue Intelligence** — Sales growth, seasonality and price / volume drivers.
03. **Profitability Intelligence** — Gross profit, operating earnings and channel contribution.
04. **Margin Leakage Analysis** — Reconciled FY2025 to FY2026 operating-profit bridge.
05. **Product Profitability** — Portfolio contribution, ABC classification and loss review.
06. **Customer Profitability** — Historical cohort value, concentration and RFM segmentation.
07. **Geographic Intelligence** — Country performance using normalized USD amounts.
08. **Cost Intelligence** — Expense composition, department spend and cost-to-sales ratio.
09. **Pricing Intelligence** — Realized unit prices and contribution economics.
10. **Discount Optimization** — Discount bands, realized margin and loss exposure.
11. **Sales Channel Performance** — Net revenue, contribution and return exposure.
12. **Supply Chain Economics** — Procurement variances and supplier service performance.
13. **Budget vs Actual** — Monthly deviations from planning targets.
14. **Working Capital Intelligence** — Cash conversion cycle using monthly balance and monthly flows.
15. **Financial Forecasting** — 2027 projections from time-ordered model selection.
16. **What-If Scenario Simulator** — Editable Excel case drivers and Tableau parameter design.
17. **Strategic Decision Centre** — Evidence-linked priorities and modeled profit recovery.

![Dashboard gallery](assets/thumbnails/Profit360_Dashboard_Collage.png)

<details><summary>View all 17 analytical previews</summary>

![01_Executive_Command_Centre](assets/dashboards/01_Executive_Command_Centre.png)

![02_Revenue_Intelligence](assets/dashboards/02_Revenue_Intelligence.png)

![03_Profitability_Intelligence](assets/dashboards/03_Profitability_Intelligence.png)

![04_Margin_Leakage_Analysis](assets/dashboards/04_Margin_Leakage_Analysis.png)

![05_Product_Profitability](assets/dashboards/05_Product_Profitability.png)

![06_Customer_Profitability](assets/dashboards/06_Customer_Profitability.png)

![07_Geographic_Intelligence](assets/dashboards/07_Geographic_Intelligence.png)

![08_Cost_Intelligence](assets/dashboards/08_Cost_Intelligence.png)

![09_Pricing_Intelligence](assets/dashboards/09_Pricing_Intelligence.png)

![10_Discount_Optimization](assets/dashboards/10_Discount_Optimization.png)

![11_Sales_Channel_Performance](assets/dashboards/11_Sales_Channel_Performance.png)

![12_Supply_Chain_Economics](assets/dashboards/12_Supply_Chain_Economics.png)

![13_Budget_vs_Actual](assets/dashboards/13_Budget_vs_Actual.png)

![14_Working_Capital_Intelligence](assets/dashboards/14_Working_Capital_Intelligence.png)

![15_Financial_Forecasting](assets/dashboards/15_Financial_Forecasting.png)

![16_What_If_Scenario_Simulator](assets/dashboards/16_What_If_Scenario_Simulator.png)

![17_Strategic_Decision_Centre](assets/dashboards/17_Strategic_Decision_Centre.png)

</details>

## Workbooks and reports
- [Packaged Tableau workbook](tableau/Profit360.twbx) (native rendering unverified).
- [Editable Tableau workbook](tableau/Profit360.twb).
- [Excel financial model](excel/Profit360_Financial_Model.xlsx).
- [Excel scenario model](excel/Profit360_Scenario_Model.xlsx).
- [Executive report](reports/Profit360_Executive_Report.pdf).
- [Interview guide](reports/Profit360_Interview_Guide.pdf), 100 questions.

## Reproduce and inspect
See [user guide](docs/user_guide.md), [architecture and ERD](docs/architecture.md), [SQL](database/analytical_queries.sql), [model evaluation](reports/model_evaluation.md), [validation report](reports/validation_report.md), [data dictionary](data/data_dictionary.csv), and [limitations](docs/limitations.md). The full SQLite file is included in the downloadable bundle but excluded from Git due to size. Rebuild via Python.

~~~bash
pip install -r requirements.txt
python -m src.etl.pipeline
python -m src.build_dashboards
python -m unittest discover -s tests -v
~~~

## Verification status
The project is not 100% complete: native Tableau and Excel software are not available for compatibility checks, Hyper is not generated, and native compatibility checks remain pending. Read the detailed limitations before advertising features.

## Author
Ayush Bhushan — B.Tech CSE (AI/ML), MRIIRS. [GitHub](https://github.com/Codewizard1312) | [LinkedIn](https://www.linkedin.com/in/ayush-bhushan-408174320/)

MIT License. Synthetic data generated by this project.
