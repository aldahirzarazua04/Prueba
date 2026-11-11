"""Simulador de inventario de seguridad y punto de reorden (Sesión 2, Actividad 3).

Ejecutar con:
    python -m streamlit run session2/activity3_simulator/starter.py

Datos: si existe `demand.csv` junto a este archivo (columnas `date`, `sku`,
`demand`) se usa ese archivo; también se puede subir uno desde la barra
lateral. Si no hay ninguno, se genera un conjunto de demostración con semilla
fija para que la app funcione desde el primer arranque.
"""

from math import sqrt
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd
import streamlit as st

DATA_PATH = Path(__file__).with_name("demand.csv")
SIM_DAYS = 90


# ---------------------------------------------------------------------------
# Carga de datos
# ---------------------------------------------------------------------------
@st.cache_data
def demo_data(days: int = 180, seed: int = 42) -> pd.DataFrame:
    """Demanda diaria sintética para tres SKU (solo para demostración)."""
    rng = np.random.default_rng(seed)
    params = {"SKU-A": (120, 25), "SKU-B": (60, 18), "SKU-C": (30, 12)}
    dates = pd.date_range("2025-01-01", periods=days, freq="D")
    frames = [
        pd.DataFrame(
            {
                "date": dates,
                "sku": sku,
                "demand": np.clip(rng.normal(mu, sd, days), 0, None).round(),
            }
        )
        for sku, (mu, sd) in params.items()
    ]
    return pd.concat(frames, ignore_index=True)


@st.cache_data
def load_csv(source) -> pd.DataFrame:
    df = pd.read_csv(source, parse_dates=["date"])
    missing = {"date", "sku", "demand"} - set(df.columns)
    if missing:
        raise ValueError(f"Faltan columnas en el CSV: {sorted(missing)}")
    return df


def get_data() -> tuple[pd.DataFrame, str]:
    uploaded = st.sidebar.file_uploader("CSV de demanda (date, sku, demand)", type="csv")
    if uploaded is not None:
        return load_csv(uploaded), f"archivo subido: {uploaded.name}"
    if DATA_PATH.exists():
        return load_csv(DATA_PATH), f"archivo local: {DATA_PATH.name}"
    return demo_data(), "datos de demostración (sintéticos)"


# ---------------------------------------------------------------------------
# Cálculos
# ---------------------------------------------------------------------------
def reorder_metrics(mean: float, sigma: float, lead: int, review: int, service: float):
    """Devuelve (z, inventario de seguridad, punto de reorden)."""
    # TODO 1: z del nivel de servicio
    z = NormalDist().inv_cdf(service)
    # TODO 2: inventario de seguridad
    safety_stock = z * sigma * sqrt(lead + review)
    # TODO 3: punto de reorden
    reorder_point = mean * (lead + review) + safety_stock
    return z, safety_stock, reorder_point


def simulate_stockouts(mean: float, sigma: float, reorder_point: float,
                       lead: int, review: int, days: int = SIM_DAYS, seed: int = 0):
    """TODO 6: simula una política de revisión periódica (order-up-to).

    Cada `review` días se pide hasta el punto de reorden (nivel objetivo) menos
    la posición de inventario; el pedido llega `lead` días después. Un día con
    desabasto es aquel en que la demanda supera el inventario disponible.
    """
    rng = np.random.default_rng(seed)
    demand = np.clip(rng.normal(mean, sigma, days), 0, None)

    on_hand = reorder_point
    pipeline: dict[int, float] = {}  # día de llegada -> cantidad
    rows = []
    for day in range(days):
        on_hand += pipeline.pop(day, 0.0)
        if day % review == 0:
            position = on_hand + sum(pipeline.values())
            qty = max(reorder_point - position, 0.0)
            if qty > 0:
                pipeline[day + lead] = pipeline.get(day + lead, 0.0) + qty
        served = min(on_hand, demand[day])
        stockout = demand[day] > on_hand
        on_hand -= served
        rows.append({"día": day + 1, "demanda": demand[day],
                     "inventario": on_hand, "desabasto": stockout})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Estado de la sesión
# ---------------------------------------------------------------------------
if "scenarios" not in st.session_state:
    st.session_state.scenarios = []


def save_scenario(sku, lead, review, service, safety_stock, reorder_point):
    """TODO 5: agrega el escenario actual a la lista guardada."""
    st.session_state.scenarios.append(
        {
            "sku": sku,
            "entrega (días)": lead,
            "revisión (días)": review,
            "servicio": service,
            "inventario de seguridad": round(safety_stock, 1),
            "punto de reorden": round(reorder_point, 1),
        }
    )


def reset_scenarios():
    st.session_state.scenarios = []


# ---------------------------------------------------------------------------
# Interfaz
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Simulador de inventario", layout="wide")
st.title("Simulador de inventario de seguridad y punto de reorden")

data, source = get_data()
st.caption(f"Fuente de datos: {source}")

st.sidebar.header("Parámetros")
sku = st.sidebar.selectbox("SKU", sorted(data["sku"].unique()))
lead = st.sidebar.slider("Tiempo de entrega (días)", 1, 30, 7)
review = st.sidebar.slider("Periodo de revisión (días)", 1, 30, 7)
service = st.sidebar.slider("Nivel de servicio", 0.80, 0.995, 0.95, step=0.005, format="%.3f")

series = data.loc[data["sku"] == sku, "demand"]
mean, sigma = float(series.mean()), float(series.std(ddof=1))
z, safety_stock, reorder_point = reorder_metrics(mean, sigma, lead, review, service)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Demanda media diaria", f"{mean:,.1f}")
c2.metric("Desviación diaria", f"{sigma:,.1f}")
c3.metric("Inventario de seguridad", f"{safety_stock:,.1f}", help=f"z = {z:.3f}")
c4.metric("Punto de reorden", f"{reorder_point:,.1f}")

with st.form("scenario_form"):
    st.write(
        f"Escenario actual: **{sku}**, entrega {lead} d, revisión {review} d, "
        f"servicio {service:.1%}"
    )
    st.form_submit_button(
        "Guardar escenario",
        on_click=save_scenario,
        args=(sku, lead, review, service, safety_stock, reorder_point),
    )

# TODO 4: mostrar escenarios guardados
st.subheader("Escenarios guardados")
if st.session_state.scenarios:
    st.dataframe(pd.DataFrame(st.session_state.scenarios), width="stretch")
else:
    st.info("Aún no hay escenarios guardados.")
st.button("Reiniciar escenarios", on_click=reset_scenarios)

# TODO 6 (reto opcional): simulación de 90 días
st.subheader(f"Simulación de {SIM_DAYS} días")
seed = st.number_input("Semilla aleatoria", min_value=0, value=0, step=1)
sim = simulate_stockouts(mean, sigma, reorder_point, lead, review, seed=int(seed))
stockout_days = int(sim["desabasto"].sum())
s1, s2 = st.columns(2)
s1.metric("Días con desabasto", f"{stockout_days} de {SIM_DAYS}")
s2.metric("Disponibilidad simulada", f"{1 - stockout_days / SIM_DAYS:.1%}")
st.line_chart(sim.set_index("día")[["demanda", "inventario"]])
