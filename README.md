# 🛒 MyShop — Professional Multi-Vendor E-Commerce Marketplace

[![Python](https://img.shields.io/badge/Python-3.13-blue)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.165.0-green)](https://fastapi.tiangolo.com)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-18-blue)](https://postgresql.org)

A professional, secure, scalable, AI-powered multi-vendor e-commerce marketplace built with FastAPI and PostgreSQL.

---

## 🚀 Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.13, FastAPI, REST API |
| ORM | SQLModel, SQLAlchemy |
| Database | PostgreSQL 18 |
| Validation | Pydantic v2 |
| Auth | JWT (Access + Refresh tokens) |
| Migrations | Alembic |
| Cache | Redis |
| Testing | Pytest, HTTPX |
| Docs | Swagger UI, ReDoc |

---

## 📁 Project Structure

```
MyShop/
├── backend/
│   ├── app/
│   │   ├── main.py          ← FastAPI application entry point
│   │   ├── core/
│   │   │   └── config.py    ← App settings (pydantic-settings)
│   │   ├── api/
│   │   │   └── v1/          ← API version 1 routes
│   │   ├── models/          ← SQLModel database models
│   │   ├── schemas/         ← Pydantic request/response schemas
│   │   ├── services/        ← Business logic layer
│   │   ├── repositories/    ← Database access layer
│   │   ├── dependencies/    ← FastAPI dependency injection
│   │   ├── middleware/       ← Custom middleware
│   │   ├── integrations/    ← Payment, courier, AI integrations
│   │   ├── tasks/           ← Background tasks
│   │   ├── utils/           ← Helper functions
│   │   └── db/              ← Database engine & session
│   ├── alembic/             ← Database migrations
│   └── tests/               ← Test suite
├── .env                     ← Local environment (DO NOT COMMIT)
├── .env.example             ← Environment template
├── requirements.txt         ← Python dependencies
└── README.md
```

---

## ⚡ Quick Start

### 1. Setup Virtual Environment

```powershell
cd D:\FastAPI_Practical\MyShop
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Configure Environment

```powershell
Copy-Item .env.example .env
# Edit .env with your actual values
```

### 3. Run Development Server

```powershell
cd backend
..\.venv\Scripts\uvicorn.exe app.main:app --reload --host 127.0.0.1 --port 8000
```

---

## 🌐 API Endpoints

| URL | Description |
|-----|-------------|
| http://127.0.0.1:8000/docs | Swagger UI |
| http://127.0.0.1:8000/redoc | ReDoc docs |
| http://127.0.0.1:8000/api/v1/health | Health check |
| http://127.0.0.1:8000/api/v1/ | API root |

---

## 📋 Development Roadmap

| Step | Feature | Status |
|------|---------|--------|
| 01 | Project Setup & FastAPI | ✅ Done |
| 02 | PostgreSQL & SQLModel | 🔄 Next |
| 03 | Authentication & JWT | ⏳ Pending |

**License:** MIT

