# Profit360 user guide

## Open deliverables
1. Extract the complete package. For TWB, retain the sibling tableau/data directory. Open TWBX in Tableau Desktop 2026.2 or a compatible version. The TWB uses version 18.1 XML; it has not been opened in Desktop. If prompted to locate data, select the matching CSV under tableau/data.
2. Use the 17 dashboard tabs. Each includes three editable worksheets and snapshot KPI text. Native rendering and navigation are not confirmed.
3. Open the 21-tab Financial Model or standalone Scenario Model (6 tabs). Choose a case on Executive Dashboard C5; yellow Model Assumptions cells are editable. Review Scenario Manager and Validation Checks.
4. For the two-variable native sensitivity table, Excel may require Calculate Now (F9). The unchanged price/cost center should match base profit.
5. See excel/power_query/Setup.md to connect CSVs and make native PivotTables/Power Pivot measures. These are not embedded.
6. Numbered PNGs are Python-rendered previews, not native Tableau screenshots. Excel images are Artifact Tool renders.

## Rebuild from the repository root
~~~bash
python -m venv .venv
# activate .venv
pip install -r requirements.txt
python -m src.etl.pipeline
python -m src.build_dashboards
python src/validation/build_queries.py
python -m unittest discover -s tests -v
~~~
Full rebuild generates 500,000 sales into SQLite plus summary CSVs. Use --records 50000 for a quicker test. Existing Excel workbooks reflect the full build; their authoring source requires the ChatGPT Artifact Tool runtime. Run python src/excel_input.py to refresh input JSON. The TWBX embeds its own chart data.
## Native QA checklist
- Open each dashboard at 1600 × 900. Validate chart mark rendering, labels and data references.
- Enable dashboard tabs. Create and validate actions and global filters; convert snapshot text to KPI sheets if live updates are required.
- Review Monthly Finance fields and table-calculation addressing. For monthly window calculations address period chronologically; CAGR uses annual addressing.
- Review worksheet 16.3 and display the seven parameter controls. Add them to dashboard 16, verify the selected-case output against Excel.
- Maps, drill paths, global filters, highlight/reset and currency selectors, scatterplots and native waterfall/heatmap charts remain enhancement work. Bar and line charts are supplied.
- Capture native screenshots only after validation. Hyper API is unavailable; use Tableau Create Extract on a suitable source if needed.
