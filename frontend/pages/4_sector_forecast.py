"""
🔮 Sector Forecast
Time-series forecasting for sector-level funding with confidence bands.
"""

import streamlit as st
import httpx
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from frontend.components.charts import create_forecast_chart, format_funding
from frontend.components.metrics import trend_indicator, metric_card

st.set_page_config(page_title="Forecast | Startup Dashboard", page_icon="🔮", layout="wide")

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")


def api_get(endpoint, params=None, timeout=15.0):
    try:
        r = httpx.get(f"{BACKEND_URL}{endpoint}", params=params, timeout=timeout)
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
">🔮 Sector Forecast</h1>
<p style="color: #94A3B8; font-size: 14px; margin-bottom: 24px;">
    Forecast sector-level funding using statistical time-series analysis with confidence intervals.
</p>
""", unsafe_allow_html=True)

# ─── Controls ─────────────────────────────────────────────────────────────
col_ctrl1, col_ctrl2, col_ctrl3 = st.columns([2, 1, 1])

# Get available sectors
sectors_data = api_get("/api/forecast/sectors/list")
available_sectors = sectors_data.get("sectors", []) if sectors_data else []

if not available_sectors:
    available_sectors = ["fintech", "saas", "healthtech", "ai_ml", "edtech",
                         "cleantech", "biotech", "ecommerce"]

with col_ctrl1:
    selected_sector = st.selectbox(
        "Select Sector",
        options=available_sectors,
        format_func=lambda x: x.replace("_", " ").title(),
        key="forecast_sector",
    )

with col_ctrl2:
    forecast_years = st.slider(
        "Forecast Horizon (years)",
        min_value=1, max_value=3, value=3,
        key="forecast_years",
    )

with col_ctrl3:
    st.markdown("<br>", unsafe_allow_html=True)
    forecast_btn = st.button(
        "📊 Generate Forecast",
        use_container_width=True,
        key="forecast_btn",
    )

# ─── Forecast Results ────────────────────────────────────────────────────
st.markdown("---")

if forecast_btn:
    with st.spinner(f"Generating forecast for {selected_sector}..."):
        result = api_get(f"/api/forecast/{selected_sector}", params={"years": forecast_years})
    if result:
        st.session_state["forecast_result"] = result

if "forecast_result" in st.session_state:
    result = st.session_state["forecast_result"]

    # Metrics row
    col_m1, col_m2, col_m3 = st.columns(3)

    with col_m1:
        metric_card(
            "Sector",
            result["sector"].replace("_", " ").title(),
            icon="🏭",
        )
    with col_m2:
        metric_card(
            "Projected Growth",
            f"{result['projected_growth_pct']:+.1f}%",
            icon="📊",
        )
    with col_m3:
        st.markdown("<br>", unsafe_allow_html=True)
        trend_indicator(result["trend"], result["projected_growth_pct"])

    st.markdown("<br>", unsafe_allow_html=True)

    # Forecast chart
    fig = create_forecast_chart(
        result.get("historical", []),
        result.get("forecast", []),
        result["sector"],
    )
    st.plotly_chart(fig, use_container_width=True, key="forecast_chart")

    # Details
    with st.expander("📋 Forecast Data Details"):
        col_hist, col_pred = st.columns(2)

        with col_hist:
            st.markdown("**Historical Data**")
            if result.get("historical"):
                import pandas as pd
                hist_df = pd.DataFrame(result["historical"])
                hist_df["funding_display"] = hist_df["funding"].apply(format_funding)
                st.dataframe(hist_df[["date", "funding_display"]], use_container_width=True, hide_index=True)
            else:
                st.info("No historical data")

        with col_pred:
            st.markdown("**Forecast Data**")
            if result.get("forecast"):
                import pandas as pd
                fc_df = pd.DataFrame(result["forecast"])
                fc_df["funding_display"] = fc_df["funding"].apply(format_funding)
                fc_df["lower_display"] = fc_df["lower"].apply(format_funding)
                fc_df["upper_display"] = fc_df["upper"].apply(format_funding)
                st.dataframe(
                    fc_df[["date", "funding_display", "lower_display", "upper_display"]],
                    use_container_width=True, hide_index=True,
                    column_config={
                        "date": "Year",
                        "funding_display": "Forecast",
                        "lower_display": "Lower Bound",
                        "upper_display": "Upper Bound",
                    }
                )
            else:
                st.info("No forecast data")

else:
    st.markdown("""
    <div style="
        text-align: center;
        padding: 80px 20px;
        color: #64748B;
    ">
        <div style="font-size: 64px; margin-bottom: 16px;">🔮</div>
        <h3 style="color: #94A3B8; font-size: 20px;">Select a Sector</h3>
        <p style="font-size: 14px;">
            Choose a sector and forecast horizon, then click "Generate Forecast" to see predictions.
        </p>
    </div>
    """, unsafe_allow_html=True)
