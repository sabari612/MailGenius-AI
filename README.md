<div align="center">

# MailGenius AI

**Production-grade AI Email Assistant with demo inbox, LangGraph agent, and enterprise analytics.**

[![Python 3.12+](https://img.shields.io/badge/python-3.12+-2563EB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.32+-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![LangChain](https://img.shields.io/badge/LangChain-LangGraph-1C3C3C?style=for-the-badge&logo=chainlink&logoColor=white)](https://www.langchain.com/)
[![Tests](https://img.shields.io/badge/tests-99%20passed-059669?style=for-the-badge)](tests/)
[![Coverage](https://img.shields.io/badge/coverage-85%25-059669?style=for-the-badge)](tests/)
[![License: MIT](https://img.shields.io/badge/license-MIT-64748B?style=for-the-badge)](LICENSE)

[Features](#features) · [Architecture](#architecture) · [Installation](#installation) · [Docker](#docker) · [API](#api-documentation) · [Contributing](#contributing)

---

```
  ┌─────────────────────────────────────────────────────────────┐
  │  Compose · Reply · Summarize · Detect Scams · Coach Writing │
  │  Gmail Inbox · Semantic Search · Attachments · LangGraph AI │
  └─────────────────────────────────────────────────────────────┘
```

</div>

## Overview

MailGenius AI is a full-stack AI email assistant designed as a portfolio-grade production system. It combines a modern Streamlit frontend, a FastAPI backend with JWT authentication, LangGraph-powered conversational AI, ChromaDB semantic search, and SQLite analytics — all orchestrated through a clean modular architecture.

> Write better emails faster. Detect scams before you click. Search your inbox in plain English.

## Features

| Category | Capability |
|---|---|
| **AI Assistant** | LangGraph agent with 8 tools — compose, reply, translate, rewrite, detect scams, extract meetings |
| **Gmail Inbox** | Demo inbox, unread summarization, natural language search |
| **Email Studio** | Compose + live quality meter + rewrite panel + Smart Reply (3 variants) |
| **Writing Coach** | 5-dimension scoring: Professionalism, Clarity, Grammar, Confidence, Politeness |
| **Scam Detector** | Scam probability, phishing links, urgency tricks, suspicious domains |
| **Meeting Extractor** | Auto-extract dates, times, participants, action items, deadlines |
| **Attachments** | Summarize PDF, DOCX, PPTX before replying |
| **Analytics Dashboard** | Weekly charts, AI scores, tone tracking, export metrics |
| **REST API** | JWT-secured FastAPI endpoints for coach, scam analysis, and compose |

## Architecture

```mermaid
flowchart TB
    subgraph Frontend["Streamlit Frontend"]
        UI[Pages & Components]
        SB[Sidebar Navigation]
    end

    subgraph Backend["FastAPI Backend"]
        API[REST API]
        JWT[JWT Auth]
    end

    subgraph Services["Service Layer"]
        ES[Email Service]
        GS[Gmail Service]
        AG[LangGraph Agent]
        VS[Vector Store]
        DB[(SQLite)]
    end

    subgraph AI["AI Layer"]
        LC[LangChain]
        OL[Ollama / HuggingFace]
        CD[ChromaDB]
    end

    UI --> Services
    API --> JWT
    JWT --> Services
    Services --> LC
    LC --> OL
    VS --> CD
    GS --> DB
    ES --> DB
    AG --> LC
```

## Screenshots

> Add screenshots to `screenshots/` and reference them here for your portfolio.

| Dashboard | AI Assistant | Email Studio |
|---|---|---|
| `screenshots/dashboard.png` | `screenshots/assistant.png` | `screenshots/studio.png` |

| Gmail Inbox | Writing Coach | Scam Detector |
|---|---|---|
| `screenshots/gmail.png` | `screenshots/coach.png` | `screenshots/scam.png` |

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Streamlit, Plotly, Custom CSS |
| Backend | FastAPI, Uvicorn, JWT (python-jose) |
| AI | LangChain, LangGraph, Ollama, HuggingFace |
| Search | ChromaDB (semantic email search) |
| Database | SQLite (analytics, Gmail cache) |
| Documents | python-docx, ReportLab, pypdf, python-pptx |
| DevOps | Docker, Docker Compose, GitHub Actions |
| Testing | pytest, pytest-cov (85% coverage, 99 tests) |

## Installation

### Prerequisites

- Python 3.12+ (3.10+ supported)
- [Ollama](https://ollama.ai/) with a pulled model (default: `llama3.2`)

### Local Setup

```bash
git clone https://github.com/yourusername/mailgenius-ai.git
cd mailgenius-ai

python -m venv venv
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows

pip install -r requirements.txt
copy .env.example .env          # Windows
cp .env.example .env            # macOS/Linux
```

Start Ollama:

```bash
ollama pull llama3.2
ollama serve
```

Launch the application:

```bash
# Streamlit UI
streamlit run app.py

# FastAPI backend (separate terminal)
uvicorn backend.main:app --reload --port 8000
```

| Service | URL |
|---|---|
| Streamlit UI | http://localhost:8501 |
| FastAPI API | http://localhost:8000 |
| API Docs | http://localhost:8000/docs |

## Docker

```bash
docker-compose up --build
```

This starts Streamlit (8501), FastAPI (8000), and Ollama (11434).

Optional Redis cache:

```bash
docker-compose --profile cache up --build
```

## API Documentation

### Authentication

```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"demo@mailgenius.ai","password":"demo"}'
```

### Endpoints

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| GET | `/health` | No | Health check |
| GET | `/ready` | No | Readiness probe |
| POST | `/auth/login` | No | Obtain JWT token |
| GET | `/auth/me` | JWT | Current user info |
| POST | `/api/v1/emails/compose` | JWT | Compose an email |
| POST | `/api/v1/emails/analyze/coach` | JWT | Writing coach analysis |
| POST | `/api/v1/emails/analyze/scam` | JWT | Scam detection |

### Example: Scam Analysis

```bash
curl -X POST http://localhost:8000/api/v1/emails/analyze/scam \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"content":"URGENT: Click here to verify your account!"}'
```

## Folder Structure

```
mailgenius-ai/
├── app.py                     # Streamlit entry point
├── backend/                   # FastAPI REST API + JWT
│   ├── main.py
│   ├── auth.py
│   └── routes/
├── components/                # Reusable UI components
├── views/                     # Streamlit view modules (not pages/ - reserved by Streamlit)
├── services/                  # Business logic layer
│   ├── agent_service.py       # LangGraph AI assistant
│   ├── gmail_service.py       # Demo inbox + search cache
│   ├── vector_store_service.py
│   └── ...
├── database/                  # SQLite repositories
├── prompts/                   # LLM prompt templates
├── tests/                     # pytest suite (99 tests)
├── data/                      # SQLite + ChromaDB storage
├── docker-compose.yml
├── Dockerfile
└── .github/workflows/ci.yml
```

## Testing

```bash
pytest tests/ --cov=services --cov=utils --cov=prompts --cov=database --cov=backend --cov-report=term-missing
```

| Metric | Value |
|---|---|
| Tests | 99 passed |
| Coverage | 85% (business logic layer) |

## Configuration

| Variable | Default | Description |
|---|---|---|
| `LLM_PROVIDER` | `ollama` | LLM provider (`ollama` or `huggingface`) |
| `OLLAMA_MODEL` | `llama3.2` | Ollama model name |
| `JWT_SECRET_KEY` | (required in prod) | JWT signing secret |
| `DEMO_API_EMAIL` | `demo@mailgenius.ai` | API demo login email |
| `DEMO_API_PASSWORD` | `demo` | API demo login password |

## Future Roadmap

- [ ] Optional real Gmail integration (self-hosted OAuth)
- [ ] Redis caching for LLM responses
- [ ] Multi-user PostgreSQL backend
- [ ] React frontend option alongside Streamlit
- [ ] Email scheduling and send integration
- [ ] Fine-tuned models for domain-specific writing
- [ ] Kubernetes deployment manifests

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Write tests for your changes
4. Ensure `pytest` passes with 80%+ coverage
5. Run `ruff check .` for linting
6. Submit a pull request

## License

MIT License — see [LICENSE](LICENSE) for details.

---

<div align="center">

Built with Python, LangChain, and Streamlit.

**MailGenius AI** — Write smarter. Detect faster. Reply better.

</div>
