from __future__ import annotations

from io import StringIO
from pathlib import Path

import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "sql" / "outputs"


@st.cache_data
def load_csv(name: str) -> pd.DataFrame:
    path = OUTPUT_DIR / name
    return pd.read_csv(path)


@st.cache_data
def load_weather_csv(name: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load weather output with two result sets in one CSV file."""
    path = OUTPUT_DIR / name
    text = path.read_text(encoding="utf-8").strip()
    lines = text.splitlines()

    split_idx = None
    for i, line in enumerate(lines):
        if "max_avg" in line and "min_avg" in line:
            split_idx = i
            break

    if split_idx is None:
        detail = pd.read_csv(path)
        summary = pd.DataFrame(columns=["Product ID", "max_avg", "min_avg", "max_vs_min_pct"])
        return detail, summary

    detail_text = "\n".join(lines[:split_idx])
    summary_text = "\n".join(lines[split_idx:])

    detail = pd.read_csv(StringIO(detail_text))
    summary = pd.read_csv(StringIO(summary_text))
    return detail, summary


def top_n(df: pd.DataFrame, value_col: str, n: int = 10) -> pd.DataFrame:
    return df.sort_values(value_col, ascending=False).head(n)


def bottom_n(df: pd.DataFrame, value_col: str, n: int = 10) -> pd.DataFrame:
    return df.sort_values(value_col, ascending=True).head(n)


st.set_page_config(page_title="Inventory Demand Dashboard", page_icon="📊", layout="wide")
st.title("📊 Inventory-Demand Outputs Dashboard")
st.caption("Visual summary of SQL outputs in sql/outputs")

coverage = load_csv("01_coverage.csv")
stock = load_csv("02_over_under_stock.csv")
volatility = load_csv("03_volatility.csv")
promo = load_csv("04_promo_lift.csv")
weather_detail, weather_summary = load_weather_csv("05_weather_sensitivity.csv")

c1, c2, c3, c4 = st.columns(4)
c1.metric("SKU/Store rows", f"{len(coverage):,}")
c2.metric("Avg Coverage (days)", f"{coverage['coverage_days'].mean():.2f}")
c3.metric("Avg Volatility", f"{volatility['volatility'].mean():.3f}")
c4.metric("Avg Promo Lift", f"{promo['lift_pct'].mean():.2%}")

st.divider()
st.subheader("1) Coverage")

left, right = st.columns([1, 1])
with left:
    cov_bins = pd.cut(coverage["coverage_days"], bins=12)
    cov_hist = cov_bins.value_counts().sort_index()
    cov_hist.index = cov_hist.index.astype(str)
    st.markdown("Coverage Days Distribution")
    st.bar_chart(cov_hist, use_container_width=True)

with right:
    cov_top = top_n(coverage, "coverage_days", 12).copy()
    cov_top["sku_store"] = cov_top["Product ID"] + " @ " + cov_top["Store ID"]
    st.markdown("Top 12 Highest Coverage SKUs")
    st.bar_chart(cov_top.set_index("sku_store")["coverage_days"], use_container_width=True)

st.divider()
st.subheader("2) Over / Under Stock")

status_counts = stock["status"].value_counts(dropna=False).reset_index()
status_counts.columns = ["status", "count"]

left, right = st.columns([1, 1])
with left:
    st.markdown("Status Mix")
    st.bar_chart(status_counts.set_index("status")["count"], use_container_width=True)

with right:
    st.markdown("Inventory vs Forecast")
    st.scatter_chart(stock, x="demand_forecast", y="inventory_level", color="status")

st.divider()
st.subheader("3) Demand Volatility")

vol_top = top_n(volatility, "volatility", 12).sort_values("volatility", ascending=False)
st.markdown("Top 12 Most Volatile Products")
st.bar_chart(vol_top.set_index("Product ID")["volatility"], use_container_width=True)

st.divider()
st.subheader("4) Promotion Lift")

left, right = st.columns([1, 1])
with left:
    lift_top = top_n(promo, "lift_pct", 10)
    st.markdown("Top 10 Positive Promo Lift")
    st.bar_chart(lift_top.set_index("Product ID")["lift_pct"], use_container_width=True)

with right:
    lift_bottom = bottom_n(promo, "lift_pct", 10)
    st.markdown("Top 10 Negative Promo Lift")
    st.bar_chart(lift_bottom.set_index("Product ID")["lift_pct"], use_container_width=True)

st.divider()
st.subheader("5) Weather Sensitivity")

if not weather_detail.empty:
    weather_matrix = weather_detail.pivot_table(
        index="Product ID",
        columns="Weather Condition",
        values="avg_units_sold",
        aggfunc="mean",
    )
    st.markdown("Average Units Sold by Product and Weather")
    st.dataframe(weather_matrix.style.background_gradient(cmap="Blues"), use_container_width=True)

if not weather_summary.empty:
    weather_top = top_n(weather_summary, "max_vs_min_pct", 12)
    st.markdown("Top 12 Weather-Sensitive Products")
    st.bar_chart(weather_top.set_index("Product ID")["max_vs_min_pct"], use_container_width=True)

st.divider()
with st.expander("Preview source data"):
    tabs = st.tabs(["Coverage", "Stock Status", "Volatility", "Promo Lift", "Weather Detail", "Weather Summary"])
    with tabs[0]:
        st.dataframe(coverage, use_container_width=True)
    with tabs[1]:
        st.dataframe(stock, use_container_width=True)
    with tabs[2]:
        st.dataframe(volatility, use_container_width=True)
    with tabs[3]:
        st.dataframe(promo, use_container_width=True)
    with tabs[4]:
        st.dataframe(weather_detail, use_container_width=True)
    with tabs[5]:
        st.dataframe(weather_summary, use_container_width=True)
