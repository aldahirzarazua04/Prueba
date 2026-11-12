"""Actividad 4: mi versión optimizada de slow_app.py (Orders Explorer).

Se corre desde la raíz del kit: streamlit run session2/activity4_clinic/mi_app.py

Mi diagnóstico con los tiempos por etapa de la barra lateral de slow_app.py:

1. "3 revenue (row by row)" era lo más lento (~2.5 s cada vez que movía un filtro).
   Causa: el apply con axis=1 calcula qty * unit_price renglón por renglón en
   Python (500 mil veces). Lo cambié por una multiplicación de columnas.

2. "1 load csv" y "2 parse dates" (~0.5 s y ~1.8 s) se repetían en cada clic.
   Causa: Streamlit vuelve a correr todo el script con cada interacción, entonces
   volvía a leer el CSV de 30 MB y a convertir las fechas aunque los datos no
   cambian. Lo arreglé con @st.cache_data, guardando el CSV como parquet y usando
   columnas tipo category.

3. "7 top customers (loop)" (~1-2 s).
   Causa: el for recorre los 500 clientes y en cada vuelta filtra toda la tabla.
   Lo cambié por un groupby que lo hace en una sola pasada.

4. "6 monthly totals (loop)": mismo problema que el 3 pero por mes. También groupby.

5. "5 filter": el df.copy() duplicaba toda la tabla sin necesidad. Lo quité.
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from timing import reset_timings, show_timings, stage

KIT = Path(__file__).resolve().parents[2]

st.set_page_config(page_title="Orders Explorer (fast)", layout="wide")
st.title("Orders Explorer (optimizado)")
reset_timings()


# Mejora 1: cache. Todo lo que no depende de los filtros lo meto en esta función
# para que solo se ejecute la primera vez y después Streamlit use el resultado guardado
@st.cache_data
def load_data():
    parquet = KIT / "data" / "orders_large.parquet"

    with stage("1 load (parquet + category)"):
        # Mejora 2: parquet. La primera vez leo el CSV y lo guardo como parquet,
        # que se lee mucho más rápido y ya guarda los tipos de cada columna
        if parquet.exists():
            df = pd.read_parquet(parquet)
        else:
            # Mejora 3: columnas de texto que se repiten mucho como category
            df = pd.read_csv(KIT / "data" / "orders_large.csv",
                             dtype={"customer_id": "category", "sku": "category", "region": "category",
                                    "warehouse": "category", "status": "category"})
            df["order_date"] = pd.to_datetime(df["order_date"], format="%Y-%m-%d")
            df.to_parquet(parquet, index=False)

    with stage("2 parse dates"):
        # las fechas ya vienen convertidas del parquet, solo saco el mes "YYYY-MM"
        df["month"] = df["order_date"].dt.to_period("M").astype(str)

    with stage("3 revenue (vectorizado)"):
        # Mejora 4: vectorizar. Multiplico las dos columnas completas de una vez
        df["revenue"] = df["qty"] * df["unit_price"]

    with stage("4 join sku table"):
        skus = pd.read_csv(KIT / "data" / "sku_params.csv")
        df = df.merge(skus[["sku", "category"]], on="sku", how="left")

    return df


df = load_data()

region = st.sidebar.selectbox("Region", ["All"] + sorted(df["region"].unique()))
status = st.sidebar.selectbox("Status", ["All"] + sorted(df["status"].unique()))

with stage("5 filter"):
    view = df  # ya no hago df.copy(), el filtro de abajo crea una tabla nueva
    if region != "All":
        view = view[view["region"] == region]
    if status != "All":
        view = view[view["status"] == status]

# Mejora 5: groupby en lugar de los ciclos for
with stage("6 monthly totals (groupby)"):
    monthly = view.groupby("month")["revenue"].sum().reset_index()

with stage("7 top customers (groupby)"):
    # observed=True para que solo salgan los clientes que sí están en el filtro
    totals = view.groupby("customer_id", observed=True)["revenue"].sum()
    top = totals.nlargest(10).rename_axis("customer_id").reset_index()
    top["customer_id"] = top["customer_id"].astype(str)  # para que la gráfica quede igual

with stage("8 charts"):
    st.plotly_chart(px.line(monthly, x="month", y="revenue", title="Monthly revenue"), width="stretch")
    st.plotly_chart(px.bar(top, x="customer_id", y="revenue", title="Top 10 customers"), width="stretch")

st.caption(f"{len(view):,} orders in view")
show_timings()
