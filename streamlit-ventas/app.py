"""Actividad 1: dashboard de ventas diarias con Streamlit.

Ruta del CSV: en el kit los datos viven en ../../data/sales_daily.csv.
En este repositorio el CSV está junto a app.py, por eso se usa
Path(__file__).parent / "sales_daily.csv".
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

DATA_PATH = Path(__file__).resolve().parent / "sales_daily.csv"

st.set_page_config(page_title="Ventas diarias", layout="wide")


@st.cache_data
def load_sales(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, parse_dates=["date"])


df = load_sales(DATA_PATH)

st.title("Ventas diarias")

# --- Filtros -----------------------------------------------------------------
st.sidebar.header("Filtros")
regions = sorted(df["region"].unique())
categories = sorted(df["category"].unique())
sel_regions = st.sidebar.multiselect("Región", regions, default=regions)
sel_categories = st.sidebar.multiselect("Categoría", categories, default=categories)

filtered = df[df["region"].isin(sel_regions) & df["category"].isin(sel_categories)]

if filtered.empty:
    st.warning("No hay datos para los filtros seleccionados.")
    st.stop()

# --- KPIs --------------------------------------------------------------------
k1, k2, k3 = st.columns(3)
k1.metric("Unidades", f"{int(filtered['units'].sum()):,}")
k2.metric("Ingresos", f"${filtered['revenue'].sum():,.0f}")
k3.metric("SKUs", filtered["sku"].nunique())

# --- Gráfica 1: unidades diarias ---------------------------------------------
daily = filtered.groupby("date", as_index=False)["units"].sum()
fig_daily = px.line(daily, x="date", y="units", title="Unidades diarias",
                    labels={"date": "Fecha", "units": "Unidades"})
st.plotly_chart(fig_daily, width="stretch")

# --- Gráfica 2: top 10 SKUs por ingresos -------------------------------------
top = (filtered.groupby("sku", as_index=False)["revenue"].sum()
       .nlargest(10, "revenue").sort_values("revenue"))
fig_top = px.bar(top, x="revenue", y="sku", orientation="h",
                 title="Top 10 SKUs por ingresos",
                 labels={"revenue": "Ingresos", "sku": "SKU"})
st.plotly_chart(fig_top, width="stretch")

# --- Opcional: filas filtradas -----------------------------------------------
with st.expander(f"Ver filas filtradas ({len(filtered):,})"):
    st.dataframe(filtered, width="stretch", hide_index=True)
