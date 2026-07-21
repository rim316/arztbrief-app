# Bug Fix: Browser Authentication Popup

## Issue

When entering letter preview or edit mode, the browser displayed a native HTTP Basic Authentication popup asking for credentials, even though the user had already logged in via the custom login form.

## Root Cause

The issue was caused by the `WWW-Authenticate: Basic` header being sent in 401 responses:

1. **Backend** (`auth.py`):
   - `HTTPBasic()` security scheme automatically sends `WWW-Authenticate: Basic` header
   - When endpoints return 401 Unauthorized, the browser sees this header
   - Browser triggers native auth popup (standard HTTP Basic Auth behavior)

2. **Flow**:
   ```
   User logs in via form
   → Frontend stores credentials
   → User navigates to letter editor
   → LetterEditor loads letter data
   → If session expired or credentials missing:
     → Backend returns 401 with WWW-Authenticate header
     → Browser shows native auth popup ⚠️
   ```

## Solution

### 1. Prevent Browser Popup

Changed `HTTPBasic()` to use `auto_error=False`:

**Before**:
```python
# HTTP Basic Auth
security = HTTPBasic()
```

**After**:
```python
# HTTP Basic Auth (with auto_error=False to prevent browser popup)
security = HTTPBasic(auto_error=False)
```

### 2. Remove WWW-Authenticate Header

Updated all 401 responses to NOT include `WWW-Authenticate` header:

**Before**:
```python
raise HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Invalid username or password",
    headers={"WWW-Authenticate": "Basic"},  # ❌ Triggers popup
)
```

**After**:
```python
raise HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Invalid username or password",
    # No WWW-Authenticate header - prevents browser popup ✅
)
```

### 3. Files Modified

1. **`backend/auth.py`**:
   - Changed `HTTPBasic()` to `HTTPBasic(auto_error=False)`
   - Removed `WWW-Authenticate` header from `get_current_user()`
   - Added null check for credentials

2. **`backend/routers/auth.py`**:
   - Removed `WWW-Authenticate` header from `/login` endpoint

## How It Works Now

### Correct Flow

```
1. User enters credentials in custom login form
2. Frontend sends POST /api/auth/login with JSON body
3. Backend validates credentials (no WWW-Authenticate header)
4. If valid: returns user data
5. Frontend stores credentials and sets Authorization header
6. All subsequent requests include: Authorization: Basic <base64>
7. If 401 occurs: Frontend redirects to login page (no popup)
```

### Key Changes

| Before | After |
|--------|-------|
| 401 → Browser popup | 401 → Frontend handles error |
| `WWW-Authenticate` header sent | No `WWW-Authenticate` header |
| `HTTPBasic()` auto error | `HTTPBasic(auto_error=False)` |

## Testing

### Test Case 1: Login with Valid Credentials
```bash
curl -X POST http://localhost:8080/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "dr.kardio", "password": "demo123"}'

# Expected: 200 OK with user data (no WWW-Authenticate header)
```

### Test Case 2: Login with Invalid Credentials
```bash
curl -X POST http://localhost:8080/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "wrong", "password": "wrong"}'

# Expected: 401 Unauthorized (no WWW-Authenticate header)
```

### Test Case 3: Access Protected Endpoint Without Auth
```bash
curl http://localhost:8080/api/letters

# Expected: 401 Unauthorized (no WWW-Authenticate header)
# Browser: No popup, frontend handles error
```

### Test Case 4: Access Protected Endpoint With Auth
```bash
curl -u "dr.kardio:demo123" http://localhost:8080/api/letters

# Expected: 200 OK with letter list
```

## Verification

After rebuild:

```bash
# 1. Rebuild backend
docker-compose up -d --build backend

# 2. Test in browser
# - Login via form ✅
# - Navigate to letter editor ✅
# - No browser popup ✅
# - If session expires, frontend redirects to login ✅
```

## Impact

### Fixed
- ✅ No more browser authentication popups
- ✅ Clean user experience with custom login form
- ✅ Frontend properly handles 401 errors
- ✅ Session expiry redirects to login page

### No Breaking Changes
- ✅ HTTP Basic Auth still works
- ✅ API endpoints unchanged
- ✅ Frontend code unchanged
- ✅ All tests still pass

## Related Files

- `backend/auth.py` - Authentication utilities
- `backend/routers/auth.py` - Login endpoint
- `frontend/src/services/api.js` - API client with auth headers
- `frontend/src/services/authService.js` - Login service

## Standards Compliance

This fix aligns with modern SPA authentication patterns:

1. **Custom Login Form**: User-friendly, branded experience
2. **No Browser Popups**: Clean UX without browser-native dialogs
3. **Stateless Auth**: HTTP Basic Auth for simplicity (MVP)
4. **Error Handling**: Frontend controls redirect to login

## Future Improvements

For production, consider migrating to JWT:

```python
# Instead of HTTP Basic Auth
from fastapi.security import HTTPBearer

security = HTTPBearer(auto_error=False)

def get_current_user(
    token: str = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    # Validate JWT token
    # Return user from token payload
```

This would provide:
- Token expiration
- Refresh tokens
- Stateless sessions
- Better security for production

---

**Fixed**: 2026-07-18  
**Status**: ✅ Resolved  
**Breaking Changes**: None
