"""Actividad 4: Orders Explorer optimizado (mi versión de slow_app.py).

Se corre desde la raíz del kit: streamlit run session2/activity4_clinic/mi_app.py

DIAGNÓSTICO (tiempos por etapa de la barra lateral en slow_app.py):

1. "3 revenue (row by row)" fue la etapa más lenta (~2.5 s en cada interacción).
   Causa: df.apply(..., axis=1) recorre las 500,000 filas una por una en Python
   y arma una Serie por cada fila. Solución: vectorizar con qty * unit_price.

2. "2 parse dates" (~1.8 s) y "1 load csv" (~0.5 s) se repiten en CADA clic.
   Causa: Streamlit vuelve a correr todo el script cada vez que cambio un filtro,
   así que relee el CSV de 30 MB, vuelve a convertir las fechas y a formatear el
   mes con strftime, aunque los datos nunca cambian. Solución: @st.cache_data
   para cargar y preparar los datos una sola vez, y guardar una copia en parquet
   (más rápido de leer que el CSV) con columnas de tipo category.

3. "7 top customers (loop)" (~0.9-1.9 s).
   Causa: un ciclo for sobre los 500 clientes que en cada vuelta filtra la tabla
   completa (500 pasadas sobre todos los pedidos). Solución: un solo groupby.

4. "6 monthly totals (loop)" (~0.1-0.2 s). Misma causa que el punto 3 pero con
   24 meses: un filtro completo por mes. Solución: groupby.

5. "5 filter": df.copy() duplica los 500,000 renglones sin necesidad.
   Solución: filtrar directamente con máscaras booleanas.
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st
from timing import reset_timings, show_timings, stage

KIT = Path(__file__).resolve().parents[2]
CSV = KIT / "data" / "orders_large.csv"
PARQUET = KIT / "data" / "orders_large.parquet"

# Columnas de texto con pocos valores distintos: como category ocupan menos
# memoria y los filtros y groupby sobre ellas son más rápidos
CATEGORY_COLS = ["customer_id", "sku", "region", "warehouse", "status"]

st.set_page_config(page_title="Orders Explorer (fast)", layout="wide")
st.title("Orders Explorer (optimizado)")
reset_timings()


# Mejora 1 (caché): esta función solo se ejecuta la primera vez; en los
# siguientes clics Streamlit regresa el resultado guardado.
@st.cache_data
def load_orders() -> pd.DataFrame:
    # Mejora 2 (parquet + category): la primera vez leo el CSV y guardo un
    # parquet; las siguientes veces leo el parquet, que ya trae los tipos.
    if PARQUET.exists():
        df = pd.read_parquet(PARQUET)
    else:
        df = pd.read_csv(CSV, dtype={c: "category" for c in CATEGORY_COLS})
        # Fechas con formato fijo: to_datetime ya no tiene que adivinarlo
        df["order_date"] = pd.to_datetime(df["order_date"], format="%Y-%m-%d")
        try:
            df.to_parquet(PARQUET, index=False)
        except Exception:
            pass  # si no se puede escribir el parquet, la app sigue con el CSV

    # El mes "YYYY-MM" igual que en la app lenta, pero sin strftime fila por fila
    df["month"] = df["order_date"].dt.to_period("M").astype(str).astype("category")

    # Mejora 3 (vectorizar): una sola multiplicación de columnas en vez de apply
    df["revenue"] = df["qty"] * df["unit_price"]

    skus = pd.read_csv(KIT / "data" / "sku_params.csv")
    return df.merge(skus[["sku", "category"]], on="sku", how="left")


with stage("1-4 load + prep (cache, parquet, vectorized)"):
    df = load_orders()

# Las opciones salen de las categorías (ya vienen únicas), mismo orden que antes
region = st.sidebar.selectbox("Region", ["All"] + sorted(df["region"].cat.categories))
status = st.sidebar.selectbox("Status", ["All"] + sorted(df["status"].cat.categories))

with stage("5 filter (sin copy)"):
    view = df
    if region != "All":
        view = view[view["region"] == region]
    if status != "All":
        view = view[view["status"] == status]

# Mejora 4 (groupby): una sola pasada sobre los datos en lugar de un filtro por mes
with stage("6 monthly totals (groupby)"):
    monthly = view.groupby("month", observed=True)["revenue"].sum().reset_index()
    monthly["month"] = monthly["month"].astype(str)

# Mejora 4 (groupby): igual para los clientes, en lugar de 500 filtros
with stage("7 top customers (groupby)"):
    top = (view.groupby("customer_id", observed=True)["revenue"].sum()
           .nlargest(10).rename_axis("customer_id").reset_index())
    top["customer_id"] = top["customer_id"].astype(str)

with stage("8 charts"):
    st.plotly_chart(px.line(monthly, x="month", y="revenue", title="Monthly revenue"), width="stretch")
    st.plotly_chart(px.bar(top, x="customer_id", y="revenue", title="Top 10 customers"), width="stretch")

st.caption(f"{len(view):,} orders in view")
show_timings()
