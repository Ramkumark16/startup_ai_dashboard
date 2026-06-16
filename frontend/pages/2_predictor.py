"""
🤖 Success Predictor
ML-based startup success prediction with interactive form and visualizations.
"""

import streamlit as st
import httpx
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from frontend.components.charts import create_gauge_chart, create_feature_weights_chart
from frontend.components.metrics import risk_badge

st.set_page_config(page_title="Predictor | Startup Dashboard", page_icon="🤖", layout="wide")

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")


def api_post(endpoint, json_data=None, timeout=30.0):
    try:
        r = httpx.post(f"{BACKEND_URL}{endpoint}", json=json_data, timeout=timeout)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error(f"Request failed: {e}")
        return None


# ─── Page Header ──────────────────────────────────────────────────────────
st.markdown("""
<h1 style="
    background: linear-gradient(135deg, #6366F1, #EC4899);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-size: 32px;
">🤖 Startup Success Predictor</h1>
<p style="color: #94A3B8; font-size: 14px; margin-bottom: 24px;">
    Enter startup details to predict success probability using our ML model (GradientBoosting).
</p>
""", unsafe_allow_html=True)

# ─── Input Form ──────────────────────────────────────────────────────────
col_form, col_spacer, col_result = st.columns([2, 0.2, 3])

with col_form:
    st.markdown("""
    <div style="
        background: linear-gradient(135deg, rgba(99,102,241,0.08), rgba(139,92,246,0.04));
        border: 1px solid rgba(99,102,241,0.2);
        border-radius: 12px;
        padding: 24px;
    ">
        <h3 style="color: #E2E8F0; font-size: 18px; margin-bottom: 16px;">📝 Startup Details</h3>
    </div>
    """, unsafe_allow_html=True)

    with st.form("predict_form"):
        company_age = st.slider(
            "Company Age (years)",
            min_value=0, max_value=30, value=3,
            help="Number of years since founding"
        )

        funding_amount = st.number_input(
            "Funding Amount ($)",
            min_value=0.0,
            max_value=10_000_000_000.0,
            value=5_000_000.0,
            step=100_000.0,
            format="%.0f",
            help="Total funding raised in USD"
        )

        num_investors = st.slider(
            "Number of Investors",
            min_value=0, max_value=30, value=3,
            help="Total number of investors/VCs"
        )

        sector = st.selectbox(
            "Industry Sector",
            options=["fintech", "saas", "healthtech", "ai_ml", "edtech",
                     "cleantech", "biotech", "ecommerce"],
            index=0,
        )

        stage = st.selectbox(
            "Funding Stage",
            options=["seed", "series_a", "series_b", "series_c", "ipo"],
            index=1,
        )

        team_size = st.slider(
            "Team Size",
            min_value=1, max_value=1000, value=25,
            help="Number of employees"
        )

        revenue_growth = st.slider(
            "Revenue Growth (%)",
            min_value=-50.0, max_value=500.0, value=30.0, step=5.0,
            help="Year-over-year revenue growth percentage"
        )

        submitted = st.form_submit_button(
            "🔮 Predict Success",
            use_container_width=True,
        )

# ─── Results Display ─────────────────────────────────────────────────────
with col_result:
    if submitted:
        with st.spinner("Running ML prediction..."):
            result = api_post("/api/predict/success", {
                "company_age": company_age,
                "funding_amount": funding_amount,
                "num_investors": num_investors,
                "sector": sector,
                "stage": stage,
                "team_size": team_size,
                "revenue_growth": revenue_growth,
            })

        if result:
            # Store in session state for persistence
            st.session_state["predict_result"] = result

    # Display stored result
    if "predict_result" in st.session_state:
        result = st.session_state["predict_result"]

        # Success Probability Gauge
        fig_gauge = create_gauge_chart(
            result["success_probability"],
            title="Success Probability"
        )
        st.plotly_chart(fig_gauge, use_container_width=True, key="gauge_chart")

        # Risk Category
        st.markdown("<br>", unsafe_allow_html=True)
        col_risk, col_space = st.columns([1, 1])
        with col_risk:
            risk_badge(result["risk_category"])

        st.markdown("<br>", unsafe_allow_html=True)

        # Feature Weights Chart
        fig_weights = create_feature_weights_chart(result["feature_weights"])
        st.plotly_chart(fig_weights, use_container_width=True, key="weights_chart")

        # Recommendation
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("""
        <h3 style="color: #E2E8F0; font-size: 16px;">💡 Recommendation</h3>
        """, unsafe_allow_html=True)
        st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, rgba(99,102,241,0.1), rgba(139,92,246,0.05));
            border: 1px solid rgba(99,102,241,0.2);
            border-left: 4px solid #6366F1;
            border-radius: 0 8px 8px 0;
            padding: 16px 20px;
            color: #CBD5E1;
            font-size: 14px;
            line-height: 1.6;
        ">
            {result["recommendation"]}
        </div>
        """, unsafe_allow_html=True)
    else:
        # Empty state
        st.markdown("""
        <div style="
            text-align: center;
            padding: 80px 20px;
            color: #64748B;
        ">
            <div style="font-size: 64px; margin-bottom: 16px;">🤖</div>
            <h3 style="color: #94A3B8; font-size: 20px;">Ready to Predict</h3>
            <p style="font-size: 14px;">Fill in the startup details and click "Predict Success" to see results.</p>
        </div>
        """, unsafe_allow_html=True)
