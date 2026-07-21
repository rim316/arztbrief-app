# eArztbrief System

AI-Assisted Electronic Medical Letter System for German Cardiologists

## 🎯 Project Overview

A full-stack web application that assists German cardiologists in creating professional electronic medical letters (eArztbriefe) using AI-powered dictation, text generation, and quality checks.

**Tech Stack:**
- **Frontend:** React 18 + Vite, German UI
- **Backend:** Python 3.11 + FastAPI
- **Database:** PostgreSQL 15
- **AI:** Bayer internal LLM API (OpenAI-compatible)
- **Speech-to-Text:** Planned for Phase 2
- **PDF Generation:** LaTeX (TeXLive)

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose
- Git

### Run Locally

```bash
# Clone the repository
git clone <repository-url>
cd dd-temp-arztbrief

# Start all services
docker compose up -d --build

# Check status
docker compose ps

# View logs
docker compose logs -f

# Stop services
docker compose down
```

### Access the Application

- **Frontend:** http://localhost:8080
- **Backend API:** http://localhost:8080/api
- **API Documentation (Swagger):** http://localhost:8080/api/docs
- **Database:** PostgreSQL on port 5432

### Test User Credentials

- **Username:** `dr.kardio`
- **Password:** `demo123` (to be implemented in Phase 2)

## 📊 Development Status

**Phase 1 - Foundation: ✅ COMPLETE**
- Docker infrastructure
- Database schema and seed data
- Patient and Recipient CRUD APIs
- Basic React frontend

**Phase 2 - Letter Creation & Dictation: 🔄 READY TO START**
- Letter CRUD endpoints
- Audio recording UI
- Transcription service
- Section-by-section editing

**Phase 3-9:** See `.plan/plan.md` for complete roadmap

## 📁 Project Structure

```
dd-temp-arztbrief/
├── frontend/               # React + nginx
│   ├── src/
│   ├── Dockerfile
│   └── nginx.local.conf
├── backend/                # FastAPI + Python
│   ├── routers/            # API endpoints
│   ├── models.py           # SQLAlchemy ORM
│   ├── schemas.py          # Pydantic validation
│   ├── database.py         # DB connection
│   ├── main.py             # FastAPI app
│   ├── requirements.txt
│   └── Dockerfile
├── database/
│   ├── init/               # Schema SQL
│   └── seed/               # Seed data SQL
├── docs/
│   └── PROJECT_STATUS.md   # Current status
├── .plan/
│   └── plan.md             # Complete implementation plan
└── docker-compose.yml
```

## 🔧 API Endpoints

### Patients
- `GET /api/patients` - List patients (with search)
- `GET /api/patients/{id}` - Get patient details
- `POST /api/patients` - Create patient
- `PUT /api/patients/{id}` - Update patient
- `DELETE /api/patients/{id}` - Delete patient

### Recipients
- `GET /api/recipients` - List recipients (with filters)
- `GET /api/recipients/{id}` - Get recipient details
- `POST /api/recipients` - Create recipient
- `PUT /api/recipients/{id}` - Update recipient
- `DELETE /api/recipients/{id}` - Delete recipient

## 🗄️ Database Schema

- **users** - Authentication
- **patients** - Synthetic patient data
- **recipients** - Physicians and institutions
- **letters** - Main document with sections
- **letter_versions** - Audit trail (transcription → AI → edits)
- **attachments** - File uploads (lab results, EKG, etc.)

## 📝 Seed Data

The database comes pre-populated with:
- **10 synthetic patients** (obviously fake data: Max Mustermann, Erika Musterfrau, etc.)
- **6 recipients** (3 physicians, 3 institutions in München)
- **1 test user** (dr.kardio)

## 🧪 Development

### Backend Development

```bash
# Watch backend logs
docker compose logs -f backend

# Access backend container
docker exec -it arztbrief-backend bash

# Run database migrations (when added)
docker exec -it arztbrief-backend alembic upgrade head
```

### Frontend Development

```bash
# Watch frontend logs
docker compose logs -f frontend

# Rebuild frontend only
docker compose up -d --build frontend
```

### Database Access

```bash
# Connect to PostgreSQL
docker exec -it arztbrief-db psql -U arztbrief_user -d arztbrief

# View tables
\dt

# Query patients
SELECT * FROM patients;

# Query recipients
SELECT * FROM recipients;
```

## 🔒 Security Features

- ✅ nginx security headers (X-Frame-Options, X-Content-Type-Options, etc.)
- ✅ Non-root user in Docker containers
- ✅ Parameterized SQL queries (SQLAlchemy ORM)
- ✅ Input validation (Pydantic schemas)
- ⏳ Password hashing (Phase 2)
- ⏳ Session management (Phase 2)

## 🌐 Environment Variables

Optional configuration via environment variables:

```bash
# LLM Configuration (Bayer internal API)
SECRET_1=<LLM endpoint URL>
API_KEY=<LLM API key>
SECRET_2=<LLM model name, default: gpt-4>

# SMTP Configuration (for email sending)
SMTP_HOST=<SMTP server>
SMTP_PORT=<SMTP port, default: 587>
SMTP_USER=<SMTP username>
SMTP_PASSWORD=<SMTP password>
```

## 📖 Documentation

- **Implementation Plan:** `.plan/plan.md` (9-phase roadmap)
- **Project Status:** `docs/PROJECT_STATUS.md` (current progress)
- **API Documentation:** http://localhost:8080/api/docs (Swagger UI)

## ❓ Troubleshooting

**Containers won't start:**
```bash
docker compose down
docker compose up -d --build
docker compose logs
```

**Database connection error:**
```bash
# Check database is healthy
docker compose ps

# Check logs
docker compose logs database
```

**Port already in use:**
```bash
# Change ports in docker-compose.yml
ports:
  - "8081:80"  # Instead of 8080:80
```

## 📞 Next Steps

1. **Implement Authentication** (Phase 2)
2. **Create Letter CRUD endpoints** (Phase 2)
3. **Add Audio Recording UI** (Phase 2)
4. **Integrate Transcription Service** (Phase 2)
5. **Add AI Text Enhancement** (Phase 3)

See `.plan/plan.md` for the complete roadmap.

---

**Built with:** FastAPI • React • PostgreSQL • Docker • LaTeX
