# Deployment Guide (Linux VPS)

This guide prepares Gold Sentinel AI System for production deployment on a Linux VPS with PostgreSQL, containerized Python services, and MT5 terminal integration.

## 1) Deployment Topology

- Linux VPS:
  - `api` (FastAPI Python service)
  - `postgres` (PostgreSQL)
  - `gateway` (Nginx + React dashboard static build)
  - `pgbackup` (scheduled DB backups)
  - `prometheus`, `grafana`, `node-exporter`, `cadvisor` (monitoring)
- Windows MT5 Host (separate machine):
  - MetaTrader 5 terminal
  - Python execution process using `mt5_connector/`

Important:
- Native MT5 Python package generally requires Windows/MT5 runtime.
- Linux VPS hosts the core API and data services.
- MT5 execution should run on a Windows node connected to the VPS API over private network/VPN.

## 2) Files Added for Production

- `docker-compose.prod.yml`
- `.env.production.example`
- `dashboard/Dockerfile`
- `config/nginx/default.conf`
- `config/monitoring/prometheus.yml`
- `scripts/backup_postgres.sh`
- `scripts/restore_postgres.sh`
- `scripts/healthcheck_services.sh`

## 3) VPS Prerequisites

- Ubuntu 22.04+ or Debian 12+
- Docker Engine + Compose plugin
- Firewall open ports:
  - `80/tcp` (dashboard + API gateway)
  - `3000/tcp` (Grafana, optional, restrict by IP/VPN)
- Minimum recommendation:
  - 2 vCPU, 4 GB RAM, 50 GB SSD

## 4) Configure Production Environment

```bash
cp .env.production.example .env.production
```

Update at minimum:
- `POSTGRES_PASSWORD`
- `DATABASE_URL`
- `API_KEY`
- `GRAFANA_ADMIN_PASSWORD`
- `GRAFANA_ROOT_URL`

## 5) Build and Start Production Stack

```bash
docker compose -f docker-compose.prod.yml --env-file .env.production up -d --build
```

Check status:

```bash
docker compose -f docker-compose.prod.yml ps
```

Check API health through gateway:

```bash
curl -fsS http://<VPS_IP>/api/v1/health
```

## 6) Database Migrations in Production

Run once per release (or after schema changes):

```bash
docker compose -f docker-compose.prod.yml --env-file .env.production exec api alembic upgrade head
```

## 7) Backup Strategy

`pgbackup` service runs `scripts/backup_postgres.sh` continuously at interval:
- Controlled by `BACKUP_INTERVAL_SECONDS` (default every 6 hours).
- Retention controlled by `BACKUP_RETENTION_DAYS` (default 14 days).
- Backups stored in local `./backups` on VPS host.

Manual backup:

```bash
docker compose -f docker-compose.prod.yml --env-file .env.production exec pgbackup /scripts/backup_postgres.sh
```

Restore example:

```bash
docker compose -f docker-compose.prod.yml --env-file .env.production exec pgbackup /scripts/restore_postgres.sh /backups/gsai_YYYYMMDDTHHMMSSZ.sql.gz
```

## 8) Monitoring

Included services:
- Prometheus (`:9090` internal)
- Grafana (`:3000` external)
- Node Exporter (host metrics)
- cAdvisor (container metrics)

Initial Grafana login:
- User: `GRAFANA_ADMIN_USER`
- Password: `GRAFANA_ADMIN_PASSWORD`

Operational health check script:

```bash
chmod +x scripts/healthcheck_services.sh
POSTGRES_USER=gsai POSTGRES_DB=gsai ./scripts/healthcheck_services.sh
```

## 9) MT5 Terminal Integration (Windows)

Recommended pattern:
- Run MT5 terminal + Python runtime on a Windows host.
- Keep API on Linux VPS.
- Configure secure network path (WireGuard/OpenVPN or private subnet).
- Use API endpoint `/api/v1/signal` to persist/track signals.
- Execute MT5 orders on Windows using `mt5_connector`.

Security recommendations:
- Restrict Windows host ingress by IP.
- Use strong API key and TLS termination in front of gateway.
- Rotate API keys periodically.

## 10) Rollback Plan

1. Keep previous image tags in registry (or keep prior local images).
2. Stop current stack:

```bash
docker compose -f docker-compose.prod.yml --env-file .env.production down
```

3. Restore previous image tags and restart.
4. If data rollback needed, restore latest backup via `restore_postgres.sh`.

## 11) Hardening Checklist

- [ ] `API_AUTH_REQUIRED=true`
- [ ] Strong unique `API_KEY`
- [ ] Strong Postgres credentials
- [ ] Grafana restricted by IP/VPN
- [ ] HTTPS/TLS enabled via external reverse proxy (Nginx Proxy Manager/Caddy/Traefik)
- [ ] Backup restore drill tested
- [ ] Healthchecks and alerts reviewed
