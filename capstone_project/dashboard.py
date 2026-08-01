"""
dashboard.py
--------------
A simple local Streamlit dashboard for the e-commerce analytics project.
Reads directly from sales.db (SQLite) -- no external connection needed.

Run:
    streamlit run dashboard.py
"""

import sqlite3

import pandas as pd
import streamlit as st

from aggregate_queries import Aggregator

DB_PATH = "sales.db"

st.set_page_config(page_title="E-Commerce Sales Analytics", layout="wide")

st.title("E-Commerce Sales Analytics Dashboard")
st.caption("Fully local demo -- data generated synthetically, stored in SQLite, no external connections.")

try:
    agg = Aggregator(DB_PATH)

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Top 10 Products by Revenue")
        top_products = agg.top_products_by_revenue()
        st.dataframe(top_products, use_container_width=True)
        st.bar_chart(top_products.set_index("product_name")["total_revenue"])

    with col2:
        st.subheader("Top 10 Customers by Spend")
        top_customers = agg.top_customers_by_spend()
        st.dataframe(top_customers, use_container_width=True)
        st.bar_chart(top_customers.set_index("name")["total_spent"])

    st.subheader("Monthly Revenue Trend")
    monthly = agg.revenue_by_month()
    st.line_chart(monthly.set_index("month")["total_revenue"])

    st.subheader("Revenue by Category")
    by_category = agg.revenue_by_category()
    st.bar_chart(by_category.set_index("category")["total_revenue"])

    agg.close()

except sqlite3.OperationalError:
    st.error(
        "sales.db not found or tables missing. "
        "Run `python generate_data.py` then `python etl_pipeline.py` first."
    )
