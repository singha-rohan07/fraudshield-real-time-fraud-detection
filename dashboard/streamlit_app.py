"""
Streamlit dashboard for the Fraud Detection API.

Talks to the FastAPI backend over HTTP — this file has no ML or DB
logic of its own, it's purely a thin UI layer on top of the API.

Run locally:
    export API_BASE_URL=http://localhost:8000/api/v1
    export API_KEY=dev-secret-key
    streamlit run dashboard/streamlit_app.py
"""

import os
import random

import pandas as pd
import requests
import streamlit as st

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000/api/v1")
API_KEY = os.getenv("API_KEY", "dev-secret-key")
HEADERS = {"X-API-Key": API_KEY}

st.set_page_config(page_title="Fraud Detection Dashboard", layout="wide")
st.title("🛡️ Fraud Detection Dashboard")
st.caption("FastAPI + Isolation Forest + Redis, visualized with Streamlit")

tab_test, tab_flagged, tab_stats = st.tabs(
    ["Test a Transaction", "Flagged Transactions", "Stats"]
)

# ---------------------------------------------------------------------------
# Tab 1 — Test a transaction
# ---------------------------------------------------------------------------
with tab_test:
    st.subheader("Score a transaction")
    st.write(
        "Fill in the basic fields, or click **Fill random sample** to "
        "auto-generate the 28 anonymized PCA features (V1–V28) the model expects."
    )

    if "sample_v" not in st.session_state:
        st.session_state.sample_v = [0.0] * 28

    col_a, col_b = st.columns([1, 1])
    with col_a:
        if st.button("🎲 Fill random sample"):
            st.session_state.sample_v = [round(random.uniform(-3, 3), 2) for _ in range(28)]

    with st.form("score_form"):
        c1, c2, c3 = st.columns(3)
        transaction_id = c1.text_input("Transaction ID", value="TXN-001")
        user_id = c2.text_input("User ID", value="user_123")
        amount = c3.number_input("Amount ($)", min_value=0.01, value=250.0)

        c4, c5 = st.columns(2)
        merchant = c4.text_input("Merchant", value="Online Store")
        country = c5.text_input("Country code", value="US")

        with st.expander("Advanced: PCA features (V1–V28)"):
            v_values = {}
            cols = st.columns(4)
            for i in range(1, 29):
                col = cols[(i - 1) % 4]
                v_values[f"V{i}"] = col.number_input(
                    f"V{i}", value=st.session_state.sample_v[i - 1], key=f"v_{i}"
                )

        submitted = st.form_submit_button("Score transaction")

    if submitted:
        payload = {
            "transaction_id": transaction_id,
            "user_id": user_id,
            "amount": amount,
            "merchant": merchant,
            "country": country,
            **v_values,
        }
        try:
            resp = requests.post(f"{API_BASE_URL}/score", json=payload, headers=HEADERS, timeout=10)
            resp.raise_for_status()
            result = resp.json()

            action = result["action"]
            color = {"approve": "green", "review": "orange", "block": "red"}[action]

            st.markdown(f"### Result: :{color}[{action.upper()}]")
            m1, m2, m3 = st.columns(3)
            m1.metric("Risk score", f"{result['risk_score']:.3f}")
            m2.metric("Velocity (1h)", result["velocity_1h"])
            m3.metric("Flagged", "Yes" if result["flagged"] else "No")

            if result["reasons"]:
                st.write("**Reason codes:**")
                for r in result["reasons"]:
                    st.write(f"- {r}")

        except requests.exceptions.RequestException as e:
            st.error(f"Could not reach the API: {e}")

# ---------------------------------------------------------------------------
# Tab 2 — Flagged transactions
# ---------------------------------------------------------------------------
with tab_flagged:
    st.subheader("Recent flagged transactions")
    limit = st.slider("How many to show", 10, 200, 50)

    if st.button("Refresh", key="refresh_flagged"):
        st.rerun()

    try:
        resp = requests.get(
            f"{API_BASE_URL}/flagged", params={"limit": limit}, headers=HEADERS, timeout=10
        )
        resp.raise_for_status()
        rows = resp.json()
        if rows:
            df = pd.DataFrame(rows)
            st.dataframe(df, use_container_width=True)
        else:
            st.info("No flagged transactions yet — score some transactions in the first tab.")
    except requests.exceptions.RequestException as e:
        st.error(f"Could not reach the API: {e}")

# ---------------------------------------------------------------------------
# Tab 3 — Stats
# ---------------------------------------------------------------------------
with tab_stats:
    st.subheader("Summary stats")

    if st.button("Refresh", key="refresh_stats"):
        st.rerun()

    try:
        resp = requests.get(f"{API_BASE_URL}/stats", headers=HEADERS, timeout=10)
        resp.raise_for_status()
        stats = resp.json()

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total transactions", stats["total_transactions"])
        c2.metric("Flagged", stats["flagged"])
        c3.metric("Blocked", stats["blocked"])
        c4.metric("Flag rate", f"{stats['flag_rate'] * 100:.2f}%")

    except requests.exceptions.RequestException as e:
        st.error(f"Could not reach the API: {e}")
