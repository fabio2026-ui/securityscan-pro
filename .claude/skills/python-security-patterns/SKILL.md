---
name: python-security-patterns
description: Use when writing or reviewing Python code for SecurityScan Pro. Ensures secure, maintainable FastAPI code.
origin: ECC-adapted
---

# Python Security Patterns Skill

## When to Use

- Writing new API endpoints
- Reviewing Python code
- Refactoring existing code
- Adding new features
- Fixing security issues

## Code Standards

### File Organization

```
project/
├── main.py              # FastAPI app entry point (< 200 lines)
├── config.py            # Configuration (pydantic-settings)
├── models.py            # Database models
├── schemas.py           # Pydantic schemas
├── routers/
│   ├── __init__.py
│   ├── scans.py         # Scan endpoints
│   ├── users.py         # User endpoints
│   └── payments.py      # Payment endpoints
├── services/
│   ├── __init__.py
│   ├── scanner.py       # Scan logic
│   └── report.py        # Report generation
├── utils/
│   ├── __init__.py
│   ├── security.py      # Security utilities
│   └── validation.py    # Input validation
└── tests/
    ├── test_scans.py
    └── test_users.py
```

### Import Order

```python
# 1. Standard library
import os
import json
from datetime import datetime
from typing import Optional

# 2. Third-party
from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from sqlalchemy import create_engine

# 3. Local
from config import settings
from models import User
from utils.security import validate_token
```

## Security Patterns

### Input Validation

```python
from pydantic import BaseModel, Field, validator
from typing import Optional
import re

class ScanRequest(BaseModel):
    repo_url: str = Field(..., description="GitHub repository URL")
    email: Optional[str] = Field(None, description="Notification email")
    
    @validator('repo_url')
    def validate_repo_url(cls, v):
        # Whitelist approach
        allowed_hosts = ['github.com', 'gitlab.com', 'bitbucket.org']
        if not any(host in v for host in allowed_hosts):
            raise ValueError('Only GitHub, GitLab, Bitbucket URLs allowed')
        
        # Prevent command injection
        if ';' in v or '|' in v or '`' in v:
            raise ValueError('Invalid characters in URL')
        
        return v
    
    @validator('email')
    def validate_email(cls, v):
        if v and not re.match(r'^[^@]+@[^@]+\.[^@]+$', v):
            raise ValueError('Invalid email format')
        return v
```

### API Endpoint Security

```python
from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt

app = FastAPI()
security = HTTPBearer()

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.JWT_SECRET,
            algorithms=['HS256']
        )
        return payload
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

@app.post("/api/scans")
async def create_scan(
    request: ScanRequest,
    user: dict = Depends(verify_token)
):
    # User is authenticated
    scan = await create_scan_for_user(user['id'], request)
    return scan
```

### Database Security

```python
from sqlalchemy import text

# BAD: SQL Injection vulnerability
def get_user_bad(user_id: str):
    query = f"SELECT * FROM users WHERE id = '{user_id}'"
    return db.execute(query)

# GOOD: Parameterized query
def get_user_good(user_id: str):
    query = text("SELECT * FROM users WHERE id = :user_id")
    return db.execute(query, {"user_id": user_id})

# GOOD: ORM approach
def get_user_orm(user_id: str):
    return db.query(User).filter(User.id == user_id).first()
```

### File Operations

```python
import os
from pathlib import Path

# BAD: Path traversal vulnerability
def save_report_bad(scan_id: str, content: str):
    path = f"/tmp/reports/{scan_id}.html"
    with open(path, 'w') as f:
        f.write(content)

# GOOD: Sanitized path
def save_report_good(scan_id: str, content: str):
    # Validate scan_id format
    if not re.match(r'^[a-zA-Z0-9_-]+$', scan_id):
        raise ValueError('Invalid scan ID')
    
    # Use safe path joining
    reports_dir = Path("/tmp/reports")
    path = reports_dir / f"{scan_id}.html"
    
    # Ensure path is within allowed directory
    if not str(path.resolve()).startswith(str(reports_dir.resolve())):
        raise ValueError('Path traversal detected')
    
    path.write_text(content)
```

### Command Execution

```python
import subprocess
from typing import List

# BAD: Command injection
def scan_repo_bad(repo_url: str):
    cmd = f"git clone {repo_url} /tmp/repo"
    subprocess.run(cmd, shell=True)

# GOOD: Safe command execution
def scan_repo_good(repo_url: str) -> subprocess.CompletedProcess:
    # Validate URL
    if not repo_url.startswith(('https://', 'git@')):
        raise ValueError('Invalid repository URL')
    
    # Use list instead of string (no shell=True)
    cmd = ['git', 'clone', '--depth', '1', repo_url, '/tmp/repo']
    
    # Set timeouts and environment
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=300,  # 5 minute timeout
        env={**os.environ, 'GIT_TERMINAL_PROMPT': '0'}
    )
    
    if result.returncode != 0:
        raise RuntimeError(f"Git clone failed: {result.stderr}")
    
    return result
```

### Error Handling

```python
from fastapi import HTTPException
import logging

logger = logging.getLogger(__name__)

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    # Log full error details
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    
    # Return generic error to client
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal error occurred"}
    )

@app.post("/api/scans")
async def create_scan(request: ScanRequest):
    try:
        scan = await scanner.create_scan(request)
        return scan
    except ValueError as e:
        # Client error - safe to expose details
        raise HTTPException(status_code=400, detail=str(e))
    except RuntimeError as e:
        # Server error - log details, expose generic message
        logger.error(f"Scan creation failed: {e}")
        raise HTTPException(status_code=500, detail="Failed to create scan")
```

### Secrets Management

```python
from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    # Define required secrets with no defaults
    STRIPE_SECRET_KEY: str
    JWT_SECRET: str
    DATABASE_URL: str
    
    # Optional with defaults
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

@lru_cache()
def get_settings():
    return Settings()

# Usage
settings = get_settings()
```

## Testing Patterns

### Unit Test Structure

```python
import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_create_scan_success():
    response = client.post("/api/scans", json={
        "repo_url": "https://github.com/example/repo"
    })
    assert response.status_code == 200
    assert "scan_id" in response.json()

def test_create_scan_invalid_url():
    response = client.post("/api/scans", json={
        "repo_url": "not-a-valid-url"
    })
    assert response.status_code == 422

def test_create_scan_command_injection():
    response = client.post("/api/scans", json={
        "repo_url": "https://github.com/example/repo; rm -rf /"
    })
    assert response.status_code == 422
```

### Security Test Examples

```python
def test_sql_injection_protection():
    """Verify parameterized queries prevent SQL injection"""
    malicious_input = "'; DROP TABLE users; --"
    
    # Should not raise exception, should return None (no user found)
    result = get_user_good(malicious_input)
    assert result is None
    
    # Verify table still exists
    assert db.execute("SELECT COUNT(*) FROM users").scalar() >= 0

def test_path_traversal_protection():
    """Verify path sanitization prevents directory traversal"""
    malicious_scan_id = "../../../etc/passwd"
    
    with pytest.raises(ValueError, match="Path traversal"):
        save_report_good(malicious_scan_id, "content")
```

## Code Review Checklist

- [ ] All inputs validated (Pydantic models)
- [ ] No SQL string concatenation
- [ ] No shell=True in subprocess
- [ ] All paths sanitized
- [ ] Secrets in environment variables
- [ ] Proper error handling (no info leakage)
- [ ] Authentication on all sensitive endpoints
- [ ] Type hints on all functions
- [ ] Tests for security scenarios
- [ ] No debug code (print statements, pdb)

## Anti-Patterns to Avoid

```python
# ❌ Don't use eval
result = eval(user_input)

# ❌ Don't use exec
exec(user_code)

# ❌ Don't use pickle on untrusted data
data = pickle.loads(untrusted_bytes)

# ❌ Don't disable SSL verification
requests.get(url, verify=False)

# ❌ Don't use md5 for passwords
hash = hashlib.md5(password).hexdigest()

# ❌ Don't expose stack traces in production
@app.exception_handler(Exception)
async def handler(request, exc):
    return {"error": str(exc), "traceback": traceback.format_exc()}  # BAD!
```