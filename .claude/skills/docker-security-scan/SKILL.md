---
name: docker-security-scan
description: Use when building, reviewing, or troubleshooting Docker containers for SecurityScan Pro. Ensures secure, optimized container builds.
origin: ECC-adapted
---

# Docker Security Scan Skill

## When to Use

- Building new Docker images
- Reviewing Dockerfile changes
- Troubleshooting container issues
- Optimizing image size
- Security hardening

## Security Checklist

### Dockerfile

#### ✅ DO
```dockerfile
# Use minimal base image
FROM python:3.11-slim

# Create non-root user
RUN groupadd -r appuser && useradd -r -g appuser appuser

# Set working directory
WORKDIR /app

# Copy requirements first (better caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Change ownership to non-root
RUN chown -R appuser:appuser /app

# Switch to non-root user
USER appuser

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1

# Run application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### ❌ DON'T
```dockerfile
# Don't use latest tag
FROM python:latest

# Don't run as root
# (no USER directive)

# Don't copy everything at once
COPY . .  # Bad for layer caching

# Don't install without version pinning
RUN pip install flask requests

# Don't expose unnecessary ports
EXPOSE 22  # SSH not needed

# Don't include secrets
ENV API_KEY=hardcoded_secret
```

### .dockerignore

```
# Git
.git
.gitignore

# Python
__pycache__
*.pyc
*.pyo
*.pyd
.Python
*.egg-info
.pytest_cache
.coverage

# Virtual environments
venv/
env/
ENV/

# IDE
.vscode/
.idea/
*.swp
*.swo

# Environment files (CRITICAL)
.env
.env.local
.env.*.local

# Documentation
*.md
docs/

# Tests (if not needed in production)
tests/
test_*.py
*_test.py

# Local development
docker-compose.override.yml

# Secrets (CRITICAL)
*.pem
*.key
secrets/
```

## Multi-Stage Build Pattern

```dockerfile
# Stage 1: Build dependencies
FROM python:3.11-slim AS builder

WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends gcc

COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# Stage 2: Runtime image
FROM python:3.11-slim

# Copy only installed packages from builder
COPY --from=builder /root/.local /home/appuser/.local

# Create non-root user
RUN groupadd -r appuser && useradd -r -g appuser appuser

WORKDIR /app
COPY --chown=appuser:appuser . .

# Make sure scripts are in PATH
ENV PATH=/home/appuser/.local/bin:$PATH

USER appuser
EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## Image Optimization

### Check Image Size
```bash
docker images | grep securityscan-pro
```

### Analyze Layers
```bash
docker history securityscan-pro:latest
```

### Common Optimizations
1. **Order matters**: Put least-frequently-changing layers first
2. **Combine RUNs**: Reduce layer count
3. **Clean up**: Remove apt cache, temporary files
4. **Use .dockerignore**: Exclude unnecessary files

## Security Scanning

### Trivy (Recommended)
```bash
# Install trivy
# Scan image
trivy image securityscan-pro:latest

# Scan for specific severities
trivy image --severity HIGH,CRITICAL securityscan-pro:latest
```

### Docker Scout
```bash
docker scout cves securityscan-pro:latest
```

## Troubleshooting

### Container Won't Start
```bash
# Check logs
docker logs <container-id>

# Check exit code
docker inspect <container-id> --format='{{.State.ExitCode}}'

# Debug by overriding entrypoint
docker run --rm -it --entrypoint /bin/bash securityscan-pro:latest
```

### Permission Denied
```bash
# Check user in container
docker run --rm securityscan-pro:latest id

# Check file ownership
docker run --rm securityscan-pro:latest ls -la /app
```

### Port Already in Use
```bash
# Find process using port
sudo lsof -i :8000

# Kill or use different port
docker run -p 8001:8000 securityscan-pro:latest
```

## Production Deployment

```bash
# Build with no cache (clean build)
docker build --no-cache -t securityscan-pro:$(git rev-parse --short HEAD) .

# Tag for registry
docker tag securityscan-pro:latest registry.example.com/securityscan-pro:latest

# Push
docker push registry.example.com/securityscan-pro:latest

# Deploy
docker-compose -f docker-compose.prod.yml up -d
```

## Pre-Deployment Checklist

- [ ] Image builds without errors
- [ ] Container runs and passes health check
- [ ] No hardcoded secrets in image
- [ ] Running as non-root user
- [ ] Only necessary ports exposed
- [ ] Image size < 500MB (target: < 200MB)
- [ ] Security scan passes (no CRITICAL/HIGH)
- [ ] .dockerignore excludes .env and secrets