# Automated validation report
Full 500,000-record build, synthetic, seed 360.
| Check | Observed |
|---|---:|
| records | 500000 |
| customers | 25000 |
| products | 1000 |
| countries | 20 |
| foreign_key_violations | 0 |
| sqlite_integrity | ok |
| duplicate_ids | 0 |
| missing_values | 0 |
| max_transaction_profit_residual | 0.0 |
| max_monthly_balance_residual | 1.1175870895385742e-08 |
| overhead_reconciliation | 1.1175870895385742e-08 |
| return_reconciliation | 0.0 |
| bridge_residual | 8.731149137020111e-10 |
| fx_reconciliation_max | 6.569902492969959e-05 |

54 SQL statements executed successfully. Seven integration tests passed (database, reconciliation, scenario, forecast, history, Tableau XML/archive, Excel archive/formulas). All five scenario outputs matched Python and Artifact Tool recalculation in both workbooks. Native data-table cache center equals baseline. Native Excel and Tableau Desktop rendering and interaction are unverified. No Hyper extract or native Desktop compatibility confirmation.
