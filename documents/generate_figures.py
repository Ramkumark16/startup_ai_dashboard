"""Generate figures for the manuscript by using project services.

Run this script from the project root (virtualenv activated):

python manuscript/generate_figures.py

It will create images under manuscript/figures/:
 - fig1_architecture.png
 - fig2_funding_trends.png
 - fig3_ml_importances.png
 - fig4_nlp_example.png
 - fig5_forecast.png

These images are referenced by manuscript/ieee_manuscript.tex.
"""

import os
import sys
from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

# Ensure project root is on path
PROJECT_ROOT = Path(__file__).resolve().parents[1]  # manuscript/../ = project root
sys.path.insert(0, str(PROJECT_ROOT))
os.chdir(PROJECT_ROOT)

FIG_DIR = Path(__file__).resolve().parent / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

def plot_architecture():
    fig, ax = plt.subplots(figsize=(6, 3.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis('off')

    def box(x, y, w, h, label, color='#f4f6f8'):
        rect = plt.Rectangle((x, y), w, h, facecolor=color, edgecolor='black', linewidth=1.2)
        ax.add_patch(rect)
        ax.text(x + w / 2, y + h / 2, label, ha='center', va='center', fontsize=8)

    box(0.4, 2.2, 2.0, 1.4, 'Streamlit\nFrontend')
    box(3.0, 2.2, 2.0, 1.4, 'FastAPI\nBackend')
    box(5.6, 4.0, 1.8, 1.2, 'Data\nService')
    box(7.8, 4.0, 1.8, 1.2, 'ML\nService')
    box(5.6, 1.9, 1.8, 1.2, 'NLP\nService')
    box(7.8, 1.9, 1.8, 1.2, 'Forecast\nService')
    box(6.7, 0.2, 2.9, 1.0, 'Models / Data Store', color='#e8f1ff')

    # Route arrows around the boxes so they do not overlap the labels or box faces.
    ax.annotate('', xy=(3.0, 4.05), xytext=(2.4, 4.05), arrowprops=dict(arrowstyle='->', lw=1.5))
    ax.annotate('', xy=(5.6, 4.05), xytext=(5.0, 4.05), arrowprops=dict(arrowstyle='->', lw=1.2))

    ax.annotate('', xy=(5.6, 4.05), xytext=(5.6, 3.6), arrowprops=dict(arrowstyle='->', lw=1.2))
    ax.annotate('', xy=(7.8, 4.05), xytext=(7.8, 3.6), arrowprops=dict(arrowstyle='->', lw=1.2))
    ax.annotate('', xy=(5.6, 2.0), xytext=(5.6, 1.8), arrowprops=dict(arrowstyle='->', lw=1.2))
    ax.annotate('', xy=(7.8, 2.0), xytext=(7.8, 1.8), arrowprops=dict(arrowstyle='->', lw=1.2))

    # Service outputs to shared storage
    ax.annotate('', xy=(7.6, 1.2), xytext=(7.6, 0.95), arrowprops=dict(arrowstyle='->', lw=1.0))
    ax.annotate('', xy=(9.0, 1.2), xytext=(9.0, 0.95), arrowprops=dict(arrowstyle='->', lw=1.0))

    ax.set_title('System Architecture', fontsize=11, fontweight='bold')
    plt.tight_layout()
    plt.savefig(FIG_DIR / 'fig1_architecture.png', dpi=150)
    plt.close()

def safe_get_data():
    try:
        csv = PROJECT_ROOT / "data" / "startup_funding.csv"
        if csv.exists():
            return pd.read_csv(csv)
    except Exception as e:
        print("CSV load failed:", e)
    # Fallback: generate small synthetic table
    print("Using synthetic sample data")
    return pd.DataFrame({
        "founded_year": np.random.randint(2015, 2024, size=200),
        "funding_amount": np.random.lognormal(15, 1.5, size=200),
        "sector": np.random.choice(["fintech", "saas", "ai_ml", "healthtech"], size=200),
    })

def plot_funding_trends(df):
    if "founded_year" not in df.columns or "funding_amount" not in df.columns:
        print("Missing columns for funding trends")
        return
    df = df.dropna(subset=["founded_year", "funding_amount"]) 
    df["founded_year"] = df["founded_year"].astype(int)
    yearly = df.groupby("founded_year")["funding_amount"].sum().sort_index()

    plt.figure(figsize=(6,3.2))
    plt.plot(yearly.index, yearly.values/1e6, marker='o')
    plt.xlabel('Year')
    plt.ylabel('Total Funding (USD millions)')
    plt.title('Yearly Funding Totals')
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "fig2_funding_trends.png", dpi=150)
    plt.close()

def plot_ml_importances():
    try:
        from backend.services.ml_service import MLService, FEATURE_NAMES
        svc = MLService()
        model = svc.model
        if model is None:
            print("No model available for importances")
            return
        classifier = model.named_steps["classifier"]
        importances = classifier.feature_importances_
        names = [
            "Company Age", "Funding (log)", "Num Investors",
            "Sector", "Stage", "Team Size", "Revenue Growth"
        ]
        plt.figure(figsize=(6,3.2))
        y_pos = np.arange(len(names))
        plt.barh(y_pos, importances[::-1], align='center')
        plt.yticks(y_pos, names[::-1])
        plt.xlabel('Importance')
        plt.title('ML Feature Importances')
        plt.tight_layout()
        plt.savefig(FIG_DIR / "fig3_ml_importances.png", dpi=150)
        plt.close()
    except Exception as e:
        print("ML importances generation failed:", e)

def plot_nlp_example():
    try:
        from backend.services.nlp_service import NLPService
        nlp = NLPService()
        sample = (
            "Our revolutionary AI-powered platform leverages deep learning and computer vision "
            "to transform medical diagnostics. Using proprietary neural network architectures, "
            "we analyze medical images with high accuracy and reduce diagnostic time."
        )
        res = nlp.analyze_pitch(sample)
        # Render text into a figure
        fig, ax = plt.subplots(figsize=(6,3.2))
        ax.axis('off')
        txt = f"Sentiment: {res.get('sentiment')} ({res.get('sentiment_score')})\n"
        txt += f"Innovation score: {res.get('innovation_score')}\n"
        txt += "Keywords: " + ", ".join(res.get('keywords', [])[:8]) + "\n\n"
        txt += "Explanation: " + res.get('explanation', '')
        ax.text(0, 1, txt, va='top', fontsize=9, wrap=True)
        plt.tight_layout()
        plt.savefig(FIG_DIR / "fig4_nlp_example.png", dpi=150)
        plt.close()
    except Exception as e:
        print("NLP example generation failed:", e)

def plot_forecast(df):
    try:
        from backend.services.forecast_service import ForecastService
        fc = ForecastService()
        # choose most common sector
        if "sector" in df.columns:
            sector = df["sector"].value_counts().index[0]
        else:
            sector = "saas"
        result = fc.forecast_sector(df, sector, years=3)
        hist = pd.DataFrame(result.get('historical', []))
        fcast = pd.DataFrame(result.get('forecast', []))

        plt.figure(figsize=(6,3.2))
        if not hist.empty:
            hist['year'] = pd.to_datetime(hist['date']).dt.year
            plt.plot(hist['year'], hist['funding'], label='Historical', marker='o')
        if not fcast.empty:
            fcast['year'] = pd.to_datetime(fcast['date']).dt.year
            plt.plot(fcast['year'], fcast['funding'], label='Forecast', marker='o')
            plt.fill_between(fcast['year'], fcast['lower'], fcast['upper'], color='gray', alpha=0.2)

        plt.xlabel('Year')
        plt.ylabel('Funding (USD)')
        plt.title(f"Forecast for sector: {sector}")
        plt.legend()
        plt.grid(alpha=0.3)
        plt.tight_layout()
        plt.savefig(FIG_DIR / "fig5_forecast.png", dpi=150)
        plt.close()
    except Exception as e:
        print("Forecast generation failed:", e)

def main():
    df = safe_get_data()
    plot_architecture()
    plot_funding_trends(df)
    plot_ml_importances()
    plot_nlp_example()
    plot_forecast(df)
    print("Figures generated in:", FIG_DIR)

if __name__ == '__main__':
    main()
