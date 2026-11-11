"""Actividad 3 - Simulador de inventario (Streamlit).

Política de revisión periódica: cada `review` días se revisa el inventario y
se pide lo necesario para subir la posición de inventario hasta el punto de
reorden (nivel objetivo). El pedido llega `lead` días después.
"""
from math import sqrt
from statistics import NormalDist

import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Simulador de inventario", page_icon="📦")
st.title("📦 Simulador de inventario")

if "scenarios" not in st.session_state:
    st.session_state.scenarios = []


# ---------------------------------------------------------------------------
# Cálculos (TODO 1-3)
# ---------------------------------------------------------------------------
def calcular(media, sigma, lead, review, service):
    # TODO 1: factor z para el nivel de servicio
    z = NormalDist().inv_cdf(service)
    # TODO 2: inventario de seguridad
    safety_stock = z * sigma * sqrt(lead + review)
    # TODO 3: punto de reorden
    reorder_point = media * (lead + review) + safety_stock
    return z, safety_stock, reorder_point


# ---------------------------------------------------------------------------
# TODO 5: guardar escenario (callback del botón del formulario)
# ---------------------------------------------------------------------------
def save_scenario():
    s = st.session_state
    z, ss, rop = calcular(s.media, s.sigma, s.lead, s.review, s.service)
    s.scenarios.append({
        "Demanda media/día": s.media,
        "Desv. estándar": s.sigma,
        "Tiempo de entrega (días)": s.lead,
        "Periodo de revisión (días)": s.review,
        "Nivel de servicio": s.service,
        "z": round(z, 3),
        "Inventario de seguridad": round(ss, 1),
        "Punto de reorden": round(rop, 1),
    })


def reset_scenarios():
    st.session_state.scenarios = []


# ---------------------------------------------------------------------------
# Entradas
# ---------------------------------------------------------------------------
with st.form("parametros"):
    c1, c2 = st.columns(2)
    c1.number_input("Demanda media diaria", min_value=0.0, value=100.0, step=5.0, key="media")
    c2.number_input("Desviación estándar diaria", min_value=0.0, value=20.0, step=1.0, key="sigma")
    c1.number_input("Tiempo de entrega (días)", min_value=0, value=5, step=1, key="lead")
    c2.number_input("Periodo de revisión (días)", min_value=0, value=7, step=1, key="review")
    st.slider("Nivel de servicio", min_value=0.50, max_value=0.999, value=0.95, step=0.005,
              format="%.3f", key="service")
    st.form_submit_button("Guardar escenario", on_click=save_scenario)

s = st.session_state
z, safety_stock, reorder_point = calcular(s.media, s.sigma, s.lead, s.review, s.service)

m1, m2, m3 = st.columns(3)
m1.metric("z", f"{z:.3f}")
m2.metric("Inventario de seguridad", f"{safety_stock:,.1f}")
m3.metric("Punto de reorden", f"{reorder_point:,.1f}")

# ---------------------------------------------------------------------------
# TODO 4: escenarios guardados
# ---------------------------------------------------------------------------
st.subheader("Escenarios guardados")
if s.scenarios:
    st.dataframe(pd.DataFrame(s.scenarios))
else:
    st.info("Aún no hay escenarios. Ajusta los parámetros y pulsa *Guardar escenario*.")
st.button("Reiniciar escenarios", on_click=reset_scenarios)

# ---------------------------------------------------------------------------
# TODO 6 (reto): simulación de 90 días
# ---------------------------------------------------------------------------
st.subheader("Reto: simulación de 90 días")
dias = 90
semilla = st.number_input("Semilla aleatoria", min_value=0, value=42, step=1)


def simular(media, sigma, lead, review, nivel_objetivo, dias=90, seed=42):
    rng = np.random.default_rng(seed)
    demanda = np.maximum(rng.normal(media, sigma, dias), 0).round()
    on_hand = nivel_objetivo          # se arranca con el nivel objetivo en mano
    llegadas = {}                     # día -> cantidad que llega
    periodo = max(int(review), 1)
    filas = []
    for d in range(dias):
        on_hand += llegadas.pop(d, 0)
        if d % periodo == 0:          # día de revisión
            en_transito = sum(llegadas.values())
            pedido = max(nivel_objetivo - (on_hand + en_transito), 0)
            if pedido > 0:
                llegadas[d + int(lead)] = llegadas.get(d + int(lead), 0) + pedido
        else:
            pedido = 0
        vendido = min(on_hand, demanda[d])
        desabasto = demanda[d] > on_hand
        on_hand -= vendido
        filas.append({"Día": d + 1, "Demanda": demanda[d], "Pedido": pedido,
                      "Inventario final": on_hand, "Desabasto": desabasto})
    return pd.DataFrame(filas)


sim = simular(s.media, s.sigma, s.lead, s.review, reorder_point, dias, int(semilla))
dias_desabasto = int(sim["Desabasto"].sum())
st.metric("Días con desabasto", f"{dias_desabasto} de {dias}",
          help=f"Disponibilidad simulada: {1 - dias_desabasto / dias:.1%}")
st.line_chart(sim.set_index("Día")[["Inventario final", "Demanda"]])
