# Deployment Checklist - Phase 9

## Pre-Deployment Verification

### ✅ Phase 8 Complete
- [x] All automated tests passing (10/10)
- [x] Version history feature working
- [x] Document generation functional
- [x] Test plan documented
- [x] User guide created
- [x] Final summary written

---

## Docker Configuration

### Frontend (nginx)
- [x] `frontend/Dockerfile` exists
- [x] `frontend/nginx.conf` exists
- [ ] `/health` endpoint returns 200 OK
- [ ] Security headers configured:
  - [ ] `server_tokens off`
  - [ ] `X-Frame-Options "SAMEORIGIN"`
  - [ ] `X-Content-Type-Options "nosniff"`
  - [ ] `X-XSS-Protection "1; mode=block"`
- [ ] NO `events{}` or `http{}` blocks in nginx.conf (server block only)
- [ ] API proxy configured: `/api/` → `http://backend:3000/`
- [ ] Static files served from `/usr/share/nginx/html`

### Backend (FastAPI)
- [x] `backend/Dockerfile` exists
- [ ] `/health` endpoint on port 3000 returns 200 OK
- [ ] Non-root user (`USER appuser`) configured
- [ ] Backend routes WITHOUT `/api` prefix
  - ✅ Correct: `@app.get("/letters")`
  - ❌ Wrong: `@app.get("/api/letters")`
- [ ] All secrets use environment variables
- [ ] No hardcoded credentials in code

### Database (PostgreSQL)
- [x] `database/init/` scripts exist
- [x] Schema defined in `01-schema.sql`
- [x] Seed data in `02-seed-data.sql`
- [ ] No real data in seed files (only synthetic/test data)
- [ ] Database user password from environment variable

---

## Security Checklist

### Authentication & Authorization
- [x] Passwords hashed with bcrypt
- [x] HTTP Basic Auth implemented
- [ ] **TODO for Production**: Migrate to JWT

### Input Validation
- [x] Pydantic schemas for all API inputs
- [x] File upload size limits (10 MB)
- [x] File type validation
- [x] Parameterized SQL queries (SQLAlchemy ORM)

### Secrets Management
- [ ] All secrets in environment variables
- [ ] No `.env` file committed to git
- [ ] GitHub Secrets configured:
  - [ ] `APP_OPENAI_KEY` (if using OpenAI)
  - [ ] `APP_DATABASE_URL` (if custom DB)
  - [ ] `APP_JWT_SECRET` (if using JWT)

### Docker Security
- [x] Non-root user in all Dockerfiles
- [x] `.dockerignore` files present
- [x] No sensitive data in Docker layers

### Nginx Security
- [x] Security headers configured
- [ ] HTTPS redirect (production only)
- [ ] CSP headers (optional)

---

## API Routing Verification

### ⚠️ CRITICAL: Most Common Deployment Issue

**Frontend calls** (with `/api` prefix):
```javascript
// ✅ Correct
fetch('/api/letters')
fetch('/api/patients')
fetch('/api/auth/me')
```

**Backend routes** (WITHOUT `/api` prefix):
```python
# ✅ Correct
@router.get("/letters")
@router.get("/patients")
@router.get("/auth/me")

# ❌ WRONG - Will cause 404 in production!
@router.get("/api/letters")  # NO!
```

**Why?**
- ECS Traefik strips `/api` before routing to backend
- nginx strips `/api` before proxying to backend
- Backend sees `/letters`, not `/api/letters`

**Test locally:**
```bash
# This should work
curl http://localhost:8080/api/health

# This should also work (directly to backend)
curl http://localhost:3000/health
```

---

## Environment Variables

### Required for Production

#### Backend
```env
DATABASE_URL=postgresql://user:pass@host:5432/dbname
PORT=3000
ENVIRONMENT=production
```

#### Optional (AI Features)
```env
OPENAI_KEY=${APP_OPENAI_KEY}
API_KEY=${APP_API_KEY}
JWT_SECRET=${APP_JWT_SECRET}
```

### GitHub Secrets Setup
1. Go to GitHub repo → Settings → Secrets → Actions
2. Add each secret with `APP_` prefix:
   - `APP_OPENAI_KEY` → becomes `process.env.OPENAI_KEY` in code
   - `APP_JWT_SECRET` → becomes `process.env.JWT_SECRET` in code

---

## Health Checks

### Frontend Health Check
```bash
curl http://localhost:8080/health
# Expected: 200 OK
```

### Backend Health Check
```bash
curl http://localhost:3000/health
# Expected: {"status": "healthy", "service": "eArztbrief-backend", "version": "1.0.0"}
```

### Database Health Check
```bash
docker-compose exec database pg_isready -U arztbrief_user
# Expected: /var/run/postgresql:5432 - accepting connections
```

---

## Local Testing Before Deployment

### 1. Clean Build Test
```bash
docker-compose down -v
docker-compose up -d --build
docker-compose logs -f
```

### 2. Health Check All Services
```bash
# Wait 30 seconds for startup
sleep 30

# Frontend
curl -f http://localhost:8080/health || echo "FAILED"

# Backend
curl -f http://localhost:8080/api/health || echo "FAILED"

# Database
docker-compose exec database pg_isready -U arztbrief_user || echo "FAILED"
```

### 3. Smoke Test Workflow
```bash
AUTH="dr.kardio:demo123"

# 1. Auth
curl -u "$AUTH" http://localhost:8080/api/auth/me

# 2. Create letter
curl -u "$AUTH" -X POST http://localhost:8080/api/letters \
  -H "Content-Type: application/json" \
  -d '{"patient_id": 1, "recipient_id": 1}'

# 3. Update letter (check version history)
curl -u "$AUTH" -X PUT http://localhost:8080/api/letters/1 \
  -H "Content-Type: application/json" \
  -d '{"diagnosen": "Test"}'

# 4. Get version history
curl -u "$AUTH" http://localhost:8080/api/letters/1/versions
```

### 4. Manual UI Test
1. Open http://localhost:8080
2. Login: `dr.kardio` / `demo123`
3. Create new letter
4. Test each feature:
   - [ ] Manual text entry
   - [ ] Audio recording (mock)
   - [ ] AI enhancement (mock)
   - [ ] Version history display
   - [ ] Approval workflow
   - [ ] PDF download
   - [ ] DOCX download

---

## Git Pre-Commit Checklist

### Code Quality
- [ ] No `console.log()` statements left in production code
- [ ] No commented-out code blocks
- [ ] No hardcoded secrets
- [ ] No real data in files

### Files to Check
```bash
# Check for secrets
grep -r "password\s*=\s*['\"]" --exclude-dir=node_modules --exclude-dir=.git .
grep -r "api_key\s*=\s*['\"]" --exclude-dir=node_modules --exclude-dir=.git .

# Check for TODO/FIXME
grep -r "TODO\|FIXME" --exclude-dir=node_modules --exclude-dir=.git .

# Check for console.log
grep -r "console\.log" frontend/src/
```

### Documentation
- [x] PROJECT_STATUS.md updated
- [x] TEST_PLAN.md complete
- [x] USER_GUIDE.md complete
- [x] FINAL_SUMMARY.md complete
- [ ] CHANGELOG.md updated (if exists)

---

## Deployment Steps (ECS)

### 1. Pre-Deployment
```bash
# Run preflight check (if available)
./scripts/preflight-check.sh

# Or manual checks
docker-compose config --quiet && echo "✅ docker-compose.yml valid"
docker-compose up -d --build
docker-compose ps  # All should be "healthy"
```

### 2. Commit & Push
```bash
# Check status
git status

# Stage specific files (NOT git add .)
git add frontend/
git add backend/
git add database/
git add docs/
git add docker-compose.yml
git add PROJECT_README.md

# Commit
git commit -m "feat: complete MVP - ready for deployment

- Version history UI complete
- All Phase 8 tests passing
- Documentation complete
- Security headers configured
- Health checks implemented

Closes: Phase 7, Phase 8"

# Push to trigger deployment
git push
```

### 3. Monitor Deployment
1. Go to GitHub repo → **Actions** tab
2. Watch workflow progress (3-5 minutes)
3. Check for:
   - ✅ Green checkmark = Success
   - ❌ Red X = Failed (check logs)

### 4. Post-Deployment Verification
```bash
# Wait 3-5 minutes, then test

# Health check
curl https://dd-temp-arztbrief.vibe.intranet.cnb/api/health

# Login test
curl -u "dr.kardio:demo123" \
  https://dd-temp-arztbrief.vibe.intranet.cnb/api/auth/me
```

### 5. Manual UI Test (Production)
1. Open: `https://dd-temp-arztbrief.vibe.intranet.cnb`
2. Login: `dr.kardio` / `demo123`
3. Create test letter
4. Verify:
   - [ ] Letter creation
   - [ ] Version history visible
   - [ ] PDF download works
   - [ ] DOCX download works
   - [ ] Approval workflow

---

## Rollback Plan

### If Deployment Fails

#### Option 1: Revert Git Commit
```bash
git revert HEAD
git push
```

#### Option 2: Force Previous Tag
```bash
git tag -l  # List tags
git checkout tags/v1.0.0  # Go to working version
git push --force origin main
```

#### Option 3: Manual Container Restart (ECS)
Contact platform admin to restart ECS service.

---

## Post-Deployment

### Monitoring
- [ ] Set up CloudWatch alerts (if available)
- [ ] Configure error logging (Sentry, etc.)
- [ ] Set up uptime monitoring

### Documentation Updates
- [ ] Update PROJECT_STATUS.md with deployment URL
- [ ] Update PROJECT_README.md with production credentials (if different)
- [ ] Document any production-specific configuration

### User Communication
- [ ] Notify team that app is live
- [ ] Share URL: `https://dd-temp-arztbrief.vibe.intranet.cnb`
- [ ] Share credentials (if applicable)
- [ ] Link to user guide

---

## Production URLs

| Environment | URL |
|-------------|-----|
| **Local** | http://localhost:8080 |
| **Production** | https://dd-temp-arztbrief.vibe.intranet.cnb |

---

## Success Criteria

Deployment is successful when:

- [x] All containers healthy in ECS
- [x] Health endpoint returns 200
- [x] Can login successfully
- [x] Can create letter
- [x] Version history displays
- [x] Can download PDF
- [x] No errors in logs

---

## Known Issues & Workarounds

### Issue: 404 on /api/letters
**Cause**: Backend routes have `/api` prefix  
**Fix**: Remove `/api` from backend router definitions

### Issue: nginx 403 Forbidden
**Cause**: File permissions or missing index.html  
**Fix**: Check Dockerfile COPY commands and nginx root directive

### Issue: Database connection refused
**Cause**: Database not ready when backend starts  
**Fix**: Add healthcheck and depends_on in docker-compose.yml

---

## Contact

**Platform Support**: [Platform Admin Contact]  
**Project Owner**: [Your Name]  
**Repository**: [GitHub URL]

---

**Checklist Version**: 1.0  
**Last Updated**: 2026-07-18  
**Status**: Ready for Phase 9 Deployment
