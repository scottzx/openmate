# DevOps Engineer Tasks

## Project: OpenMate - Claude-Based Task Scheduler

**Total Estimated Time**: 15-20 hours
**Tech Stack**: Docker, systemd, PostgreSQL, Nginx, GitHub Actions

---

## Phase 1: Development Environment (Week 1)

### Task 1.1: Docker Development Environment
**Priority**: P1 (High)
**Estimated Time**: 3 hours
**Dependencies**: None

**Description**:
Create Docker Compose setup for local development.

**Files**:
- [Dockerfile](../Dockerfile)
- [docker-compose.yml](../docker-compose.yml)
- [.dockerignore](../.dockerignore)

**Requirements**:
```yaml
# docker-compose.yml
services:
  api:
    build: .
    ports: ["8000:8000"]
    volumes:
      - ./openmate:/app/openmate
      - ./config:/app/config
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/openmate

  db:
    image: postgres:16
    environment:
      - POSTGRES_DB=openmate
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=pass
    volumes:
      - postgres_data:/var/lib/postgresql/data

  frontend:
    build: ./web
    ports: ["5173:5173"]
    volumes:
      - ./web:/app
```

**Acceptance Criteria**:
- [ ] `docker-compose up` starts all services
- [ ] Hot-reload works for both frontend and backend
- [ ] Database persists across restarts
- [ ] Can exec into containers for debugging
- [ ] README has Docker setup instructions

---

### Task 1.2: Environment Configuration
**Priority**: P0 (Critical)
**Estimated Time**: 2 hours
**Dependencies**: None

**Description**:
Create environment variable templates and validation.

**Files**:
- [.env.example](../.env.example)
- [config/.mcp.json.example](../config/.mcp.json.example)

**Template Variables**:
```bash
# .env.example
# API Configuration
API_PORT=8000
API_HOST=0.0.0.0
API_WORKERS=4

# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/openmate
DATABASE_POOL_SIZE=20

# Claude
CLAUDE_MODEL=sonnet
CLAUDE_TIMEOUT=300

# Daemon
DAEMON_PID_FILE=openmate.pid
DAEMON_LOG_FILE=logs/openmate.log

# Frontend
VITE_API_URL=http://localhost:8000
```

**Acceptance Criteria**:
- [ ] `.env.example` has all required variables
- [ ] MCP config example provided
- [ ] Sensitive values have placeholders
- [ ] Documentation for each variable

---

## Phase 2: Production Deployment (Week 2)

### Task 2.1: Production Docker Build
**Priority**: P0
**Estimated Time**: 3 hours
**Dependencies**: Task 1.1

**Description**:
Create optimized production Docker images.

**File**: [Dockerfile.prod](../Dockerfile.prod)

**Optimizations**:
- Multi-stage build
- Minimal base image (python:3.11-slim)
- Separate frontend/backend builds
- Non-root user
- Static asset serving

**Acceptance Criteria**:
- [ ] Multi-stage build reduces image size
- [ ] Production image < 500MB
- [ ] Frontend builds to static files
- [ ] Backend runs with gunicorn
- [ ] Security scan passes (trivy)

---

### Task 2.2: systemd Service Files
**Priority**: P0
**Estimated Time**: 2 hours
**Dependencies**: None

**Description**:
Create systemd service for daemon and API.

**Files**:
- [deploy/openmate-daemon.service](../deploy/openmate-daemon.service)
- [deploy/openmate-api.service](../deploy/openmate-api.service)

**Daemon Service**:
```ini
[Unit]
Description=OpenMate Daemon
After=network.target postgresql.service

[Service]
Type=forking
User=openmate
Group=openmate
WorkingDirectory=/opt/openmate
ExecStart=/opt/openmate/.venv/bin/python -m openmate.daemon.process start
ExecStop=/opt/openmate/.venv/bin/python -m openmate.daemon.process stop
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Acceptance Criteria**:
- [ ] Services start on boot
- [ ] Services auto-restart on failure
- [ ] Logs go to journald
- [ ] PID file managed correctly
- [ ] Runs as non-root user

---

### Task 2.3: Nginx Reverse Proxy
**Priority**: P0
**Estimated Time**: 3 hours
**Dependencies**: Task 2.1

**Description**:
Configure Nginx as reverse proxy and static file server.

**File**: [deploy/nginx.conf](../deploy/nginx.conf)

**Configuration**:
```nginx
server {
    listen 80;
    server_name openmate.example.com;

    # Frontend static files
    location / {
        root /var/www/openmate;
        try_files $uri $uri/ /index.html;
    }

    # API proxy
    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    # WebSocket proxy
    location /ws/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

**Acceptance Criteria**:
- [ ] Frontend served at root
- [ ] API proxied correctly
- [ ] WebSocket connections work
- [ ] SSL/TLS configured (Let's Encrypt)
- [ ] HTTP redirects to HTTPS
- [ ] Gzip compression enabled

---

### Task 2.4: Database Setup & Migration
**Priority**: P0
**Estimated Time**: 2 hours
**Dependencies**: None

**Description**:
Setup PostgreSQL and migration strategy.

**Files**:
- [deploy/init-db.sql](../deploy/init-db.sql)
- [deploy/check-db.sh](../deploy/check-db.sh)

**Requirements**:
- PostgreSQL 16
- Database user creation
- Schema initialization
- Backup script

**Acceptance Criteria**:
- [ ] Database creates on first run
- [ ] User has limited privileges
- [ ] Automatic migration on deploy
- [ ] Daily backups scheduled
- [ ] Backup restoration tested

---

## Phase 3: CI/CD Pipeline (Week 3)

### Task 3.1: GitHub Actions Workflow
**Priority**: P0
**Estimated Time**: 4 hours
**Dependencies**: None

**Description**:
Create CI/CD pipeline for testing and deployment.

**File**: [.github/workflows/ci.yml](../.github/workflows/ci.yml)

**Stages**:
1. **Lint**:
   - Python: ruff, mypy
   - TypeScript: eslint, tsc

2. **Test**:
   - Backend: pytest
   - Frontend: vitest

3. **Build**:
   - Backend: Docker build
   - Frontend: npm run build

4. **Deploy**:
   - Deploy to staging on main
   - Deploy to prod on tag

**Acceptance Criteria**:
- [ ] Pipeline runs on push
- [ ] Lint fails on errors
- [ ] Tests required before deploy
- [ ] Docker images pushed to registry
- [ ] Automatic deployment to staging

---

### Task 3.2: Staging Environment
**Priority**: P1
**Estimated Time**: 2 hours
**Dependencies**: Task 2.3

**Description**:
Setup staging environment for testing.

**Requirements**:
- Separate from production
- Auto-deploy from main branch
- Test data seeding
- Public accessible (optional)

**Acceptance Criteria**:
- [ ] Staging URL available
- [ ] Deploys on merge to main
- [ ] Database resets weekly
- [ ] Monitoring configured

---

## Phase 4: Monitoring & Logging (Week 4)

### Task 4.1: Application Monitoring
**Priority**: P1
**Estimated Time**: 3 hours
**Dependencies**: Task 2.2

**Description**:
Setup monitoring and alerting.

**Tools**:
- Prometheus (metrics)
- Grafana (dashboards)
- Alertmanager (alerts)

**Metrics to Track**:
- Task execution count
- Task success rate
- Average execution duration
- Daemon uptime
- API response times

**Acceptance Criteria**:
- [ ] Prometheus scrapes metrics
- [ ] Grafana dashboards created
- [ ] Alerts configured for failures
- [ ] Uptime monitoring setup
- [ ] Performance baselines established

---

### Task 4.2: Log Aggregation
**Priority**: P1
**Estimated Time**: 2 hours
**Dependencies**: Task 2.2

**Description**:
Setup centralized logging.

**Options**:
- Loki + Grafana (self-hosted)
- CloudWatch (AWS)
- Logtail (betterstack)

**Requirements**:
- Collect all application logs
- Searchable interface
- Retention policy (30 days)
- Alert on errors

**Acceptance Criteria**:
- [ ] Logs shipped to aggregator
- [ ] Search works across logs
- [ ] Log levels filterable
- [ ] Alerts on error patterns
- [ ] Log rotation configured

---

### Task 4.3: Health Checks
**Priority**: P0
**Estimated Time**: 1 hour
**Dependencies**: Task 3.1

**Description**:
Implement health check endpoints.

**Endpoints**:
- `GET /health` - Basic health
- `GET /health/detailed` - Detailed status

**Checks**:
- Database connectivity
- Daemon running
- Disk space
- Claude CLI accessible

**Acceptance Criteria**:
- [ ] Health endpoint returns 200 if OK
- [ ] Detailed health shows component status
- [ ] Failing components return 503
- [ ] Health check integrated with load balancer

---

## Phase 5: Security & Backup (Week 5)

### Task 5.1: Security Hardening
**Priority**: P0
**Estimated Time**: 3 hours
**Dependencies**: Task 2.3

**Description**:
Implement security best practices.

**Checklist**:
- [ ] TLS/SSL enabled
- [ ] Strong cipher suites
- [ ] Firewall configured (ufw)
- [ ] Fail2ban for brute-force
- [ ] Regular security updates
- [ ] Secrets management (vault or env)
- [ ] API authentication (future)
- [ ] CORS configured correctly

**Acceptance Criteria**:
- [ ] SSL test passes (SSL Labs)
- [ ] Only necessary ports open
- [ ] Authenticated API endpoints
- [ ] Secrets not in code
- [ ] Security scan passes

---

### Task 5.2: Backup Strategy
**Priority**: P0
**Estimated Time**: 2 hours
**Dependencies**: Task 2.4

**Description**:
Implement automated backup and restore.

**What to Backup**:
- Database (daily)
- Configuration files
- Task definitions
- Execution history (optional)

**Backup Script**:
```bash
#!/bin/bash
# backup.sh
DATE=$(date +%Y%m%d)
pg_dump -U openmate openmate > /backups/db_$DATE.sql
tar czf /backups/config_$DATE.tar.gz config/
```

**Acceptance Criteria**:
- [ ] Daily backups automated
- [ ] Backups stored off-site
- [ ] Retention policy (30 days)
- [ ] Restore tested quarterly
- [ ] Backup monitoring (alerts on failure)

---

### Task 5.3: Disaster Recovery Plan
**Priority**: P1
**Estimated Time**: 2 hours
**Dependencies**: Task 5.2

**Description**:
Document and test disaster recovery procedures.

**Document**: [deploy/DISASTER_RECOVERY.md](../deploy/DISASTER_RECOVERY.md)

**Sections**:
1. Recovery procedures
2. RTO/RPO targets
3. Contact information
4. Step-by-step restore
5. Testing schedule

**Acceptance Criteria**:
- [ ] DR plan documented
- [ ] RTO < 4 hours
- [ ] RPO < 1 hour
- [ ] DR drill done semi-annually
- [ ] Key team members trained

---

## Phase 6: Documentation (Week 5)

### Task 6.1: Deployment Documentation
**Priority**: P0
**Estimated Time**: 2 hours
**Dependencies**: All deployment tasks

**Description**:
Write comprehensive deployment documentation.

**Document**: [deploy/README.md](../deploy/README.md)

**Sections**:
- Prerequisites
- Installation steps
- Configuration
- Starting services
- Verification
- Troubleshooting

**Acceptance Criteria**:
- [ ] Deployment steps documented
- [ ] Screenshots included
- [ ] Common issues documented
- [ ] Verification checklist included

---

### Task 6.2: Runbook
**Priority**: P1
**Estimated Time**: 2 hours
**Dependencies**: Task 4.1, Task 4.2

**Description**:
Create operational runbook.

**Document**: [deploy/RUNBOOK.md](../deploy/RUNBOOK.md)

**Sections**:
- Daily operations
- Incident response
- Common procedures
- Escalation matrix

**Acceptance Criteria**:
- [ ] Runbook covers all procedures
- [ ] Run commands included
- [ ] Troubleshooting steps clear
- [ ] Escalation paths defined

---

## Summary

### Critical Path
1. Task 1.2 → Task 2.1 → Task 2.2 → Task 2.3 → Task 3.1

### Infrastructure Components
- **Application**: FastAPI + React
- **Database**: PostgreSQL 16
- **Reverse Proxy**: Nginx
- **Process Manager**: systemd
- **Container**: Docker (optional)
- **Monitoring**: Prometheus + Grafana
- **CI/CD**: GitHub Actions

### Architecture Decisions
- **Production DB**: PostgreSQL over SQLite (better concurrency)
- **Process Manager**: systemd over Docker (simpler for single server)
- **Reverse Proxy**: Nginx (handles SSL, WebSockets)
- **Monitoring**: Prometheus (standard, integrations)

### Deployment Options

#### Option 1: Single Server (Small Scale)
- All components on one server
- PostgreSQL + API + Frontend
- Good for < 100 tasks/day

#### Option 2: Distributed (Medium Scale)
- Separate DB server
- API server (multiple instances)
- Load balancer
- Good for 100-1000 tasks/day

#### Option 3: Cloud-Native (Large Scale)
- Managed database (RDS)
- Container orchestration (Kubernetes)
- Auto-scaling
- Good for > 1000 tasks/day

---

## Next Steps

1. **Immediate**: Task 1.2 (Environment Config)
2. **Week 1**: Task 1.1 (Docker Dev) + Task 1.2
3. **Week 2**: Task 2.1-2.4 (Production Setup)
4. **Week 3**: Task 3.1-3.2 (CI/CD)
5. **Week 4**: Task 4.1-4.3 (Monitoring)
6. **Week 5**: Task 5.1-6.2 (Security & Docs)

### Checklist for Go-Live
- [ ] All services running in production
- [ ] SSL certificate valid
- [ ] Backups automated
- [ ] Monitoring configured
- [ ] Alerts setup
- [ ] Documentation complete
- [ ] Team trained
- [ ] Rollback plan tested
