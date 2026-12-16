# StockSense

Can a weekly sales forecast improve a simple replenishment rule? Try different forecasting methods and safety stock levels in the demo. Check how often inventory runs short and how many units remain on hand.

## Run locally with Python 3.12

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python download.py
python forecast.py
python -m streamlit run app.py
```

The demo also runs directly from predictions.csv after installing dependencies.

## Experiment

[Online Retail](https://doi.org/10.24432/C5BW33), Daqing Chen, UCI Machine Learning Repository, CC BY 4.0. The pipeline aggregates and transforms the source data.

Read 541,909 invoice lines. Keep positive quantities and prices with product-like codes. Use 52 complete Monday–Sunday weeks starting December 6, 2010. Select the 100 most frequent products by line count in the first 40 weeks only. Treat missing product-weeks as zero sales.

Each row uses sales one, two and four weeks earlier, four- and eight-week means, and the eight-week median and standard deviation. The first eight weeks provide history. Fit pooled models on 3,200 rows, then predict one week ahead for 12 consecutive weeks. Refresh features with actual past sales each week while holding model weights fixed.

| Method | MAE in units per SKU-week |
|---|---:|
| Prior week | 163.30 |
| Four-week mean | 134.59 |
| Eight-week median | 128.31 |
| Ridge | 132.67 |
| Decision tree | 143.75 |
| Random forest | 139.22 |

Ridge reduced mean absolute error by 18.76% relative to the prior week over 1,200 forecasts. The median won overall. It resists occasional large orders, and absolute loss favors median forecasts. Inspect predictions.csv for individual misses.

The simulation starts empty and replenishes to the rounded forecast plus a safety buffer before each week. Unsold stock carries over and shortages are lost. The data records sales, so unmet demand and actual stockouts are unknown. Simulation results are hypothetical. No live inventory system is connected.
