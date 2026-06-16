"""
Reusable Plotly chart builders for the Streamlit frontend.
All charts follow a consistent dark theme with vibrant colors.
"""

import plotly.graph_objects as go
import plotly.express as px
from typing import List, Dict, Optional
import pandas as pd


# Color palette
COLORS = {
    "primary": "#6366F1",      # Indigo
    "secondary": "#EC4899",    # Pink
    "accent": "#10B981",       # Emerald
    "warning": "#F59E0B",      # Amber
    "danger": "#EF4444",       # Red
    "info": "#06B6D4",         # Cyan
    "purple": "#8B5CF6",       # Purple
    "orange": "#F97316",       # Orange
}

SECTOR_COLORS = {
    "fintech": "#6366F1",
    "healthtech": "#EC4899",
    "edtech": "#F59E0B",
    "saas": "#10B981",
    "biotech": "#8B5CF6",
    "cleantech": "#06B6D4",
    "ai_ml": "#EF4444",
    "ecommerce": "#F97316",
}

COLOR_SEQUENCE = list(SECTOR_COLORS.values())

CHART_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, sans-serif", color="#E2E8F0", size=12),
    margin=dict(l=40, r=40, t=50, b=40),
    legend=dict(
        bgcolor="rgba(30,30,46,0.8)",
        bordercolor="rgba(99,102,241,0.3)",
        borderwidth=1,
        font=dict(size=11),
    ),
    xaxis=dict(
        gridcolor="rgba(99,102,241,0.1)",
        zerolinecolor="rgba(99,102,241,0.2)",
    ),
    yaxis=dict(
        gridcolor="rgba(99,102,241,0.1)",
        zerolinecolor="rgba(99,102,241,0.2)",
    ),
)


def format_funding(amount: float) -> str:
    """Format funding amount for display."""
    if amount >= 1e9:
        return f"${amount/1e9:.1f}B"
    elif amount >= 1e6:
        return f"${amount/1e6:.1f}M"
    elif amount >= 1e3:
        return f"${amount/1e3:.1f}K"
    return f"${amount:.0f}"


def create_funding_trends_chart(trends: List[Dict]) -> go.Figure:
    """
    Create a line chart showing funding trends over time.
    """
    if not trends:
        return _empty_chart("No funding trend data available")

    df = pd.DataFrame(trends)

    fig = go.Figure()

    # Funding line
    fig.add_trace(go.Scatter(
        x=df["year"],
        y=df["total_funding"],
        mode="lines+markers",
        name="Total Funding",
        line=dict(color=COLORS["primary"], width=3, shape="spline"),
        marker=dict(size=8, color=COLORS["primary"], line=dict(color="white", width=1.5)),
        fill="tozeroy",
        fillcolor="rgba(99,102,241,0.1)",
        hovertemplate="<b>%{x}</b><br>Funding: %{customdata}<br>Startups: %{text}<extra></extra>",
        customdata=[format_funding(f) for f in df["total_funding"]],
        text=df["count"],
    ))

    # Startup count on secondary axis
    fig.add_trace(go.Bar(
        x=df["year"],
        y=df["count"],
        name="# Startups Founded",
        marker=dict(color="rgba(236,72,153,0.3)", line=dict(color=COLORS["secondary"], width=1)),
        yaxis="y2",
        hovertemplate="<b>%{x}</b><br>Startups: %{y}<extra></extra>",
    ))

    fig.update_layout(
        **CHART_LAYOUT,
        title=dict(text="📈 Funding Trends by Year", font=dict(size=18)),
        xaxis_title="Year",
        yaxis_title="Total Funding ($)",
        yaxis2=dict(
            title="# Startups",
            overlaying="y",
            side="right",
            gridcolor="rgba(0,0,0,0)",
            tickfont=dict(color=COLORS["secondary"]),
        ),
        hovermode="x unified",
        height=420,
    )

    return fig


def create_sector_distribution_chart(distribution: List[Dict]) -> go.Figure:
    """
    Create a donut chart showing sector distribution.
    """
    if not distribution:
        return _empty_chart("No sector data available")

    df = pd.DataFrame(distribution)

    colors = [SECTOR_COLORS.get(s, "#6366F1") for s in df["sector"]]

    fig = go.Figure(data=[go.Pie(
        labels=df["sector"].str.replace("_", " ").str.title(),
        values=df["funding"],
        hole=0.5,
        marker=dict(colors=colors, line=dict(color="rgba(30,30,46,1)", width=2)),
        textinfo="label+percent",
        textfont=dict(size=11),
        hovertemplate="<b>%{label}</b><br>Funding: %{customdata}<br>%{percent}<br>Startups: %{text}<extra></extra>",
        customdata=[format_funding(f) for f in df["funding"]],
        text=df["count"],
    )])

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color="#E2E8F0", size=12),
        margin=dict(l=40, r=40, t=50, b=40),
        title=dict(text="🏭 Sector Distribution", font=dict(size=18)),
        height=420,
        showlegend=True,
        legend=dict(
            orientation="v", x=1.05, y=0.5,
            bgcolor="rgba(30,30,46,0.8)",
            bordercolor="rgba(99,102,241,0.3)",
            borderwidth=1,
            font=dict(size=11),
        ),
    )

    # Center annotation
    total_funding = df["funding"].sum()
    fig.add_annotation(
        text=f"<b>{format_funding(total_funding)}</b><br>Total",
        x=0.5, y=0.5, showarrow=False,
        font=dict(size=16, color="#E2E8F0"),
    )

    return fig


def create_heatmap_chart(heatmap_data: List[Dict]) -> go.Figure:
    """
    Create a choropleth map showing global startup density.
    """
    if not heatmap_data:
        return _empty_chart("No geographic data available")

    df = pd.DataFrame(heatmap_data)

    fig = go.Figure(data=go.Choropleth(
        locations=df["country"],
        locationmode="country names",
        z=df["funding"],
        colorscale=[
            [0, "rgba(99,102,241,0.1)"],
            [0.25, "rgba(99,102,241,0.3)"],
            [0.5, "rgba(139,92,246,0.5)"],
            [0.75, "rgba(236,72,153,0.7)"],
            [1, "rgba(239,68,68,0.9)"],
        ],
        colorbar=dict(
            title="Funding ($)",
            tickprefix="$",
            bgcolor="rgba(30,30,46,0.8)",
            bordercolor="rgba(99,102,241,0.3)",
        ),
        hovertemplate="<b>%{location}</b><br>Funding: %{customdata}<br>Startups: %{text}<extra></extra>",
        customdata=[format_funding(f) for f in df["funding"]],
        text=df["count"],
    ))

    fig.update_layout(
        **CHART_LAYOUT,
        title=dict(text="🌍 Global Startup Funding Density", font=dict(size=18)),
        geo=dict(
            bgcolor="rgba(0,0,0,0)",
            lakecolor="rgba(30,30,46,1)",
            landcolor="rgba(30,30,46,0.5)",
            showlakes=True,
            showland=True,
            showocean=True,
            oceancolor="rgba(15,15,30,0.8)",
            coastlinecolor="rgba(99,102,241,0.3)",
            countrycolor="rgba(99,102,241,0.2)",
            projection_type="natural earth",
        ),
        height=500,
    )

    return fig


def create_gauge_chart(value: float, title: str = "Success Probability") -> go.Figure:
    """
    Create a gauge chart for success probability.
    """
    # Determine color based on value
    if value >= 70:
        bar_color = COLORS["accent"]
    elif value >= 40:
        bar_color = COLORS["warning"]
    else:
        bar_color = COLORS["danger"]

    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=value,
        title=dict(text=title, font=dict(size=16, color="#E2E8F0")),
        number=dict(suffix="%", font=dict(size=36, color="#E2E8F0")),
        gauge=dict(
            axis=dict(range=[0, 100], tickfont=dict(color="#94A3B8")),
            bar=dict(color=bar_color, thickness=0.75),
            bgcolor="rgba(30,30,46,0.5)",
            borderwidth=2,
            bordercolor="rgba(99,102,241,0.3)",
            steps=[
                dict(range=[0, 40], color="rgba(239,68,68,0.15)"),
                dict(range=[40, 70], color="rgba(245,158,11,0.15)"),
                dict(range=[70, 100], color="rgba(16,185,129,0.15)"),
            ],
            threshold=dict(
                line=dict(color="white", width=2),
                thickness=0.75,
                value=value,
            ),
        ),
    ))

    fig.update_layout(
        **CHART_LAYOUT,
        height=300,
    )

    return fig


def create_feature_weights_chart(weights: Dict[str, float]) -> go.Figure:
    """
    Create a horizontal bar chart showing feature importance weights.
    """
    if not weights:
        return _empty_chart("No feature data available")

    # Sort by weight
    sorted_items = sorted(weights.items(), key=lambda x: x[1], reverse=True)
    labels = [item[0] for item in sorted_items]
    values = [item[1] for item in sorted_items]

    colors = [COLORS["primary"], COLORS["secondary"], COLORS["accent"],
              COLORS["warning"], COLORS["info"], COLORS["purple"], COLORS["orange"]]

    fig = go.Figure(go.Bar(
        x=values,
        y=labels,
        orientation="h",
        marker=dict(
            color=colors[:len(labels)],
            line=dict(color="rgba(255,255,255,0.2)", width=0.5),
        ),
        text=[f"{v:.1f}%" for v in values],
        textposition="outside",
        textfont=dict(color="#E2E8F0", size=12),
        hovertemplate="<b>%{y}</b>: %{x:.1f}%<extra></extra>",
    ))

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color="#E2E8F0", size=12),
        margin=dict(l=40, r=40, t=50, b=40),
        title=dict(text="🎯 Feature Importance", font=dict(size=16)),
        xaxis_title="Impact (%)",
        xaxis=dict(
            gridcolor="rgba(99,102,241,0.1)",
            zerolinecolor="rgba(99,102,241,0.2)",
        ),
        yaxis=dict(autorange="reversed", gridcolor="rgba(0,0,0,0)"),
        height=350,
    )

    return fig


def create_forecast_chart(historical: List[Dict], forecast: List[Dict], sector: str) -> go.Figure:
    """
    Create a forecast chart with historical (solid) + forecast (dashed) + confidence band.
    """
    fig = go.Figure()

    # Historical data
    if historical:
        hist_df = pd.DataFrame(historical)
        fig.add_trace(go.Scatter(
            x=hist_df["date"],
            y=hist_df["funding"],
            mode="lines+markers",
            name="Historical",
            line=dict(color=COLORS["primary"], width=3),
            marker=dict(size=8, color=COLORS["primary"]),
            hovertemplate="<b>%{x}</b><br>Funding: %{customdata}<extra></extra>",
            customdata=[format_funding(f) for f in hist_df["funding"]],
        ))

    # Forecast data
    if forecast:
        fc_df = pd.DataFrame(forecast)

        # Confidence band
        fig.add_trace(go.Scatter(
            x=list(fc_df["date"]) + list(fc_df["date"][::-1]),
            y=list(fc_df["upper"]) + list(fc_df["lower"][::-1]),
            fill="toself",
            fillcolor="rgba(236,72,153,0.1)",
            line=dict(color="rgba(0,0,0,0)"),
            name="Confidence Band",
            showlegend=True,
            hoverinfo="skip",
        ))

        # Forecast line
        fig.add_trace(go.Scatter(
            x=fc_df["date"],
            y=fc_df["funding"],
            mode="lines+markers",
            name="Forecast",
            line=dict(color=COLORS["secondary"], width=3, dash="dash"),
            marker=dict(size=8, color=COLORS["secondary"], symbol="diamond"),
            hovertemplate="<b>%{x}</b><br>Forecast: %{customdata}<extra></extra>",
            customdata=[format_funding(f) for f in fc_df["funding"]],
        ))

    fig.update_layout(
        **CHART_LAYOUT,
        title=dict(
            text=f"🔮 {sector.replace('_', ' ').title()} Sector Forecast",
            font=dict(size=18),
        ),
        xaxis_title="Year",
        yaxis_title="Funding ($)",
        hovermode="x unified",
        height=450,
    )

    return fig


def _empty_chart(message: str) -> go.Figure:
    """Create an empty chart with a message."""
    fig = go.Figure()
    fig.add_annotation(
        text=message,
        xref="paper", yref="paper",
        x=0.5, y=0.5,
        showarrow=False,
        font=dict(size=16, color="#94A3B8"),
    )
    fig.update_layout(
        **CHART_LAYOUT,
        height=300,
        xaxis=dict(visible=False),
        yaxis=dict(visible=False),
    )
    return fig
