# Environment Variables Guide

## Overview

The eArztbrief backend uses environment variables for configuration. This guide explains how to set up and use these variables in different environments.

---

## Quick Start (Local Development)

### 1. The `.env` File is Already Created

A `.env` file with default values is already in the project root:

```bash
/workspaces/dd-temp-arztbrief/.env
```

### 2. Default Configuration (Works Out of the Box)

The default `.env` file is configured for local development:
- ✅ Database connects to docker-compose PostgreSQL
- ✅ AI/LLM in mock mode (no API key needed)
- ✅ Email in mock mode (logs to console)
- ✅ All features work without external dependencies

### 3. Start Using It

```bash
# Just start the containers - .env is automatically loaded
docker-compose up -d --build

# That's it! The application is running with mock services.
```

**No additional setup required for local development!**

---

## Environment Variables Reference

### Database

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `postgresql://arztbrief_user:arztbrief_pass@database:5432/arztbrief` | PostgreSQL connection string |

### LLM / AI Configuration

| Variable | Default | Description | GitHub Secret |
|----------|---------|-------------|---------------|
| `SECRET_1` | *(empty)* | LLM endpoint URL | `APP_SECRET_1` |
| `API_KEY` | *(empty)* | LLM API authentication key | `APP_API_KEY` |
| `SECRET_2` | `gpt-4` | Model name to use | `APP_SECRET_2` |
| `LLM_TEMPERATURE` | `0.1` | Creativity (0-1) | - |
| `LLM_MAX_TOKENS` | `2000` | Max response length | - |

**Alternative naming** (if you prefer explicit names):
- `LLM_ENDPOINT` → instead of `SECRET_1`
- `LLM_API_KEY` → instead of `API_KEY`
- `LLM_MODEL` → instead of `SECRET_2`

### SMTP Email Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `SMTP_HOST` | *(empty)* | SMTP server hostname |
| `SMTP_PORT` | `587` | SMTP port (587=TLS, 465=SSL) |
| `SMTP_USER` | *(empty)* | SMTP username |
| `SMTP_PASSWORD` | *(empty)* | SMTP password |
| `SMTP_SENDER` | *(empty)* | From email address |

### Application Settings

| Variable | Default | Description |
|----------|---------|-------------|
| `ENVIRONMENT` | `development` | Environment name |
| `PORT` | `3000` | Backend port |
| `CORS_ORIGINS` | `*` | Allowed origins (comma-separated) |
| `LOG_LEVEL` | `INFO` | Logging level |

### Security (Production)

| Variable | Default | Description | GitHub Secret |
|----------|---------|-------------|---------------|
| `JWT_SECRET` | *(empty)* | JWT signing key | `APP_JWT_SECRET` |
| `ENCRYPTION_KEY` | *(empty)* | Data encryption key | `APP_ENCRYPTION_KEY` |
| `WEBHOOK_SECRET` | *(empty)* | Webhook validation | `APP_WEBHOOK_SECRET` |

### Feature Flags

| Variable | Default | Description |
|----------|---------|-------------|
| `ENABLE_WHISPER` | `false` | Use real Whisper (vs mock) |
| `ENABLE_EMAIL` | `false` | Use real SMTP (vs mock) |
| `ENABLE_AI` | `true` | Use AI enhancement |

---

## Usage Scenarios

### Scenario 1: Local Development (Default)

**No changes needed!** Just use the existing `.env` file.

```bash
docker-compose up -d --build
```

- Database: docker-compose PostgreSQL
- AI: Mock responses
- Email: Logs to console
- Transcription: Mock text

### Scenario 2: Connect to Real OpenAI API

Edit `.env`:

```bash
# OpenAI Configuration
SECRET_1=https://api.openai.com/v1/chat/completions
API_KEY=sk-your-actual-openai-key-here
SECRET_2=gpt-4
```

Restart backend:
```bash
docker-compose restart backend
```

### Scenario 3: Connect to Azure OpenAI

Edit `.env`:

```bash
# Azure OpenAI Configuration
SECRET_1=https://your-resource.openai.azure.com/openai/deployments/gpt-4/chat/completions?api-version=2023-05-15
API_KEY=your-azure-api-key
SECRET_2=gpt-4
```

### Scenario 4: Enable Real Email Sending

Edit `.env`:

```bash
# Office 365 SMTP
SMTP_HOST=smtp.office365.com
SMTP_PORT=587
SMTP_USER=your-email@bayer.com
SMTP_PASSWORD=your-password
ENABLE_EMAIL=true
```

Or for Gmail with app password:

```bash
# Gmail SMTP
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-specific-password
ENABLE_EMAIL=true
```

### Scenario 5: Connect to Bayer Internal LLM

Edit `.env`:

```bash
# Bayer Internal API (example)
SECRET_1=https://internal-llm-api.bayer.com/v1/chat
API_KEY=your-internal-api-token
SECRET_2=bayer-gpt-model
```

---

## Production Deployment

### DO NOT Create .env in Production!

For production deployment (ECS), use **GitHub Secrets** instead:

1. Go to GitHub repository → **Settings** → **Secrets and variables** → **Actions**
2. Click **New repository secret**
3. Add secrets with `APP_` prefix:

| GitHub Secret Name | Becomes Container Env Var | Example Value |
|--------------------|---------------------------|---------------|
| `APP_SECRET_1` | `SECRET_1` | `https://api.openai.com/v1/chat/completions` |
| `APP_API_KEY` | `API_KEY` | `sk-proj-...` |
| `APP_SECRET_2` | `SECRET_2` | `gpt-4` |
| `APP_DATABASE_URL` | `DATABASE_URL` | `postgresql://user:pass@host:5432/db` |
| `APP_JWT_SECRET` | `JWT_SECRET` | *(random 32-byte hex)* |

### Why APP_ Prefix?

The deployment workflow strips `APP_` prefix before injecting into containers:
- `APP_OPENAI_KEY` → `OPENAI_KEY` in container
- `APP_DATABASE_URL` → `DATABASE_URL` in container

This prevents accidental secret exposure and follows platform conventions.

---

## Checking Current Configuration

### View Current Environment in Backend Container

```bash
# View all environment variables
docker-compose exec backend env | grep -E "DATABASE_URL|SECRET_|API_KEY|SMTP"

# View specific variable
docker-compose exec backend printenv DATABASE_URL
```

### Test Database Connection

```bash
# From backend container
docker-compose exec backend python -c "
from database import engine
try:
    conn = engine.connect()
    print('✅ Database connection successful')
    conn.close()
except Exception as e:
    print(f'❌ Database connection failed: {e}')
"
```

### Test LLM Configuration

```bash
# Check if LLM variables are set
docker-compose exec backend python -c "
import os
print('LLM Endpoint:', os.getenv('SECRET_1') or 'Not set (using mock)')
print('API Key:', '***' if os.getenv('API_KEY') else 'Not set (using mock)')
print('Model:', os.getenv('SECRET_2', 'gpt-4'))
"
```

---

## Troubleshooting

### Problem: Changes to .env Not Taking Effect

**Solution**: Restart the backend container
```bash
docker-compose restart backend

# Or rebuild completely
docker-compose down
docker-compose up -d --build
```

### Problem: Database Connection Refused

**Check**:
1. Database container is running: `docker-compose ps database`
2. DATABASE_URL is correct in `.env`
3. Database is healthy: `docker-compose exec database pg_isready`

**Fix**:
```bash
# Restart database
docker-compose restart database

# Wait for healthy status
docker-compose ps database
```

### Problem: AI Not Working (Even With API Key)

**Check**:
1. API key is set: `docker-compose exec backend printenv API_KEY`
2. Endpoint is correct: `docker-compose exec backend printenv SECRET_1`
3. Check backend logs: `docker-compose logs backend | grep -i llm`

**Common Issues**:
- Missing `https://` in endpoint URL
- Wrong API version for Azure OpenAI
- Expired or invalid API key
- Network/firewall blocking external API

### Problem: .env File Not Found

**Solution**: The `.env` file should already exist in project root. If missing:
```bash
# Copy from example
cp .env.example .env

# Or create with defaults
cat > .env << 'EOF'
DATABASE_URL=postgresql://arztbrief_user:arztbrief_pass@database:5432/arztbrief
SECRET_1=
API_KEY=
SECRET_2=gpt-4
ENVIRONMENT=development
EOF
```

---

## Security Best Practices

### ✅ DO

- ✅ Use `.env` for local development only
- ✅ Use GitHub Secrets for production
- ✅ Keep `.env` in `.gitignore` (already configured)
- ✅ Never commit `.env` to git
- ✅ Use environment variables for ALL secrets
- ✅ Rotate API keys regularly
- ✅ Use app-specific passwords for email

### ❌ DON'T

- ❌ Commit `.env` to git
- ❌ Share `.env` via Slack/email
- ❌ Hardcode secrets in code
- ❌ Use production keys in development
- ❌ Use same database for dev and prod
- ❌ Commit `.env.example` with real values

---

## Example: Complete Local Setup

```bash
# 1. Navigate to project
cd /workspaces/dd-temp-arztbrief

# 2. Check .env file exists
ls -la .env

# 3. (Optional) Edit .env if you want to connect real services
nano .env

# 4. Start containers
docker-compose up -d --build

# 5. Check all services healthy
docker-compose ps

# 6. Test backend health
curl http://localhost:8080/api/health

# 7. View logs
docker-compose logs -f backend
```

---

## Example: Production Deployment

```bash
# 1. Set GitHub Secrets (via GitHub UI)
# - APP_SECRET_1 = https://api.openai.com/v1/chat/completions
# - APP_API_KEY = sk-...
# - APP_SECRET_2 = gpt-4

# 2. Commit and push
git add .
git commit -m "feat: configure production environment"
git push

# 3. GitHub Actions automatically:
# - Builds Docker images
# - Injects APP_* secrets as environment variables
# - Deploys to ECS

# 4. Access production
# https://dd-temp-arztbrief.vibe.intranet.cnb
```

---

## Reference: Complete .env Template

See `.env.example` for a complete, documented template with all available variables.

```bash
# Copy example to create your .env
cp .env.example .env

# Edit with your values
nano .env
```

---

## Summary

| Environment | Configuration Method | File Location |
|-------------|---------------------|---------------|
| **Local Development** | `.env` file | `/workspaces/dd-temp-arztbrief/.env` |
| **Production (ECS)** | GitHub Secrets | Repository Settings → Secrets |

**Quick Reference**:
- ✅ `.env` file already exists with defaults
- ✅ Works out of the box for local development
- ✅ Edit `.env` to connect real services
- ✅ Use GitHub Secrets for production
- ✅ Never commit `.env` to git

---

**Last Updated**: 2026-07-18  
**Related Docs**: 
- [Deployment Checklist](DEPLOYMENT_CHECKLIST.md)
- [Development Complete](DEVELOPMENT_COMPLETE.md)
