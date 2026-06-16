"""
🧠 NLP Pitch Analyzer
Analyze startup pitch texts for sentiment, innovation score, keywords, and readability.
"""

import streamlit as st
import httpx
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from frontend.components.metrics import sentiment_badge, innovation_progress, keyword_tags

st.set_page_config(page_title="NLP Analyzer | Startup Dashboard", page_icon="🧠", layout="wide")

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
">🧠 NLP Pitch Analyzer</h1>
<p style="color: #94A3B8; font-size: 14px; margin-bottom: 24px;">
    Analyze your startup pitch for sentiment, innovation potential, keywords, and readability.
</p>
""", unsafe_allow_html=True)

# ─── Input Section ────────────────────────────────────────────────────────
col_input, col_results = st.columns([2, 3])

with col_input:
    st.markdown("""
    <h3 style="color: #E2E8F0; font-size: 18px;">📝 Enter Your Pitch</h3>
    """, unsafe_allow_html=True)

    # Sample pitches
    sample_pitches = {
        "Custom": "",
        "AI Healthcare": (
            "Our revolutionary AI-powered platform leverages deep learning and computer vision "
            "to transform medical diagnostics. Using proprietary neural network architectures, "
            "we analyze medical images with 99.2% accuracy, enabling real-time detection of "
            "critical conditions. Our scalable cloud-based solution integrates seamlessly with "
            "existing hospital systems, reducing diagnostic time by 80%. With partnerships "
            "across 50+ healthcare institutions and $15M in ARR growing at 200% YoY, we're "
            "positioned to disrupt the $500B global diagnostics market."
        ),
        "FinTech Payments": (
            "We're building the next generation payment infrastructure for emerging markets. "
            "Our blockchain-based platform enables instant cross-border transactions at 90% "
            "lower cost than traditional banking. With our API-first approach, businesses can "
            "integrate our payment solution in under 30 minutes. We've processed over $2B in "
            "transactions across 15 countries and growing 150% quarter over quarter."
        ),
        "EdTech Platform": (
            "Our platform uses adaptive learning algorithms to personalize education for "
            "every student. We combine AI-driven content recommendations with real-time "
            "analytics to help teachers identify struggling students early. Currently serving "
            "500,000 students across 200 schools with a 95% satisfaction rate."
        ),
    }

    selected_sample = st.selectbox(
        "Load a sample pitch",
        options=list(sample_pitches.keys()),
        key="sample_select",
    )

    default_text = sample_pitches.get(selected_sample, "")

    pitch_text = st.text_area(
        "Pitch Text",
        value=default_text,
        height=300,
        placeholder="Enter your startup pitch here (minimum 50 words)...",
        key="pitch_input",
    )

    word_count = len(pitch_text.split()) if pitch_text else 0
    st.caption(f"Word count: {word_count} {'✅' if word_count >= 50 else '⚠️ (minimum 50 words)'}")

    analyze_btn = st.button(
        "🔍 Analyze Pitch",
        use_container_width=True,
        disabled=word_count < 50,
        key="analyze_btn",
    )

# ─── Results Section ─────────────────────────────────────────────────────
with col_results:
    if analyze_btn and word_count >= 50:
        with st.spinner("Analyzing pitch..."):
            result = api_post("/api/nlp/analyze", {"pitch_text": pitch_text})

        if result:
            st.session_state["nlp_result"] = result

    if "nlp_result" in st.session_state:
        result = st.session_state["nlp_result"]

        # ─── Sentiment & Innovation Row ───────
        r1_left, r1_right = st.columns(2)

        with r1_left:
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("**Sentiment Analysis**")
            sentiment_badge(result["sentiment"], result["sentiment_score"])

            st.markdown("<br>", unsafe_allow_html=True)

            # Word count and readability
            readability_colors = {
                "Simple": "#F59E0B",
                "Moderate": "#10B981",
                "Complex": "#6366F1",
            }
            read_color = readability_colors.get(result["readability"], "#94A3B8")

            st.markdown(f"""
            <div style="display: flex; gap: 16px; margin-top: 8px;">
                <div style="
                    background: rgba(99,102,241,0.1);
                    border: 1px solid rgba(99,102,241,0.2);
                    border-radius: 8px;
                    padding: 12px 16px;
                    flex: 1;
                ">
                    <div style="color: #94A3B8; font-size: 11px; text-transform: uppercase;">Words</div>
                    <div style="color: #E2E8F0; font-size: 24px; font-weight: 700;">{result["word_count"]}</div>
                </div>
                <div style="
                    background: rgba({int(read_color[1:3],16)},{int(read_color[3:5],16)},{int(read_color[5:7],16)},0.1);
                    border: 1px solid {read_color};
                    border-radius: 8px;
                    padding: 12px 16px;
                    flex: 1;
                ">
                    <div style="color: #94A3B8; font-size: 11px; text-transform: uppercase;">Readability</div>
                    <div style="color: {read_color}; font-size: 20px; font-weight: 700;">{result["readability"]}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        with r1_right:
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown("**Innovation Score**")
            innovation_progress(result["innovation_score"])

        # ─── Keywords ────────────────────────
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("**🏷️ Key Topics & Themes**")
        keyword_tags(result["keywords"])

        # ─── Explanation ─────────────────────
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("**💡 Analysis Explanation**")
        st.markdown(f"""
        <div style="
            background: linear-gradient(135deg, rgba(99,102,241,0.1), rgba(139,92,246,0.05));
            border: 1px solid rgba(99,102,241,0.2);
            border-left: 4px solid #6366F1;
            border-radius: 0 8px 8px 0;
            padding: 16px 20px;
            color: #CBD5E1;
            font-size: 14px;
            line-height: 1.7;
        ">
            {result["explanation"]}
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
            <div style="font-size: 64px; margin-bottom: 16px;">🧠</div>
            <h3 style="color: #94A3B8; font-size: 20px;">Ready to Analyze</h3>
            <p style="font-size: 14px;">
                Enter a startup pitch (min 50 words) and click "Analyze Pitch" to see NLP results.
            </p>
            <p style="font-size: 13px; color: #475569; margin-top: 8px;">
                Tip: Use the sample pitches dropdown for a quick demo!
            </p>
        </div>
        """, unsafe_allow_html=True)
