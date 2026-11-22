"""Activity 7 starter: replenishment optimizer.

Run from the kit root: streamlit run session3/activity7_optimizer/starter.py

You get: next-N-weeks demand per SKU (seasonal-naive stand-in for your Activity 6
forecast), sliders and the LP variables. You build: objective, constraints,
infeasibility message and the cost-vs-service chart.

Model: decide q[s] (order qty) and u[s] (shortage)
    minimize    sum(unit_cost[s] * q[s] + penalty[s] * u[s])
    subject to  u[s] >= need[s] - q[s]                (shortage definition)
                q[s] >= service_floor * need[s]       (minimum service)
                sum(unit_cost[s] * q[s]) <= budget
                sum(unit_volume_m3[s] * q[s]) <= capacity
"""
from pathlib import Path

import numpy as np
import pandas as pd
import pulp as pl
import streamlit as st

KIT = Path(__file__).resolve().parents[2]

st.set_page_config(page_title="Replenishment optimizer", layout="wide")
st.title("Replenishment optimizer")


@st.cache_data
def load_inputs(horizon: int) -> pd.DataFrame:
    weekly = pd.read_csv(KIT / "data" / "weekly_demand.csv", parse_dates=["week_start"])
    params = pd.read_csv(KIT / "data" / "sku_params.csv").set_index("sku")
    rows = []
    for sku, g in weekly.groupby("sku"):
        y = g.sort_values("week_start")["units"].to_numpy(float)
        rows.append({"sku": sku, "forecast": y[-52:][:horizon].sum()})  # seasonal naive
    df = pd.DataFrame(rows).set_index("sku").join(params)
    df["need"] = (df["forecast"] - df["on_hand"]).clip(lower=0).round()
    df["penalty"] = df["unit_price"] * 1.5  # lost-sale cost per missing unit
    return df.reset_index()


def optimize(df: pd.DataFrame, budget: float, capacity: float, service_floor: float):
    prob = pl.LpProblem("replenishment", pl.LpMinimize)
    q = {s: pl.LpVariable("q_" + s.replace("-", "_"), 0) for s in df["sku"]}
    u = {s: pl.LpVariable("u_" + s.replace("-", "_"), 0) for s in df["sku"]}

    # TODO 1: objetivo, lo que cuesta pedir mas la penalizacion por cada unidad que falte
    prob += pl.lpSum(r.unit_cost * q[r.sku] + r.penalty * u[r.sku] for r in df.itertuples())

    # TODO 2: restricciones de cada sku
    for r in df.itertuples():
        prob += u[r.sku] >= r.need - q[r.sku]              # faltante = lo que se necesita menos lo que pido
        prob += q[r.sku] >= service_floor * r.need         # pedir al menos el % minimo de servicio

    # TODO 3: restricciones globales, no pasarse del presupuesto ni del espacio del almacen
    prob += pl.lpSum(r.unit_cost * q[r.sku] for r in df.itertuples()) <= budget
    prob += pl.lpSum(r.unit_volume_m3 * q[r.sku] for r in df.itertuples()) <= capacity

    # TODO 4: resuelvo, si no encuentra solucion optima regreso None para mostrar el error
    prob.solve(pl.PULP_CBC_CMD(msg=False))
    if pl.LpStatus[prob.status] != "Optimal":
        return None

    plan = df[["sku", "need"]].copy()
    qty = [q[s].value() or 0 for s in df["sku"]]
    plan["order_qty"] = [round(x) for x in qty]
    plan["shortage"] = [round(u[s].value() or 0) for s in df["sku"]]
    # el gasto lo saco con la cantidad sin redondear para que cuadre con el presupuesto
    plan["spend"] = (pd.Series(qty) * df["unit_cost"]).round(2)
    return plan


horizon = st.sidebar.slider("Horizon (weeks)", 4, 12, 8)
df = load_inputs(horizon)
full_cost = float((df["need"] * df["unit_cost"]).sum())
full_volume = float((df["need"] * df["unit_volume_m3"]).sum())

budget_pct = st.sidebar.slider("Budget (% of full-need cost)", 20, 120, 60)
cap_pct = st.sidebar.slider("Capacity (% of full-need volume)", 20, 120, 80)
service = st.sidebar.slider("Minimum service per SKU", 0.0, 1.0, 0.0, 0.05)

budget, capacity = full_cost * budget_pct / 100, full_volume * cap_pct / 100
st.caption(f"Full need costs ${full_cost:,.0f} and takes {full_volume:,.1f} m3. "
           f"Budget ${budget:,.0f}, capacity {capacity:,.1f} m3.")

try:
    plan = optimize(df, budget, capacity, service)
except NotImplementedError:
    st.info("Implement optimize() (TODOs 1-4) to see the recommended plan.")
    st.stop()

if plan is None:
    st.error("No feasible plan: the minimum service is too high for this budget or capacity. "
             "Lower the service floor or raise the budget.")
    st.stop()

# TODO 5: resumen del plan y la tabla con lo que se pide de cada sku
c1, c2, c3 = st.columns(3)
c1.metric("Total spend", f"${plan['spend'].sum():,.0f}")
c2.metric("Units short", f"{plan['shortage'].sum():,.0f}")
c3.metric("Units ordered", f"{plan['order_qty'].sum():,.0f}")
st.dataframe(plan, width="stretch", hide_index=True)

# TODO 6: costo vs servicio, vuelvo a optimizar con presupuestos del 20% al 120%
# (servicio minimo en 0) y veo cuantas unidades faltan en cada caso
st.subheader("Units short vs. budget")
curve = []
for pct in range(20, 121, 10):
    p = optimize(df, full_cost * pct / 100, capacity, 0.0)
    if p is not None:
        curve.append({"budget %": pct, "units short": p["shortage"].sum()})
st.line_chart(pd.DataFrame(curve), x="budget %", y="units short")
st.caption("La capacidad se queda en el valor del slider, por eso arriba de cierto presupuesto "
           "ya no baja el faltante: ahi el limite es el espacio, no el dinero.")
