# SuperKart Sales Forecasting - Deployment

Backend (Flask API) and frontend (Streamlit UI) for a tuned XGBoost model that
predicts total product-store sales revenue.

Test performance: **RMSE 285.5, R-squared 0.929, MAPE 4.4%**

## Layout

```
backend/              Flask API + the serialized model pipeline   (port 7860)
frontend/             Streamlit UI                                (port 8501)
docker-compose.yml    runs both together
.devcontainer/        Codespaces config (docker-in-docker, ports pre-forwarded)
```

## Running in GitHub Codespaces

1. Code -> Codespaces -> Create codespace on main
2. Wait for the build. `postCreateCommand` runs `docker compose up --build -d` automatically.
3. Open the PORTS tab, right-click 7860 and 8501 -> Port Visibility -> Public
4. Click the 8501 URL to open the app

## Running locally

```bash
docker compose up --build
```

Then open http://localhost:8501

## API

| Method | Path | Body | Returns |
|--------|------|------|---------|
| GET | `/` | - | health check |
| POST | `/v1/predict` | JSON, one record | `{"Predicted Sales": 2870.09}` |
| POST | `/v1/predictbatch` | multipart CSV | the same rows plus a `Predicted Sales` column |

All preprocessing (scaling, one-hot encoding, feature ordering) lives inside the
serialized pipeline, so the API accepts raw feature values only.
