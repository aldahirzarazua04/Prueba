"""Activity 3 starter: What-if inventory simulator.

Run from the kit root:   streamlit run session2/activity3_simulator/starter.py

Formulas (protection period T = lead time + review period):
    z             = NormalDist().inv_cdf(service_level)
    safety_stock  = z * sigma_daily * sqrt(T)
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


def compute_policy(mean_d: float, std_d: float, lead: int, review: int, service: float):
    """TODO 1-3: z, safety stock and reorder point for protection period T = lead + review."""
    z = NormalDist().inv_cdf(service)
    safety_stock = z * std_d * sqrt(lead + review)
    reorder_point = mean_d * (lead + review) + safety_stock
    return z, safety_stock, reorder_point


# TODO 5: save_scenario() appends the current scenario to st.session_state.scenarios.
# A form button's on_click runs BEFORE the script reruns, so the values are read
# from st.session_state (the widget keys), which already hold the submitted values.
def save_scenario():
    s = st.session_state
    _, ss, rop = compute_policy(
        stats.loc[s.sku, "mean_daily"], stats.loc[s.sku, "std_daily"],
        s.lead, s.review, s.service,
    )
    s.scenarios.append({
        "sku": s.sku,
        "lead (days)": s.lead,
        "review (days)": s.review,
        "service": s.service,
        "safety stock": round(ss),
        "reorder point": round(rop),
    })


with st.form("params"):
    sku = st.selectbox("SKU", stats.index, key="sku")
    lead = st.number_input("Lead time (days)", 1, 60, 7, key="lead")
    review = st.number_input("Review period (days)", 0, 30, 7, key="review")
    service = st.slider("Service level", 0.80, 0.999, 0.95, 0.005, key="service")
    st.form_submit_button("Simulate", on_click=save_scenario)

mean_d = stats.loc[sku, "mean_daily"]
std_d = stats.loc[sku, "std_daily"]

z, safety_stock, reorder_point = compute_policy(mean_d, std_d, lead, review, service)

c1, c2, c3 = st.columns(3)
c1.metric("z-score", f"{z:.2f}")
c2.metric("Safety stock (units)", f"{safety_stock:,.0f}")
c3.metric("Reorder point (units)", f"{reorder_point:,.0f}")

st.subheader("Saved scenarios")
# TODO 4: show st.session_state.scenarios as a DataFrame (st.dataframe)
if st.session_state.scenarios:
    st.dataframe(pd.DataFrame(st.session_state.scenarios), width="stretch", hide_index=True)
else:
    st.caption("No saved scenarios yet. Press Simulate to save one.")
st.button("Reset", on_click=reset_scenarios)


# TODO 6 (stretch): simulate 90 days of random demand and count stockout days.
def simulate_stockouts(mean_d, std_d, lead, review, reorder_point, days=90, seed=0):
    """(s, S)-style simulation checked daily.

    Each day: receive orders due today, then serve demand ~ N(mean_d, std_d).
    When inventory position (on hand + on order) <= reorder_point, order up to
    reorder_point + one cycle of demand (mean_d * max(review, 1)); it arrives
    `lead` days later. A stockout day is a day whose demand exceeds on-hand stock.
    """
    rng = np.random.default_rng(seed)
    cycle_qty = mean_d * max(review, 1)
    on_hand = reorder_point + cycle_qty
    pipeline = {}  # arrival day -> qty
    rows = []
    for day in range(days):
        on_hand += pipeline.pop(day, 0.0)
        demand = max(rng.normal(mean_d, std_d), 0.0)
        stockout = demand > on_hand
        on_hand = max(on_hand - demand, 0.0)
        position = on_hand + sum(pipeline.values())
        if position <= reorder_point:
            pipeline[day + lead] = pipeline.get(day + lead, 0.0) + (reorder_point + cycle_qty - position)
        rows.append({"day": day + 1, "demand": demand, "on hand": on_hand, "stockout": stockout})
    return pd.DataFrame(rows)


with st.expander("Stretch: 90-day stockout simulation"):
    seed = st.number_input("Random seed", 0, 10_000, 0)
    sim = simulate_stockouts(mean_d, std_d, lead, review, reorder_point, seed=int(seed))
    stockouts = int(sim["stockout"].sum())
    d1, d2 = st.columns(2)
    d1.metric("Stockout days (of 90)", stockouts)
    d2.metric("Simulated fill days", f"{1 - stockouts / 90:.1%}")
    st.line_chart(sim.set_index("day")[["demand", "on hand"]])
