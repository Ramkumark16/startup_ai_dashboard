"""
📊 Analytics Dashboard
Full analytics page with funding trends, sector distribution, heatmap, and data table.
"""

import streamlit as st
import pandas as pd
import httpx
import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from frontend.components.charts import (
    create_funding_trends_chart,
    create_sector_distribution_chart,
    create_heatmap_chart,
    format_funding,
)
from frontend.components.metrics import metric_card

st.set_page_config(page_title="Analytics | Startup Dashboard", page_icon="📊", layout="wide")

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")


def api_get(endpoint, params=None, timeout=15.0):
    try:
        r = httpx.get(f"{BACKEND_URL}{endpoint}", params=params, timeout=timeout)
        r.raise_for_status()
        return r.json()
    except Exception:
        return None


# ─── Page Header ──────────────────────────────────────────────────────────
st.markdown("""
<h1 style="
    background: linear-gradient(135deg, #6366F1, #EC4899);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-size: 32px;
">📊 Analytics Dashboard</h1>
""", unsafe_allow_html=True)

# ─── Overview Metrics ─────────────────────────────────────────────────────
overview = api_get("/api/analytics/overview")
if overview:
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("Total Startups", f"{overview['total_startups']:,}", "🏢")
    with c2:
        metric_card("Active Sectors", str(overview["active_sectors"]), "🏭")
    with c3:
        metric_card("Total Funding", f"${overview['total_funding_billions']:.1f}B", "💰")
    with c4:
        metric_card("Avg Success", f"{overview['avg_success_probability']:.1f}%", "📈")
else:
    st.warning("⚠️ Backend unreachable — showing limited data")

st.markdown("<br>", unsafe_allow_html=True)

# ─── Sidebar Filters ─────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🔍 Filters")

    # Get available sectors
    sector_dist = api_get("/api/analytics/sector-distribution")
    available_sectors = []
    if sector_dist and "distribution" in sector_dist:
        available_sectors = [d["sector"] for d in sector_dist["distribution"]]

    selected_sectors = st.multiselect(
        "Sectors",
        options=available_sectors,
        default=available_sectors,
        key="filter_sectors",
    )

    funding_range = st.slider(
        "Funding Range ($M)",
        min_value=0.0,
        max_value=5000.0,
        value=(0.0, 5000.0),
        step=10.0,
        key="filter_funding",
    )

    year_range = st.slider(
        "Founded Year",
        min_value=2010,
        max_value=2024,
        value=(2010, 2024),
        key="filter_year",
    )

    selected_stages = st.multiselect(
        "Funding Stages",
        options=["seed", "series_a", "series_b", "series_c", "ipo"],
        default=["seed", "series_a", "series_b", "series_c", "ipo"],
        key="filter_stages",
    )

# ─── Charts Row 1: Funding Trends + Sector Distribution ──────────────────
col_left, col_right = st.columns([3, 2])

with col_left:
    trends_data = api_get("/api/analytics/funding-trends")
    if trends_data and "trends" in trends_data:
        fig = create_funding_trends_chart(trends_data["trends"])
        st.plotly_chart(fig, use_container_width=True, key="funding_trends_chart")
    else:
        st.info("No funding trend data available")

with col_right:
    if sector_dist and "distribution" in sector_dist:
        # Filter sectors
        filtered_dist = [
            d for d in sector_dist["distribution"]
            if d["sector"] in selected_sectors
        ]
        fig = create_sector_distribution_chart(filtered_dist)
        st.plotly_chart(fig, use_container_width=True, key="sector_dist_chart")
    else:
        st.info("No sector distribution data available")

# ─── Charts Row 2: Geographic Heatmap ────────────────────────────────────
st.markdown("---")
heatmap_data = api_get("/api/analytics/heatmap")
if heatmap_data and "heatmap" in heatmap_data:
    fig = create_heatmap_chart(heatmap_data["heatmap"])
    st.plotly_chart(fig, use_container_width=True, key="heatmap_chart")
else:
    st.info("No geographic data available")

# ─── Data Table ──────────────────────────────────────────────────────────
st.markdown("---")
st.markdown("""
<h2 style="color: #E2E8F0; font-size: 22px;">
    📋 Top Startups
</h2>
""", unsafe_allow_html=True)

# Build query params from filters
params = {"limit": 100}
if selected_sectors and len(selected_sectors) < len(available_sectors):
    params["sector"] = ",".join(selected_sectors)
if selected_stages and len(selected_stages) < 5:
    params["stage"] = ",".join(selected_stages)
if funding_range[0] > 0:
    params["min_funding"] = funding_range[0] * 1_000_000
if funding_range[1] < 5000:
    params["max_funding"] = funding_range[1] * 1_000_000
if year_range[0] > 2010:
    params["min_year"] = year_range[0]
if year_range[1] < 2024:
    params["max_year"] = year_range[1]

startups_data = api_get("/api/analytics/top-startups", params=params)
if startups_data and "startups" in startups_data:
    df = pd.DataFrame(startups_data["startups"])

    if not df.empty:
        # Format for display
        display_df = df.copy()
        if "funding_amount" in display_df.columns:
            display_df["funding_display"] = display_df["funding_amount"].apply(format_funding)
        if "success_probability" in display_df.columns:
            display_df["success_display"] = display_df["success_probability"].apply(lambda x: f"{x:.1f}%")
        if "revenue_growth" in display_df.columns:
            display_df["growth_display"] = display_df["revenue_growth"].apply(lambda x: f"{x:+.1f}%")

        # Select columns for display
        display_cols = ["name", "sector", "funding_display", "stage", "founded_year",
                        "country", "location", "team_size", "success_display", "growth_display"]
        display_cols = [c for c in display_cols if c in display_df.columns]

        col_config = {
            "name": st.column_config.TextColumn("Company", width="medium"),
            "sector": st.column_config.TextColumn("Sector", width="small"),
            "funding_display": st.column_config.TextColumn("Funding", width="small"),
            "stage": st.column_config.TextColumn("Stage", width="small"),
            "founded_year": st.column_config.NumberColumn("Founded", format="%d"),
            "country": st.column_config.TextColumn("Country", width="small"),
            "location": st.column_config.TextColumn("City", width="small"),
            "team_size": st.column_config.NumberColumn("Team Size", format="%d"),
            "success_display": st.column_config.TextColumn("Success %", width="small"),
            "growth_display": st.column_config.TextColumn("Growth", width="small"),
        }

        st.dataframe(
            display_df[display_cols],
            use_container_width=True,
            hide_index=True,
            height=450,
            column_config=col_config,
        )

        st.caption(f"Showing {len(df)} startups (sorted by funding)")
    else:
        st.info("No startups match the current filters")
else:
    st.warning("Could not load startup data")
