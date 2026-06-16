# 🚀 AI Startup Ecosystem Intelligence Dashboard

A production-ready AI-powered startup analytics platform with ML predictions, NLP analysis, and sector forecasting.

## Features

- **📊 Analytics Dashboard**: Interactive funding trends, sector distributions, geographic heatmaps, and filterable data tables
- **🤖 Success Predictor**: ML-powered startup success prediction using GradientBoosting
- **🧠 NLP Pitch Analyzer**: Sentiment analysis, innovation scoring, and keyword extraction
- **🔮 Sector Forecast**: Statistical time-series forecasting with confidence intervals
- **💬 Natural Language Query**: Ask questions about data in plain English (with optional Ollama/LLM support)

## Tech Stack

- **Backend**: FastAPI (Python 3.11)
- **Frontend**: Streamlit
- **ML**: scikit-learn (GradientBoostingClassifier)
- **NLP**: VADER Sentiment Analysis + custom keyword extraction
- **Forecasting**: Holt-Winters Exponential Smoothing (statsmodels)
- **Database**: SQLite (SQLAlchemy)
- **Data**: Web scraping (BeautifulSoup) + synthetic data fallback

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Generate Synthetic Data
```bash
python data/generate_data.py
```

### 3. Start Backend
```bash
set PYTHONPATH=.
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Start Frontend (in a new terminal)
```bash
set PYTHONPATH=.
streamlit run frontend/app.py --server.port 8501
```

### 5. Verify
- Backend: http://localhost:8000/health
- API Docs: http://localhost:8000/docs
- Dashboard: http://localhost:8501

## Docker

```bash
docker-compose up --build
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/api/analytics/overview` | GET | Dashboard overview stats |
| `/api/analytics/funding-trends` | GET | Yearly funding data |
| `/api/analytics/sector-distribution` | GET | Sector breakdown |
| `/api/analytics/top-startups` | GET | Top startups (filterable) |
| `/api/analytics/heatmap` | GET | Geographic funding data |
| `/api/analytics/refresh` | GET | Force data refresh |
| `/api/predict/success` | POST | ML success prediction |
| `/api/nlp/analyze` | POST | NLP pitch analysis |
| `/api/forecast/sectors/list` | GET | Available sectors |
| `/api/forecast/{sector}` | GET | Sector forecast |

## Project Structure

```
startup-dashboard/
├── backend/
│   ├── main.py            # FastAPI app
│   ├── schemas.py         # Pydantic models
│   ├── database.py        # SQLAlchemy setup
│   ├── api/               # API route handlers
│   └── services/          # Business logic
├── frontend/
│   ├── app.py             # Streamlit entry
│   ├── pages/             # Dashboard pages
│   └── components/        # Reusable UI components
├── data/                  # CSV data + generator
├── models/                # Trained ML models
├── ml/                    # ML training scripts
├── utils/                 # Logging + helpers
├── requirements.txt
├── Dockerfile
└── docker-compose.yml
```
