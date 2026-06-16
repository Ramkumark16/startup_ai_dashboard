"""
Main Streamlit entry point for the AI Startup Intelligence Dashboard.
Wide layout, custom theme, sidebar navigation with live metrics.
"""

import streamlit as st
import httpx
import os

# Page config — must be first Streamlit call
st.set_page_config(
    page_title="AI Startup Intelligence Dashboard",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Backend URL
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")


def get_backend_url():
    """Get the backend URL."""
    return BACKEND_URL


def api_get(endpoint: str, params: dict = None, timeout: float = 15.0):
    """Make a GET request to the backend API."""
    try:
        url = f"{BACKEND_URL}{endpoint}"
        response = httpx.get(url, params=params, timeout=timeout)
        response.raise_for_status()
        return response.json()
    except httpx.ConnectError:
        return None
    except httpx.HTTPStatusError as e:
        st.error(f"API error: {e.response.status_code}")
        return None
    except Exception as e:
        st.error(f"Request failed: {e}")
        return None


def api_post(endpoint: str, json_data: dict = None, timeout: float = 30.0):
    """Make a POST request to the backend API."""
    try:
        url = f"{BACKEND_URL}{endpoint}"
        response = httpx.post(url, json=json_data, timeout=timeout)
        response.raise_for_status()
        return response.json()
    except httpx.ConnectError:
        return None
    except httpx.HTTPStatusError as e:
        st.error(f"API error: {e.response.status_code}")
        return None
    except Exception as e:
        st.error(f"Request failed: {e}")
        return None


# Store API functions in session state for pages to access
st.session_state["api_get"] = api_get
st.session_state["api_post"] = api_post
st.session_state["backend_url"] = BACKEND_URL

# ─── Custom CSS ───────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Import Google Font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    /* Global styles */
    .stApp {
        font-family: 'Inter', sans-serif;
    }

    /* Main container */
    .main .block-container {
        padding-top: 1.5rem;
        max-width: 1400px;
    }

    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0F0F23 0%, #1A1A2E 50%, #16213E 100%);
        border-right: 1px solid rgba(99,102,241,0.2);
    }
    [data-testid="stSidebar"] .stMarkdown {
        color: #E2E8F0;
    }

    /* Headers */
    h1, h2, h3 {
        font-family: 'Inter', sans-serif !important;
        font-weight: 700 !important;
    }

    /* Metric containers */
    [data-testid="metric-container"] {
        background: linear-gradient(135deg, rgba(99,102,241,0.1), rgba(139,92,246,0.05));
        border: 1px solid rgba(99,102,241,0.2);
        border-radius: 12px;
        padding: 12px 16px;
    }
    [data-testid="metric-container"] label {
        color: #94A3B8 !important;
        text-transform: uppercase;
        font-size: 11px !important;
        letter-spacing: 1px;
    }
    [data-testid="metric-container"] [data-testid="stMetricValue"] {
        color: #E2E8F0 !important;
        font-weight: 700 !important;
    }

    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, #6366F1, #8B5CF6) !important;
        color: white !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 8px 24px !important;
        font-weight: 600 !important;
        transition: all 0.3s !important;
    }
    .stButton > button:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 4px 15px rgba(99,102,241,0.4) !important;
    }

    /* Select boxes */
    .stSelectbox > div > div {
        border-color: rgba(99,102,241,0.3) !important;
        border-radius: 8px !important;
    }

    /* Text inputs */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea {
        border-color: rgba(99,102,241,0.3) !important;
        border-radius: 8px !important;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 4px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px 8px 0 0;
        padding: 8px 20px;
    }

    /* Dataframes */
    .stDataFrame {
        border: 1px solid rgba(99,102,241,0.2);
        border-radius: 8px;
    }

    /* Expander */
    .streamlit-expanderHeader {
        border-radius: 8px !important;
        border: 1px solid rgba(99,102,241,0.2) !important;
    }

    /* Divider */
    hr {
        border-color: rgba(99,102,241,0.15) !important;
    }

    /* Scrollbar */
    ::-webkit-scrollbar {
        width: 6px;
    }
    ::-webkit-scrollbar-track {
        background: rgba(15,15,35,0.5);
    }
    ::-webkit-scrollbar-thumb {
        background: rgba(99,102,241,0.4);
        border-radius: 3px;
    }

    /* Toast/Alert styling */
    .stAlert {
        border-radius: 8px !important;
    }
</style>
""", unsafe_allow_html=True)

# ─── Sidebar ──────────────────────────────────────────────────────────────
with st.sidebar:
    # Logo / Title
    st.markdown("""
    <div style="text-align: center; padding: 10px 0 20px 0;">
        <div style="font-size: 40px; margin-bottom: 4px;">🚀</div>
        <h2 style="
            background: linear-gradient(135deg, #6366F1, #EC4899);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-size: 22px;
            font-weight: 800;
            margin: 0;
        ">Startup Intelligence</h2>
        <p style="color: #64748B; font-size: 12px; margin-top: 4px;">
            AI-Powered Analytics Dashboard
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # Live metrics from backend
    health = api_get("/health")
    if health and health.get("status") == "ok":
        st.markdown("""
        <div style="
            background: rgba(16,185,129,0.1);
            border: 1px solid rgba(16,185,129,0.3);
            border-radius: 8px;
            padding: 8px 12px;
            margin-bottom: 12px;
        ">
            <span style="color: #10B981; font-weight: 600;">🟢 Backend Connected</span>
        </div>
        """, unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            st.metric("Data Points", f"{health.get('data_points', 0):,}")
        with col2:
            last_scraped = health.get("last_scraped", "N/A")
            if last_scraped and last_scraped != "N/A" and len(last_scraped) > 16:
                last_scraped = last_scraped[:16].replace("T", " ")
            st.metric("Last Update", last_scraped if last_scraped else "N/A")
    else:
        st.markdown("""
        <div style="
            background: rgba(239,68,68,0.1);
            border: 1px solid rgba(239,68,68,0.3);
            border-radius: 8px;
            padding: 8px 12px;
            margin-bottom: 12px;
        ">
            <span style="color: #EF4444; font-weight: 600;">🔴 Backend Offline</span>
        </div>
        """, unsafe_allow_html=True)
        st.warning("Using cached/fallback data")

    st.divider()

    # Refresh button
    if st.button("🔄 Refresh Data", use_container_width=True, key="refresh_btn"):
        with st.spinner("Refreshing data..."):
            result = api_get("/api/analytics/refresh")
            if result:
                st.success(f"✅ Refreshed: {result.get('record_count', 0)} records")
                st.rerun()
            else:
                st.error("Failed to refresh data")

    st.divider()

    # Navigation info
    st.markdown("""
    <div style="color: #64748B; font-size: 12px; padding: 8px 0;">
        <p><strong>📊 Pages:</strong></p>
        <p>1. Analytics Dashboard</p>
        <p>2. Success Predictor</p>
        <p>3. NLP Pitch Analyzer</p>
        <p>4. Sector Forecast</p>
        <p>5. Natural Language Query</p>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # Footer
    st.markdown("""
    <div style="text-align: center; color: #475569; font-size: 11px; padding-top: 10px;">
        <p>v1.0.0 • Built with FastAPI + Streamlit</p>
        <p>© 2024 Startup Intelligence</p>
    </div>
    """, unsafe_allow_html=True)

# ─── Main Content ─────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align: center; padding: 30px 0 10px 0;">
    <h1 style="
        background: linear-gradient(135deg, #6366F1, #EC4899, #F59E0B);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 42px;
        font-weight: 800;
        margin-bottom: 8px;
    ">AI Startup Intelligence Dashboard</h1>
    <p style="color: #94A3B8; font-size: 16px; max-width: 600px; margin: 0 auto;">
        Real-time analytics, ML predictions, NLP analysis, and sector forecasting
        for the global startup ecosystem.
    </p>
</div>
""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# Quick overview metrics on main page
overview = api_get("/api/analytics/overview")
if overview:
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("🏢 Total Startups", f"{overview.get('total_startups', 0):,}")
    with c2:
        st.metric("🏭 Active Sectors", overview.get("active_sectors", 0))
    with c3:
        st.metric("💰 Total Funding", f"${overview.get('total_funding_billions', 0):.1f}B")
    with c4:
        st.metric("📈 Avg Success", f"{overview.get('avg_success_probability', 0):.1f}%")

st.markdown("<br>", unsafe_allow_html=True)

st.info("👈 Use the **sidebar pages** to navigate between Analytics, Predictor, NLP Analyzer, Forecast, and NL Query.")

# Quick feature cards
st.markdown("<br>", unsafe_allow_html=True)
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div style="
        background: linear-gradient(135deg, rgba(99,102,241,0.15), rgba(99,102,241,0.05));
        border: 1px solid rgba(99,102,241,0.25);
        border-radius: 12px;
        padding: 24px;
        height: 200px;
    ">
        <div style="font-size: 32px; margin-bottom: 12px;">📊</div>
        <h3 style="color: #E2E8F0; font-size: 18px; margin-bottom: 8px;">Analytics Dashboard</h3>
        <p style="color: #94A3B8; font-size: 13px;">
            Explore funding trends, sector distributions, geographic heatmaps, and filterable data tables.
        </p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div style="
        background: linear-gradient(135deg, rgba(236,72,153,0.15), rgba(236,72,153,0.05));
        border: 1px solid rgba(236,72,153,0.25);
        border-radius: 12px;
        padding: 24px;
        height: 200px;
    ">
        <div style="font-size: 32px; margin-bottom: 12px;">🤖</div>
        <h3 style="color: #E2E8F0; font-size: 18px; margin-bottom: 8px;">ML Predictor & NLP</h3>
        <p style="color: #94A3B8; font-size: 13px;">
            Predict startup success with AI and analyze pitch texts for sentiment, innovation, and keywords.
        </p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div style="
        background: linear-gradient(135deg, rgba(16,185,129,0.15), rgba(16,185,129,0.05));
        border: 1px solid rgba(16,185,129,0.25);
        border-radius: 12px;
        padding: 24px;
        height: 200px;
    ">
        <div style="font-size: 32px; margin-bottom: 12px;">🔮</div>
        <h3 style="color: #E2E8F0; font-size: 18px; margin-bottom: 8px;">Forecast & Query</h3>
        <p style="color: #94A3B8; font-size: 13px;">
            Forecast sector funding trends and query your data using natural language.
        </p>
    </div>
    """, unsafe_allow_html=True)
