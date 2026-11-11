"""Activity 3 starter: What-if inventory simulator.

Run from the kit root: streamlit run session2/activity3_simulator/starter.py

Formulas (protection period T = lead time + review period):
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


def compute(mean_d, std_d, lead, review, service):
    z = NormalDist().inv_cdf(service)                        # TODO 1
    safety_stock = z * std_d * sqrt(lead + review)           # TODO 2
    reorder_point = mean_d * (lead + review) + safety_stock  # TODO 3
    return z, safety_stock, reorder_point


# TODO 5: save the current form values as a scenario (runs before the rerun,
# so it reads the widget values from session_state through their keys).
def save_scenario():
    s = st.session_state
    m = stats.loc[s.sku, "mean_daily"]
    sd = stats.loc[s.sku, "std_daily"]
    _, ss, rop = compute(m, sd, s.lead, s.review, s.service)
    s.scenarios.append({
        "sku": s.sku,
        "lead": s.lead,
        "review": s.review,
        "service": s.service,
        "safety_stock": round(ss, 1),
        "reorder_point": round(rop, 1),
    })


with st.form("params"):
    sku = st.selectbox("SKU", stats.index, key="sku")
    lead = st.number_input("Lead time (days)", 1, 60, 7, key="lead")
    review = st.number_input("Review period (days)", 0, 30, 7, key="review")
    service = st.slider("Service level", 0.80, 0.999, 0.95, 0.005, key="service")
    st.form_submit_button("Simulate", on_click=save_scenario)

mean_d = stats.loc[sku, "mean_daily"]
std_d = stats.loc[sku, "std_daily"]

z, safety_stock, reorder_point = compute(mean_d, std_d, lead, review, service)

c1, c2, c3 = st.columns(3)
c1.metric("z-score", f"{z:.2f}")
c2.metric("Safety stock (units)", f"{safety_stock:,.0f}")
c3.metric("Reorder point (units)", f"{reorder_point:,.0f}")

st.subheader("Saved scenarios")
# TODO 4
if st.session_state.scenarios:
    st.dataframe(pd.DataFrame(st.session_state.scenarios))
else:
    st.caption("No scenarios yet. Press Simulate to save one.")
st.button("Reset", on_click=reset_scenarios)


# TODO 6 (stretch): 90 days of random demand, count stockout days.
def simulate(mean_d, std_d, lead, review, reorder_point, days=90, seed=0):
    """Periodic review: every `review` days (daily if 0), when the inventory
    position <= reorder_point, order up to reorder_point. Orders arrive
    `lead` days later. A stockout day is one where demand exceeds on-hand."""
    rng = np.random.default_rng(seed)
    on_hand = reorder_point
    pipeline = {}                      # arrival day -> units
    step = max(int(review), 1)
    rows = []
    for d in range(days):
        on_hand += pipeline.pop(d, 0)
        if d % step == 0:
            position = on_hand + sum(pipeline.values())
            if position <= reorder_point:
                qty = reorder_point - position
                pipeline[d + int(lead)] = pipeline.get(d + int(lead), 0) + qty
        demand = max(rng.normal(mean_d, std_d), 0)
        stockout = demand > on_hand
        on_hand = max(on_hand - demand, 0)
        rows.append({"day": d + 1, "demand": demand, "on_hand": on_hand, "stockout": stockout})
    return pd.DataFrame(rows)


st.subheader("90-day simulation (stretch)")
seed = st.number_input("Random seed", 0, 10_000, 42)
sim = simulate(mean_d, std_d, lead, review, reorder_point, seed=int(seed))
stockouts = int(sim["stockout"].sum())
st.metric("Stockout days (of 90)", stockouts, help=f"Fill rate of days: {1 - stockouts / 90:.1%}")
st.line_chart(sim.set_index("day")[["on_hand", "demand"]])
