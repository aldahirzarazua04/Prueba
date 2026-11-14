"""Activity 1 starter: a deliberately notebook-style Streamlit app.

Goal (30 min): run it, finish the TODOs, push it to GitHub and deploy it
on Streamlit Community Cloud. Everything is in ONE file on purpose:
Activity 2 refactors it into modules.

Run from the kit root: streamlit run session1/activity1_starter/app.py

When you move this app to YOUR OWN repo: copy data/sales_daily.csv next to
app.py and change DATA to Path(__file__).parent / "sales_daily.csv".
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

DATA = Path(__file__).resolve().parents[2] / "data" / "sales_daily.csv"

st.set_page_config(page_title="Sales Explorer", layout="wide")
st.title("Sales Explorer")

df = pd.read_csv(DATA, parse_dates=["date"])

# TODO 1: filtro de region, por default salen todas seleccionadas
regiones = sorted(df["region"].unique())
region_sel = st.sidebar.multiselect("Region", regiones, default=regiones)

# TODO 2: filtro de categoria, igual que el de region
categorias = sorted(df["category"].unique())
categoria_sel = st.sidebar.multiselect("Category", categorias, default=categorias)

# me quedo solo con las filas que coinciden con lo que se eligio en los dos filtros
df = df[df["region"].isin(region_sel) & df["category"].isin(categoria_sel)]

daily = df.groupby("date", as_index=False)["units"].sum()
fig = px.line(daily, x="date", y="units", title="Daily units")
st.plotly_chart(fig, width="stretch")

# TODO 3: tarjetas con los KPIs, una columna para cada uno
c1, c2, c3 = st.columns(3)
c1.metric("Total units", f"{df['units'].sum():,}")
c2.metric("Revenue", f"${df['revenue'].sum():,.0f}")
c3.metric("SKUs", df["sku"].nunique())

# TODO 4: top 10 de skus por ingresos, sumo el revenue de cada sku y ordeno de mayor a menor
top_skus = df.groupby("sku", as_index=False)["revenue"].sum().nlargest(10, "revenue")
fig_top = px.bar(top_skus, x="sku", y="revenue", title="Top 10 SKUs by revenue")
st.plotly_chart(fig_top, width="stretch")

# TODO 5 (reto): las filas filtradas dentro de un expander para que no ocupen tanto espacio
with st.expander("Ver datos filtrados"):
    st.dataframe(df, width="stretch")
