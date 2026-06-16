"""
💬 Natural Language Query
Query startup data using natural language.
Supports Ollama (if available) or rule-based interpretation.
"""

import streamlit as st
import httpx
import pandas as pd
import re
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from frontend.components.charts import format_funding

st.set_page_config(page_title="NL Query | Startup Dashboard", page_icon="💬", layout="wide")

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")


def api_get(endpoint, params=None, timeout=15.0):
    try:
        r = httpx.get(f"{BACKEND_URL}{endpoint}", params=params, timeout=timeout)
        r.raise_for_status()
        return r.json()
    except Exception:
        return None


def check_ollama():
    """Check if Ollama is available."""
    try:
        r = httpx.get(f"{OLLAMA_URL}/api/tags", timeout=3.0)
        return r.status_code == 200
    except Exception:
        return False


def query_ollama(question: str, data_summary: str) -> str:
    """Send query to Ollama with data context."""
    try:
        prompt = f"""You are a startup data analyst. Answer the following question based on this data summary:

DATA SUMMARY:
{data_summary}

QUESTION: {question}

Provide a clear, concise answer with relevant numbers and insights. Format any currency amounts nicely."""

        r = httpx.post(
            f"{OLLAMA_URL}/api/generate",
            json={
                "model": "llama3",
                "prompt": prompt,
                "stream": False,
            },
            timeout=60.0,
        )
        if r.status_code == 200:
            return r.json().get("response", "No response from model")
        return None
    except Exception as e:
        return None


def rule_based_query(question: str, df: pd.DataFrame) -> dict:
    """
    Rule-based query interpreter for common questions.
    Returns {answer: str, data: DataFrame or None}
    """
    q = question.lower().strip()

    # "top N startups by funding"
    match = re.search(r'top\s+(\d+)\s+startup', q)
    if match or "top startup" in q or "highest funded" in q or "most funded" in q:
        n = int(match.group(1)) if match else 10
        if "funding_amount" in df.columns:
            top = df.nlargest(n, "funding_amount")[["name", "sector", "funding_amount", "stage", "country"]]
            top["funding_display"] = top["funding_amount"].apply(format_funding)
            answer = f"Here are the top {n} startups by funding:"
            return {"answer": answer, "data": top}

    # "how many startups in [sector]"
    match = re.search(r'how many\s+(?:startups?\s+)?(?:in|for)\s+(\w+)', q)
    if match:
        sector = match.group(1).lower().replace(" ", "_")
        if "sector" in df.columns:
            count = len(df[df["sector"].str.lower() == sector])
            if count > 0:
                total_funding = df[df["sector"].str.lower() == sector]["funding_amount"].sum()
                answer = (
                    f"There are **{count} startups** in the **{sector.replace('_', ' ').title()}** sector, "
                    f"with total funding of **{format_funding(total_funding)}**."
                )
                sector_df = df[df["sector"].str.lower() == sector][["name", "funding_amount", "stage", "country"]].head(10)
                sector_df["funding_display"] = sector_df["funding_amount"].apply(format_funding)
                return {"answer": answer, "data": sector_df}
            else:
                all_sectors = df["sector"].unique().tolist()
                return {"answer": f"No startups found in '{sector}'. Available sectors: {', '.join(all_sectors)}", "data": None}

    # "best funded sector" or "which sector has the most funding"
    if "best funded sector" in q or "most funding" in q or "highest sector" in q or "top sector" in q:
        if "sector" in df.columns and "funding_amount" in df.columns:
            sector_funding = df.groupby("sector")["funding_amount"].agg(["sum", "count"]).reset_index()
            sector_funding.columns = ["sector", "total_funding", "count"]
            sector_funding = sector_funding.sort_values("total_funding", ascending=False)
            top = sector_funding.iloc[0]
            sector_funding["funding_display"] = sector_funding["total_funding"].apply(format_funding)
            answer = (
                f"The best-funded sector is **{top['sector'].replace('_', ' ').title()}** "
                f"with **{format_funding(top['total_funding'])}** across **{int(top['count'])} startups**."
            )
            return {"answer": answer, "data": sector_funding}

    # "average funding"
    if "average funding" in q or "avg funding" in q or "mean funding" in q:
        if "funding_amount" in df.columns:
            avg = df["funding_amount"].mean()
            median = df["funding_amount"].median()
            answer = (
                f"The **average funding** across all startups is **{format_funding(avg)}**. "
                f"The **median** is **{format_funding(median)}** (more representative of typical startups)."
            )
            # Show distribution by stage
            if "stage" in df.columns:
                stage_avg = df.groupby("stage")["funding_amount"].mean().reset_index()
                stage_avg.columns = ["stage", "avg_funding"]
                stage_avg["avg_display"] = stage_avg["avg_funding"].apply(format_funding)
                return {"answer": answer, "data": stage_avg}
            return {"answer": answer, "data": None}

    # "startups in [country]"
    match = re.search(r'startups?\s+(?:in|from)\s+(.+?)(?:\?|$)', q)
    if match:
        country = match.group(1).strip().title()
        if "country" in df.columns:
            country_df = df[df["country"].str.lower() == country.lower()]
            if not country_df.empty:
                count = len(country_df)
                total = country_df["funding_amount"].sum()
                answer = f"There are **{count} startups** from **{country}** with total funding of **{format_funding(total)}**."
                show = country_df[["name", "sector", "funding_amount", "stage"]].head(15)
                show["funding_display"] = show["funding_amount"].apply(format_funding)
                return {"answer": answer, "data": show}
            else:
                return {"answer": f"No startups found from '{country}'.", "data": None}

    # "total funding"
    if "total funding" in q or "sum of funding" in q:
        if "funding_amount" in df.columns:
            total = df["funding_amount"].sum()
            answer = f"The **total funding** across all {len(df)} startups is **{format_funding(total)}**."
            return {"answer": answer, "data": None}

    # "how many startups" (general)
    if "how many" in q and "startup" in q:
        count = len(df)
        sectors = df["sector"].nunique() if "sector" in df.columns else 0
        answer = f"There are **{count} startups** across **{sectors} sectors** in the database."
        return {"answer": answer, "data": None}

    # "most investors" or "most backed"
    if "most investor" in q or "most backed" in q:
        if "num_investors" in df.columns:
            top = df.nlargest(10, "num_investors")[["name", "sector", "num_investors", "funding_amount"]]
            top["funding_display"] = top["funding_amount"].apply(format_funding)
            answer = "Here are the startups with the most investors:"
            return {"answer": answer, "data": top}

    # "fastest growing"
    if "fastest growing" in q or "highest growth" in q:
        if "revenue_growth" in df.columns:
            top = df.nlargest(10, "revenue_growth")[["name", "sector", "revenue_growth", "funding_amount"]]
            top["funding_display"] = top["funding_amount"].apply(format_funding)
            top["growth_display"] = top["revenue_growth"].apply(lambda x: f"{x:+.1f}%")
            answer = "Here are the fastest growing startups by revenue:"
            return {"answer": answer, "data": top}

    # Default: didn't understand
    return {
        "answer": (
            "I couldn't understand that question. Try asking:\n"
            "- \"Top 10 startups by funding\"\n"
            "- \"How many startups in fintech?\"\n"
            "- \"Best funded sector\"\n"
            "- \"Average funding\"\n"
            "- \"Startups in United States\"\n"
            "- \"Fastest growing startups\"\n"
            "- \"Most backed startups\""
        ),
        "data": None,
    }


# ─── Page Header ──────────────────────────────────────────────────────────
st.markdown("""
<h1 style="
    background: linear-gradient(135deg, #6366F1, #EC4899);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-size: 32px;
">💬 Natural Language Query</h1>
<p style="color: #94A3B8; font-size: 14px; margin-bottom: 24px;">
    Ask questions about the startup data in plain English.
</p>
""", unsafe_allow_html=True)

# Check Ollama
ollama_available = check_ollama()
if ollama_available:
    st.markdown("""
    <div style="
        background: rgba(16,185,129,0.1);
        border: 1px solid rgba(16,185,129,0.3);
        border-radius: 8px;
        padding: 8px 16px;
        display: inline-block;
        margin-bottom: 16px;
    ">
        <span style="color: #10B981;">🟢 Ollama Connected (llama3)</span>
    </div>
    """, unsafe_allow_html=True)
else:
    st.markdown("""
    <div style="
        background: rgba(245,158,11,0.1);
        border: 1px solid rgba(245,158,11,0.3);
        border-radius: 8px;
        padding: 8px 16px;
        display: inline-block;
        margin-bottom: 16px;
    ">
        <span style="color: #F59E0B;">🟡 Using Rule-Based Query Engine</span>
        <span style="color: #94A3B8; font-size: 12px;"> (Install Ollama for AI-powered answers)</span>
    </div>
    """, unsafe_allow_html=True)

# ─── Query Input ──────────────────────────────────────────────────────────
# Example queries
example_queries = [
    "Top 10 startups by funding",
    "How many startups in fintech?",
    "Best funded sector",
    "Average funding",
    "Startups in United States",
    "Fastest growing startups",
]

st.markdown("**Quick queries:**")
quick_cols = st.columns(len(example_queries))
for i, example in enumerate(example_queries):
    with quick_cols[i]:
        if st.button(example, key=f"quick_{i}", use_container_width=True):
            st.session_state["nl_query"] = example

query_input = st.text_input(
    "Ask a question",
    value=st.session_state.get("nl_query", ""),
    placeholder="e.g., Top 5 startups by funding...",
    key="query_input",
)

query_btn = st.button("🔍 Search", key="query_btn", use_container_width=False)

# ─── Results ──────────────────────────────────────────────────────────────
st.markdown("---")

if query_btn and query_input:
    with st.spinner("Processing query..."):
        # Get data from backend
        startups = api_get("/api/analytics/top-startups", params={"limit": 500})

        if startups and "startups" in startups:
            df = pd.DataFrame(startups["startups"])

            if ollama_available:
                # Build data summary for Ollama
                summary = f"""
Total startups: {len(df)}
Sectors: {df['sector'].value_counts().to_dict() if 'sector' in df.columns else 'N/A'}
Total funding: {format_funding(df['funding_amount'].sum()) if 'funding_amount' in df.columns else 'N/A'}
Average funding: {format_funding(df['funding_amount'].mean()) if 'funding_amount' in df.columns else 'N/A'}
Countries: {df['country'].value_counts().head(5).to_dict() if 'country' in df.columns else 'N/A'}
Stages: {df['stage'].value_counts().to_dict() if 'stage' in df.columns else 'N/A'}
Top 5 by funding: {df.nlargest(5, 'funding_amount')[['name', 'funding_amount']].to_dict('records') if 'funding_amount' in df.columns else 'N/A'}
"""
                ollama_response = query_ollama(query_input, summary)
                if ollama_response:
                    st.session_state["nl_result"] = {
                        "answer": ollama_response,
                        "data": None,
                        "source": "ollama",
                    }
                else:
                    # Fallback to rule-based
                    result = rule_based_query(query_input, df)
                    result["source"] = "rule_based"
                    st.session_state["nl_result"] = result
            else:
                result = rule_based_query(query_input, df)
                result["source"] = "rule_based"
                st.session_state["nl_result"] = result
        else:
            st.error("Could not load startup data from backend")

if "nl_result" in st.session_state:
    result = st.session_state["nl_result"]

    # Source indicator
    source = result.get("source", "rule_based")
    source_label = "🤖 AI (Ollama)" if source == "ollama" else "📐 Rule-Based Engine"

    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, rgba(99,102,241,0.1), rgba(139,92,246,0.05));
        border: 1px solid rgba(99,102,241,0.2);
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 16px;
    ">
        <div style="color: #64748B; font-size: 11px; text-transform: uppercase; margin-bottom: 8px;">
            {source_label}
        </div>
        <div style="color: #E2E8F0; font-size: 15px; line-height: 1.7;">
            {result['answer']}
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Data table
    if result.get("data") is not None:
        data_df = result["data"]
        if isinstance(data_df, pd.DataFrame) and not data_df.empty:
            st.markdown("**📊 Supporting Data:**")
            st.dataframe(data_df, use_container_width=True, hide_index=True)
