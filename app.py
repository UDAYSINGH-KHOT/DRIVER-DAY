"""Web app: streamlit run app.py"""
from datetime import date, timedelta

import pandas as pd
import streamlit as st

from planner.data import load, worked
from planner.model import DAYS, EarningsModel, backtest
from planner.schedule import best_window, forecast, review_leave

st.set_page_config(page_title="Driver Leave Planner")
st.title("Driver Leave & Service Planner")

upload = st.sidebar.file_uploader("Trip log CSV", type="csv")
hmm = st.sidebar.checkbox("Hours are H.MM (6.38 = 6h 38m)", value=True)
try:
    df = load(upload or "data/data.csv", hmm=hmm)
    model = EarningsModel().fit(df)
except ValueError as err:
    st.error(str(err))
    st.stop()
driver = st.sidebar.selectbox("Driver", list(model.rate.index))
avoid_text = st.sidebar.text_input("Festival / surge dates to keep working", "2026-12-25, 2026-12-31")
try:
    avoid = [pd.Timestamp(x.strip()) for x in avoid_text.split(",") if x.strip()]
except ValueError:
    st.sidebar.error("Use dates like 2026-12-25")
    st.stop()

bt = backtest(df)
if bt["tested"] < 20 or not bt["beats_baseline"]:
    st.warning("Small sample: weekday differences are not proven yet. Treat the picks as hints.")

plan_tab, leave_tab, data_tab = st.tabs(["Plan a day off", "Approve leave", "Analysis"])

with plan_tab:
    start = st.date_input("From", date.today() + timedelta(days=1))
    horizon = st.slider("Look ahead (days)", 7, 30, 14)
    length = st.slider("Days needed", 1, 5, 1)
    table = forecast(model, start, horizon, driver, avoid)
    for o in best_window(table, length):
        st.success(f"{o['start']:%a %d %b} to {o['end']:%a %d %b}: about ₹{o['loss']:,.0f} forgone")
    st.bar_chart(table.set_index("date")["expected"])

with leave_tab:
    st.session_state.setdefault("approved", [])
    wanted = st.date_input("Requested date", date.today() + timedelta(days=1))
    max_off = st.number_input("Max drivers off per day", 1, 50, 1)
    result = review_leave(model, driver, wanted, st.session_state.approved, max_off, avoid=avoid)
    if result["approve"]:
        st.success(f"OK to approve. Expected earnings ₹{result['expected_loss']:,.0f}")
        if st.button("Approve"):
            st.session_state.approved.append((driver, wanted))
            st.rerun()
    else:
        st.error("Not recommended: " + ", ".join(result["reasons"]))
        if result["alternative"] is not None:
            st.info(f"Try {result['alternative']:%a %d %b} instead")
    if st.session_state.approved:
        st.table(pd.DataFrame(st.session_state.approved, columns=["driver", "date"]))

with data_tab:
    w = worked(df[df["driver"] == driver])
    st.caption("Expected earnings per hour by weekday")
    rates = pd.DataFrame({"day": DAYS, "per_hour": [model.predict(d, driver)["per_hour"] for d in range(7)]})
    st.bar_chart(rates, x="day", y="per_hour", sort=False)
    st.caption("Hours online vs gross earnings")
    st.scatter_chart(w, x="hours", y="gross_earnings")
    st.dataframe(model.weekday_table(driver).round(0), hide_index=True)
