"""
Metric card helpers for Streamlit frontend.
Creates styled metric displays.
"""

import streamlit as st
from typing import Optional


def metric_card(
    title: str,
    value: str,
    icon: str = "📊",
    delta: Optional[str] = None,
    delta_color: str = "normal",
    help_text: Optional[str] = None,
):
    """
    Render a styled metric card using Streamlit's built-in metric + custom HTML.
    """
    # Custom CSS for the card
    card_html = f"""
    <div style="
        background: linear-gradient(135deg, rgba(99,102,241,0.15), rgba(139,92,246,0.1));
        border: 1px solid rgba(99,102,241,0.25);
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        transition: transform 0.2s, box-shadow 0.2s;
        cursor: default;
    " onmouseover="this.style.transform='translateY(-2px)';this.style.boxShadow='0 8px 25px rgba(99,102,241,0.2)'"
       onmouseout="this.style.transform='none';this.style.boxShadow='none'">
        <div style="font-size: 28px; margin-bottom: 4px;">{icon}</div>
        <div style="font-size: 13px; color: #94A3B8; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 6px;">
            {title}
        </div>
        <div style="font-size: 28px; font-weight: 700; color: #E2E8F0; margin-bottom: 4px;">
            {value}
        </div>
    """

    if delta:
        delta_style = "color: #10B981;" if delta_color == "normal" else "color: #EF4444;"
        card_html += f"""
        <div style="font-size: 13px; {delta_style}">
            {delta}
        </div>
        """

    card_html += "</div>"

    st.markdown(card_html, unsafe_allow_html=True)


def risk_badge(category: str):
    """Render a color-coded risk category badge."""
    colors = {
        "Low": ("#10B981", "rgba(16,185,129,0.15)"),
        "Medium": ("#F59E0B", "rgba(245,158,11,0.15)"),
        "High": ("#EF4444", "rgba(239,68,68,0.15)"),
    }
    text_color, bg_color = colors.get(category, ("#94A3B8", "rgba(148,163,184,0.15)"))

    badge_html = f"""
    <div style="
        display: inline-block;
        background: {bg_color};
        border: 1px solid {text_color};
        color: {text_color};
        padding: 6px 16px;
        border-radius: 20px;
        font-weight: 600;
        font-size: 14px;
        letter-spacing: 0.5px;
    ">
        {"🟢" if category == "Low" else "🟡" if category == "Medium" else "🔴"} {category} Risk
    </div>
    """
    st.markdown(badge_html, unsafe_allow_html=True)


def sentiment_badge(sentiment: str, score: float):
    """Render a sentiment badge with confidence score."""
    colors = {
        "Positive": ("#10B981", "rgba(16,185,129,0.15)", "👍"),
        "Negative": ("#EF4444", "rgba(239,68,68,0.15)", "👎"),
        "Neutral": ("#F59E0B", "rgba(245,158,11,0.15)", "😐"),
    }
    text_color, bg_color, emoji = colors.get(sentiment, ("#94A3B8", "rgba(148,163,184,0.15)", "❓"))

    badge_html = f"""
    <div style="
        display: inline-block;
        background: {bg_color};
        border: 1px solid {text_color};
        color: {text_color};
        padding: 8px 20px;
        border-radius: 20px;
        font-weight: 600;
        font-size: 16px;
    ">
        {emoji} {sentiment} ({score:.0%} confidence)
    </div>
    """
    st.markdown(badge_html, unsafe_allow_html=True)


def innovation_progress(score: int):
    """Render a circular progress indicator for innovation score."""
    # Color based on score
    if score >= 70:
        color = "#10B981"
        label = "Highly Innovative"
    elif score >= 40:
        color = "#F59E0B"
        label = "Moderately Innovative"
    else:
        color = "#EF4444"
        label = "Low Innovation"

    # CSS circular progress
    progress_html = f"""
    <div style="text-align: center;">
        <div style="
            position: relative;
            width: 140px;
            height: 140px;
            margin: 0 auto;
        ">
            <svg viewBox="0 0 120 120" width="140" height="140">
                <!-- Background circle -->
                <circle cx="60" cy="60" r="50" fill="none" stroke="rgba(99,102,241,0.15)" stroke-width="10"/>
                <!-- Progress circle -->
                <circle cx="60" cy="60" r="50" fill="none" stroke="{color}" stroke-width="10"
                    stroke-dasharray="{score * 3.14} {314 - score * 3.14}"
                    stroke-dashoffset="78"
                    stroke-linecap="round"
                    transform="rotate(-90 60 60)"/>
                <!-- Score text -->
                <text x="60" y="55" text-anchor="middle" fill="#E2E8F0" font-size="24" font-weight="700">
                    {score}
                </text>
                <text x="60" y="75" text-anchor="middle" fill="#94A3B8" font-size="10">
                    / 100
                </text>
            </svg>
        </div>
        <div style="color: {color}; font-weight: 600; margin-top: 4px; font-size: 13px;">
            {label}
        </div>
    </div>
    """
    st.markdown(progress_html, unsafe_allow_html=True)


def keyword_tags(keywords: list):
    """Render keywords as colored tags."""
    if not keywords:
        st.info("No keywords extracted")
        return

    colors = ["#6366F1", "#EC4899", "#10B981", "#F59E0B", "#06B6D4", "#8B5CF6", "#EF4444", "#F97316"]
    tags = []
    for i, kw in enumerate(keywords):
        color = colors[i % len(colors)]
        r, g, b = int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)
        style = (
            f"background:rgba({r},{g},{b},0.15);"
            f"border:1px solid {color};"
            f"color:{color};"
            f"padding:4px 12px;"
            f"border-radius:16px;"
            f"font-size:13px;"
            f"font-weight:500;"
            f"display:inline-block;"
        )
        tags.append(f'<span style="{style}">{kw}</span>')

    tags_html = '<div style="display:flex;flex-wrap:wrap;gap:8px;">' + "".join(tags) + "</div>"
    st.markdown(tags_html, unsafe_allow_html=True)


def trend_indicator(trend: str, growth_pct: float):
    """Render a trend indicator with growth percentage."""
    icons = {"upward": "📈", "downward": "📉", "stable": "➡️"}
    colors = {"upward": "#10B981", "downward": "#EF4444", "stable": "#F59E0B"}

    icon = icons.get(trend, "➡️")
    color = colors.get(trend, "#94A3B8")

    html = f"""
    <div style="
        display: inline-flex;
        align-items: center;
        gap: 8px;
        background: rgba({int(color[1:3],16)},{int(color[3:5],16)},{int(color[5:7],16)},0.1);
        border: 1px solid {color};
        padding: 8px 16px;
        border-radius: 8px;
    ">
        <span style="font-size: 20px;">{icon}</span>
        <span style="color: {color}; font-weight: 600; font-size: 16px;">
            {trend.title()} ({growth_pct:+.1f}%)
        </span>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)
