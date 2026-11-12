"""Actividad 3: Simulador de inventario "¿qué pasaría si...?"

Se ejecuta desde la raíz del kit:
    streamlit run session2/activity3_simulator/starter.py

Fórmulas (periodo de protección T = tiempo de entrega + periodo de revisión):
    z = NormalDist().inv_cdf(nivel_de_servicio)
    inventario_seguridad = z * desviacion_diaria * sqrt(T)
    punto_reorden = demanda_media_diaria * T + inventario_seguridad
"""
from math import sqrt
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd
import streamlit as st

DATA = Path(__file__).resolve().parents[2] / "data" / "sales_daily.csv"

st.set_page_config(page_title="Simulador de inventario", layout="wide")
st.title("Simulador de inventario: ¿qué pasaría si...?")


@st.cache_data
def load_stats() -> pd.DataFrame:
    """Calcula la demanda media y la desviación estándar diaria de cada SKU."""
    df = pd.read_csv(DATA, parse_dates=["date"])
    # Sumo las ventas de todas las regiones para tener la demanda total por día
    daily = df.groupby(["sku", "date"], as_index=False)["units"].sum()
    return daily.groupby("sku")["units"].agg(mean_daily="mean", std_daily="std").reset_index()


stats = load_stats().set_index("sku")

# La lista de escenarios vive en session_state para no perderse en cada rerun
if "scenarios" not in st.session_state:
    st.session_state.scenarios = []


def reset_scenarios():
    """Callback del botón Reiniciar: vacía la lista de escenarios guardados."""
    st.session_state.scenarios = []


def compute(mean_d, std_d, lead, review, service):
    """Regresa (z, inventario de seguridad, punto de reorden) para un SKU y una política."""
    protection = lead + review  # periodo de protección T = entrega + revisión
    # TODO 1: valor z del nivel de servicio deseado (por ejemplo 0.95 -> 1.64)
    z = NormalDist().inv_cdf(service)
    # TODO 2: el inventario de seguridad cubre la variabilidad de la demanda durante T
    safety_stock = z * std_d * sqrt(protection)
    # TODO 3: punto de reorden = demanda esperada durante T + inventario de seguridad
    reorder_point = mean_d * protection + safety_stock
    return z, safety_stock, reorder_point


# TODO 5: callback del botón del formulario. Se ejecuta antes del rerun, por eso
# leo los valores de los controles desde st.session_state usando sus keys.
# Uso append para AGREGAR el escenario a la lista sin sobrescribir los anteriores.
def save_scenario():
    state = st.session_state
    _, safety, rop = compute(stats.loc[state.sku, "mean_daily"], stats.loc[state.sku, "std_daily"],
                             state.lead, state.review, state.service)
    state.scenarios.append({
        "SKU": state.sku,
        "Entrega (días)": state.lead,
        "Revisión (días)": state.review,
        "Nivel de servicio": state.service,
        "Inventario de seguridad": round(safety, 1),
        "Punto de reorden": round(rop, 1),
    })


# Todos los controles van dentro de un st.form: la app solo se recalcula al enviar
with st.form("params"):
    sku = st.selectbox("SKU", stats.index, key="sku")
    lead = st.number_input("Tiempo de entrega (días)", 1, 60, 7, key="lead")
    review = st.number_input("Periodo de revisión (días)", 0, 30, 7, key="review")
    service = st.slider("Nivel de servicio", 0.80, 0.999, 0.95, 0.005, key="service")
    st.form_submit_button("Simular y guardar escenario", on_click=save_scenario)

mean_d = stats.loc[sku, "mean_daily"]
std_d = stats.loc[sku, "std_daily"]

# Reutilizo la misma función de cálculo para no duplicar las fórmulas
z, safety_stock, reorder_point = compute(mean_d, std_d, lead, review, service)

c1, c2, c3 = st.columns(3)
c1.metric("Valor z", f"{z:.2f}")
c2.metric("Inventario de seguridad (unidades)", f"{safety_stock:,.0f}")
c3.metric("Punto de reorden (unidades)", f"{reorder_point:,.0f}")

st.subheader("Escenarios guardados")
# TODO 4: muestro todos los escenarios guardados en una tabla
if st.session_state.scenarios:
    st.dataframe(pd.DataFrame(st.session_state.scenarios))
else:
    st.caption("Aún no hay escenarios. Pulsa «Simular y guardar escenario» para agregar uno.")
st.button("Reiniciar", on_click=reset_scenarios)  # el callback limpia los escenarios


# TODO 6 (reto): simular 90 días de demanda aleatoria y contar los días de desabasto.
def simulate(mean_d, std_d, lead, review, reorder_point, days=90, seed=0):
    """Revisión periódica: cada `review` días (diario si es 0), si la posición de
    inventario es menor o igual al punto de reorden, pido lo necesario para volver
    a ese nivel. El pedido llega `lead` días después. Un día de desabasto es cuando
    la demanda supera el inventario disponible."""
    rng = np.random.default_rng(seed)  # semilla fija para que el resultado se pueda repetir
    on_hand = reorder_point            # la simulación empieza con el inventario completo
    pipeline = {}                      # día de llegada -> unidades pedidas en camino
    step = max(int(review), 1)
    rows = []
    for d in range(days):
        on_hand += pipeline.pop(d, 0)  # recibo los pedidos que llegan hoy
        if d % step == 0:              # día de revisión
            position = on_hand + sum(pipeline.values())  # disponible + en camino
            if position <= reorder_point:
                qty = reorder_point - position
                pipeline[d + int(lead)] = pipeline.get(d + int(lead), 0) + qty
        demand = max(rng.normal(mean_d, std_d), 0)  # demanda aleatoria, nunca negativa
        stockout = demand > on_hand
        on_hand = max(on_hand - demand, 0)
        rows.append({"Día": d + 1, "Demanda": demand, "Inventario": on_hand, "Desabasto": stockout})
    return pd.DataFrame(rows)


st.subheader("Reto: simulación de 90 días")
seed = st.number_input("Semilla aleatoria", 0, 10_000, 42)
sim = simulate(mean_d, std_d, lead, review, reorder_point, seed=int(seed))
stockouts = int(sim["Desabasto"].sum())
st.metric("Días con desabasto (de 90)", stockouts)
st.line_chart(sim.set_index("Día")[["Inventario", "Demanda"]])
