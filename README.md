# Supplier KPI Dashboard

A small Streamlit dashboard for reviewing supplier and inventory performance from the SQL output files in this project.

## What it shows

- coverage days
- overstock / understock status
- demand volatility
- promotion lift
- weather sensitivity

## How it is calculated

- coverage days = latest inventory level / 30-day average units sold
- overstock / understock = inventory vs demand forecast, using 1.5x and 0.5x thresholds
- demand volatility = standard deviation of units sold / mean units sold
- promotion lift = promo average units sold / normal average units sold - 1
- weather sensitivity = highest weather average units sold vs lowest, shown as a percent gap

## How to run

```bash
pip install -r requirements.txt
streamlit run dashboard.py
```

## Data

The dashboard reads from `sql/outputs/` and displays the generated CSV results.
