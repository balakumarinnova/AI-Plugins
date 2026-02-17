# AI Plugins — Microservice Architecture

A unified repository for AI-powered plugins, structured as independent microservices with a single API Gateway entry point.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    .NET Application                         │
└────────────────────────┬────────────────────────────────────┘
                         │  HTTP
                         ▼
              ┌─────────────────────┐
              │   API Gateway       │
              │   Port 5000         │
              └──┬──────┬───────┬───┘
                 │      │       │
    ┌────────────┘      │       └────────────┐
    ▼                   ▼                    ▼
┌──────────┐    ┌──────────────┐    ┌──────────────┐
│   AI     │    │   Demand     │    │   Forecast   │
│  Recom.  │    │  Forecast    │    │    Graph     │
│  :5001   │    │   :5002      │    │    :5003     │
└──────────┘    └──────────────┘    └──────────────┘
```

## Services

| Service | Port | Description |
|---|---|---|
| **API Gateway** | 5000 | Routes requests to the correct service |
| **AI Recommendation** | 5001 | LLM-powered recommendations for anomalies |
| **Demand Forecast** | 5002 | ML-based demand prediction (Prophet, XGBoost, LSTM) |
| **Forecast Graph** | 5003 | Interactive forecast visualization (Plotly) |

## Quick Start

### Option 1: Local (Recommended for Development)

```bash
# 1. Run setup (creates venv + installs all dependencies)
setup_env.bat

# 2. Edit .env with your API keys
notepad .env

# 3. Start all services
start_all.bat
```

### Option 2: Docker

```bash
# 1. Build and start all services
docker-compose up --build

# 2. Stop all services
docker-compose down
```

## API Endpoints

### Via Gateway (http://localhost:5000)

| Method | Endpoint | Routed To |
|---|---|---|
| `POST` | `/api/recommendation` | AI Recommendation → `/api/recommendations` |
| `POST` | `/api/forecast` | Demand Forecast → `/predict` |
| `GET/POST` | `/api/graph` | Forecast Graph |
| `GET` | `/health` | Aggregated health check |

### Direct Service Access

| Service | Endpoint |
|---|---|
| AI Recommendation | `POST http://localhost:5001/api/recommendations` |
| Demand Forecast | `POST http://localhost:5002/predict` |
| Forecast Graph | `GET  http://localhost:5003/` |

## Folder Structure

```
AI Plugins/
├── README.md               ← This file
├── requirements.txt        ← Unified dependencies
├── .env.example            ← Environment template
├── docker-compose.yml      ← Docker orchestration
├── setup_env.bat           ← One-command setup
├── start_all.bat           ← Start all services
│
├── gateway/                ← API Gateway
│   ├── app.py
│   ├── Dockerfile
│   └── requirements.txt
│
├── services/
│   ├── ai_recommendation/  ← AI Recommendation Service
│   ├── demand_forecast/    ← Demand Forecast Service
│   └── forecast_graph/     ← Forecast Graph Service
│
└── docs/                   ← Documentation
    ├── ai_recommendation/
    ├── demand_forecast/
    └── forecast_graph/
```

## Environment Setup

Copy `.env.example` to `.env` and fill in your values:

```bash
copy .env.example .env
```

Key variables:
- `LLM_API_KEY` — Azure OpenAI API key
- `LLM_ENDPOINT` — Azure OpenAI endpoint URL
- `LLM_MODEL` — Model deployment name (e.g., gpt-4o)

## Documentation

Detailed integration guides and API docs are in the `docs/` folder:
- [AI Recommendation Guide](docs/ai_recommendation/BACKEND_TEAM_README.md)
- [Demand Forecast Integration](docs/demand_forecast/BACKEND_INTEGRATION_GUIDE.md)
- [Forecast Graph README](docs/forecast_graph/README.md)
