# Model evaluation
All labels and values are generated; not production performance. Train: 2021–2025. Validation: Jan–Dec 2026. The component model is selected by holdout MAE, then retrained through 2026 to forecast 2027. Intervals use 10th/90th percentiles of the aggregated component residuals; this is not independent coverage validation.
| Metric | Model | MAE (USD) | RMSE (USD) | WAPE |
|---|---|---:|---:|---:|
| revenue | Seasonal naive | 201,614.89 | 210,430.58 | 7.38% |
| revenue | Ridge trend + seasonality | 64,270.54 | 73,189.67 | 2.35% |
| cogs | Seasonal naive | 233,816.16 | 237,898.42 | 11.48% |
| cogs | Ridge trend + seasonality | 84,495.93 | 95,971.86 | 4.15% |
| logistics | Seasonal naive | 24,259.40 | 24,439.46 | 16.42% |
| logistics | Ridge trend + seasonality | 8,721.81 | 10,797.09 | 5.90% |
| service | Seasonal naive | 7,666.60 | 7,998.80 | 7.39% |
| service | Ridge trend + seasonality | 2,394.96 | 2,725.26 | 2.31% |
| overhead | Seasonal naive | 47,947.56 | 48,808.81 | 11.70% |
| overhead | Ridge trend + seasonality | 17,029.80 | 19,347.97 | 4.16% |
| operating_profit | Seasonal naive | 112,074.82 | 113,204.08 | 338.84% |
| operating_profit | Ridge trend + seasonality | 65,705.20 | 73,241.26 | 198.65% |

Risk classification: RandomForest uses observable pre-transaction features (units, discount, year, baseline price/cost, channel). Split chronologically. Test labels indicate modeled negative operating profit.

Accuracy 72.80%; loss precision 68.48%; recall 93.75%; F1 79.14%. Majority-class baseline 55.05%.

K-means: log1p recency/frequency/revenue, standardized, k=4, fixed seed. RFM uses rank quantiles. Isolation Forest provides exploratory anomaly flags. No churn labels or causal elasticity estimates.
