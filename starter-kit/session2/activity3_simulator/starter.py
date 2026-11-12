"""Actividad 3 starter: simulador de inventario "what-if".

Se corre desde la raíz del kit: streamlit run session2/activity3_simulator/starter.py

Fórmulas (periodo de protección T = tiempo de entrega + periodo de revisión):
    z = NormalDist().inv_cdf(service_level)
    safety_stock = z * sigma_daily * sqrt(T)
    reorder_point = mean_daily * T + safety_stock
"""
from math import sqrt
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd
import streamlit as st

DATA = Path(__file__).resolve().parents[2] / "data" / "sales_daily.csv"

st.set_page_config(page_title="Inventory what-if", layout="wide")
st.title("Inventory what-if simulator")


@st.cache_data
def load_stats() -> pd.DataFrame:
    df = pd.read_csv(DATA, parse_dates=["date"])
    daily = df.groupby(["sku", "date"], as_index=False)["units"].sum()
    return daily.groupby("sku")["units"].agg(mean_daily="mean", std_daily="std").reset_index()


stats = load_stats().set_index("sku")

if "scenarios" not in st.session_state:
    st.session_state.scenarios = []


def reset_scenarios():
    st.session_state.scenarios = []


# Función con las fórmulas de los TODO 1-3. La pongo aquí para usarla tanto en
# save_scenario como en las métricas de abajo y no repetir las fórmulas.
def policy(mean_d, std_d, lead, review, service):
    T = lead + review                          # periodo de protección = entrega + revisión
    z = NormalDist().inv_cdf(service)          # TODO 1: z del nivel de servicio
    safety_stock = z * std_d * sqrt(T)         # TODO 2: inventario de seguridad
    reorder_point = mean_d * T + safety_stock  # TODO 3: punto de reorden
    return z, safety_stock, reorder_point


# TODO 5: save_scenario() agrega un dict (sku, lead, review, service, inventario de
# seguridad y punto de reorden) a st.session_state.scenarios.
# Se la paso al botón del formulario con on_click=save_scenario.
# Como el callback corre antes del rerun, leo los valores con las keys de los widgets.
def save_scenario():
    s = st.session_state
    _, ss, rop = policy(stats.loc[s.sku, "mean_daily"], stats.loc[s.sku, "std_daily"],
                        s.lead, s.review, s.service)
    # append para que se acumulen los escenarios y no se sobrescriban
    s.scenarios.append({"sku": s.sku, "lead": s.lead, "review": s.review, "service": s.service,
                        "safety_stock": round(ss), "reorder_point": round(rop)})


with st.form("params"):
    sku = st.selectbox("SKU", stats.index, key="sku")
    lead = st.number_input("Lead time (days)", 1, 60, 7, key="lead")
    review = st.number_input("Review period (days)", 0, 30, 7, key="review")
    service = st.slider("Service level", 0.80, 0.999, 0.95, 0.005, key="service")
    st.form_submit_button("Simulate", on_click=save_scenario)

mean_d = stats.loc[sku, "mean_daily"]
std_d = stats.loc[sku, "std_daily"]

# TODO 1-3: calculo z, inventario de seguridad y punto de reorden con policy()
z, safety_stock, reorder_point = policy(mean_d, std_d, lead, review, service)

c1, c2, c3 = st.columns(3)
c1.metric("z-score", f"{z:.2f}")
c2.metric("Safety stock (units)", f"{safety_stock:,.0f}")
c3.metric("Reorder point (units)", f"{reorder_point:,.0f}")

st.subheader("Saved scenarios")
# TODO 4: muestro st.session_state.scenarios como DataFrame (st.dataframe)
st.dataframe(pd.DataFrame(st.session_state.scenarios))
st.button("Reset", on_click=reset_scenarios)

# TODO 6 (reto): simular 90 días de demanda aleatoria y contar los días de desabasto.
# Pista: rng.normal(mean_d, std_d) por día; los pedidos llegan `lead` días después
# de que la posición de inventario queda <= reorder_point.
rng = np.random.default_rng(0)        # semilla fija para que siempre salga igual
order_qty = mean_d * max(review, 1)   # cada pedido cubre la demanda de un periodo de revisión
on_hand = reorder_point               # empiezo con inventario en el punto de reorden
pipeline = {}                         # día en que llega -> unidades pedidas
stockout_days = 0
for day in range(90):
    on_hand += pipeline.pop(day, 0)               # llegan los pedidos de hoy
    demand = max(0, rng.normal(mean_d, std_d))    # demanda del día (no negativa)
    if demand > on_hand:                          # no alcanzó el inventario: desabasto
        stockout_days += 1
    on_hand = max(0, on_hand - demand)
    if on_hand + sum(pipeline.values()) <= reorder_point:   # posición de inventario
        pipeline[day + lead] = pipeline.get(day + lead, 0) + order_qty

st.metric("Stockout days (of 90)", stockout_days)
