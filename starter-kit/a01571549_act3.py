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
    """Return (z, safety_stock, reorder_point) for one SKU and policy."""
    protection = lead + review  # protection period T = lead time + review period
    # TODO 1: z-score of the target service level (e.g. 0.95 -> 1.64)
    z = NormalDist().inv_cdf(service)
    # TODO 2: safety stock covers demand variability during T: z * sigma * sqrt(T)
    safety_stock = z * std_d * sqrt(protection)
    # TODO 3: reorder point = expected demand during T + safety stock
    reorder_point = mean_d * protection + safety_stock
    return z, safety_stock, reorder_point


# TODO 5: callback of the form button. It runs before the rerun, so it reads
# the widget values from st.session_state through their keys and APPENDS
# (never overwrites) the scenario to the saved list.
def save_scenario():
    state = st.session_state
    _, safety, rop = compute(stats.loc[state.sku, "mean_daily"], stats.loc[state.sku, "std_daily"],
                             state.lead, state.review, state.service)
    state.scenarios.append({
        "sku": state.sku,
        "lead": state.lead,
        "review": state.review,
        "service": state.service,
        "safety_stock": round(safety, 1),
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
# TODO 4: show every saved scenario as a table
if st.session_state.scenarios:
    st.dataframe(pd.DataFrame(st.session_state.scenarios))
else:
    st.caption("No scenarios yet. Press Simulate to save one.")
st.button("Reset", on_click=reset_scenarios)  # callback clears the saved scenarios


# TODO 6 (stretch): 90 days of random demand, count stockout days.
def simulate(mean_d, std_d, lead, review, reorder_point, days=90, seed=0):
    """Periodic review: every `review` days (daily if 0), when the inventory
    position <= reorder_point, order up to reorder_point. Orders arrive
    `lead` days later. A stockout day is one where demand exceeds on-hand."""
    rng = np.random.default_rng(seed)  # fixed seed -> reproducible results
    on_hand = reorder_point            # start the simulation fully stocked
    pipeline = {}                      # arrival day -> units on order
    step = max(int(review), 1)
    rows = []
    for d in range(days):
        on_hand += pipeline.pop(d, 0)
        if d % step == 0:
            position = on_hand + sum(pipeline.values())
            if position <= reorder_point:
                qty = reorder_point - position
                pipeline[d + int(lead)] = pipeline.get(d + int(lead), 0) + qty
        demand = max(rng.normal(mean_d, std_d), 0)  # random daily demand, never negative
        stockout = demand > on_hand
        on_hand = max(on_hand - demand, 0)
        rows.append({"day": d + 1, "demand": demand, "on_hand": on_hand, "stockout": stockout})
    return pd.DataFrame(rows)


st.subheader("90-day simulation (stretch)")
seed = st.number_input("Random seed", 0, 10_000, 42)
sim = simulate(mean_d, std_d, lead, review, reorder_point, seed=int(seed))
stockouts = int(sim["stockout"].sum())
st.metric("Stockout days (of 90)", stockouts)
st.line_chart(sim.set_index("day")[["on_hand", "demand"]])
