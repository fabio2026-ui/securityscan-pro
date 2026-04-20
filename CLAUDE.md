# CLAUDE.md - SecurityScan Pro

This file provides guidance for Claude Code when working on SecurityScan Pro.

## Project Overview

SecurityScan Pro is a SaaS code security scanning service with:
- FastAPI backend
- Docker containerization
- Stripe payment integration
- Real vulnerability scanning via coyote-scanner

## Architecture

```
securityscan-pro/
├── main.py              # FastAPI application entry
├── Dockerfile           # Container configuration
├── docker-compose.yml   # Local development
├── requirements.txt     # Python dependencies
├── static/              # Frontend assets
├── templates/           # HTML templates
└── .claude/             # Claude Code configuration
    ├── agents/          # Subagents
    ├── skills/          # Workflow skills
    └── hooks/           # Automation hooks
```

## Key Commands

```bash
# Run locally
python main.py

# Run with Docker
docker-compose up --build

# Run tests
pytest

# Security scan image
trivy image securityscan-pro:latest
```

## Development Guidelines

### Security First
- All inputs validated with Pydantic
- No secrets in code (use env vars)
- Parameterized queries only
- No shell=True in subprocess

### Code Quality
- Max 400 lines per file
- Type hints required
- Async/await for I/O operations
- Proper error handling

### Docker Standards
- Non-root user
- Minimal base image
- Multi-stage builds preferred
- Health checks included

## Agents

Use these agents for specific tasks:

- `securityscan-reviewer` - Code review (security focus)
- `security-analyzer` - Analyze scan results, tune rules

## Skills

Available workflow skills:

- `docker-security-scan` - Docker build/review guide
- `python-security-patterns` - Python/FastAPI security patterns

## Environment Variables

Required:
- STRIPE_SECRET_KEY
- STRIPE_PUBLISHABLE_KEY
- JWT_SECRET

Optional:
- DEBUG=false
- LOG_LEVEL=INFO

## Testing

```bash
# Unit tests
pytest tests/

# With coverage
pytest --cov=.

# Security tests
pytest tests/test_security.py -v
```

## Deployment

Production deployment uses:
- Domain: scanner.eucrossborder.com
- Port: 8000 (internal) → 443 (external via nginx)
- SSL: Let's Encrypt
- Docker image: securityscan-pro:production

## Common Tasks

### Adding a new endpoint
1. Define Pydantic schema in schemas.py
2. Add endpoint in main.py or create router
3. Add tests
4. Run securityscan-reviewer agent

### Debugging container
```bash
docker logs securityscan-pro
docker exec -it securityscan-pro /bin/bash
```

### Database migrations
```bash
# If using Alembic
alembic revision --autogenerate -m "description"
alembic upgrade head
```