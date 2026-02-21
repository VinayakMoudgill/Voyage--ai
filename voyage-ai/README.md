# Voyage AI

Production-grade traveller segmentation platform: unsupervised clustering on behavioral data, business insights, and prediction API.

## Features

- **ML pipeline**: K-Means, GMM, DBSCAN, Hierarchical, Spectral, optional Deep Embedded Clustering (DEC)
- **Preprocessing**: imputation, Isolation Forest outliers, log transform, Robust/Standard scaling, PCA/UMAP 2D
- **Evaluation**: Silhouette, Davies–Bouldin, Calinski–Harabasz, BIC/AIC, elbow, auto k-selection
- **BI layer**: auto segment naming, profiling, marketing suggestions, insight generation
- **API**: FastAPI, Pydantic, optional MLflow, model registry, caching, SHAP explainability
- **Frontend**: React (Vite), Tailwind, Recharts, Framer Motion — dashboard, upload, train, 2D viz, insights, predict

## Project structure

```
voyage-ai/
├── backend/                 # FastAPI app
│   ├── app/
│   │   ├── api/routes/       # upload, train, predict, segments, metrics, insights
│   │   ├── config/           # settings from .env
│   │   ├── core/             # logging, cache
│   │   ├── ml/               # preprocessing, clustering, evaluation, registry
│   │   ├── models/           # Pydantic schemas
│   │   ├── services/         # training, prediction, insights
│   │   └── main.py
│   ├── tests/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── .env.example
├── frontend/                 # React (Vite) + Tailwind
│   ├── src/
│   │   ├── api/              # axios client
│   │   ├── components/       # Card, Layout, ClusterViz, MetricsPanel, etc.
│   │   └── pages/            # Dashboard
│   ├── Dockerfile
│   └── package.json
├── scripts/
│   └── generate_sample_data.py
├── docker-compose.yml
└── README.md
```

## Setup

### Backend (local)

```bash
cd voyage-ai/backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# Unix: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # optional
mkdir -p data models
python ../scripts/generate_sample_data.py --out data/sample_travellers.csv
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend (local)

```bash
cd voyage-ai/frontend
npm install
npm run dev
```

Open http://localhost:5173. The dev server proxies `/api` to the backend (see `vite.config.ts`).

### Docker

```bash
cd voyage-ai
# Generate sample data first (optional; or upload CSV via UI)
python scripts/generate_sample_data.py --out backend/data/sample_travellers.csv
docker compose up --build
```

- Backend: http://localhost:8000  
- Frontend: http://localhost:5173 (or 80 if frontend served via nginx in Docker)  
- API docs: http://localhost:8000/docs  

### Example dataset

```bash
python voyage-ai/scripts/generate_sample_data.py --rows 2000 --out voyage-ai/backend/data/sample_travellers.csv
```

CSV must include columns:  
`trip_frequency`, `avg_booking_value`, `destination_diversity`, `avg_session_duration`, `search_count`, `booking_lead_time`, `cancellation_rate`, `device_usage_ratio`, `seasonal_travel_score`.

## API

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/v1/upload` | Upload CSV (multipart) |
| POST | `/api/v1/train` | Train model (body: algorithm, n_clusters, scaler, use_umap) |
| GET | `/api/v1/segments` | List segments, 2D embedding, labels |
| GET | `/api/v1/metrics` | Evaluation metrics |
| GET | `/api/v1/insights` | Business insights and suggestions |
| POST | `/api/v1/predict` | Predict segment for one traveller (optional `?explain=true` for SHAP) |
| POST | `/api/v1/predict/batch` | Batch prediction |

## Tests

```bash
cd voyage-ai/backend
pip install -r requirements.txt
export DATA_DIR=$(mktemp -d) MODEL_DIR=$(mktemp -d)   # Unix
pytest tests/ -v
```

## Configuration (.env)

- `DATA_DIR`, `MODEL_DIR`: paths for uploads and model artifacts  
- `MLFLOW_TRACKING_URI`, `MLFLOW_EXPERIMENT_NAME`: optional experiment tracking  
- `DEFAULT_ALGORITHM`, `MAX_CLUSTERS`, `MIN_CLUSTERS`, `SCALER_TYPE`, `CACHE_TTL_SECONDS`: pipeline and cache tuning  

## License

MIT.
