# Docker Containerisation Demo

A minimal FastAPI app used to demonstrate Docker best practices:
multi-stage builds, distroless images, non-root users, Docker Compose
orchestration with PostgreSQL, healthchecks, volumes, and secure env config.

---

## Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) ≥ 24 (includes Compose v2)
- `make`
- `curl` (for `make test`)

---

## Quick Start

```bash
cp .env.example .env   # copy env template (edit passwords if desired)
make up                # build image + start app and PostgreSQL
make test              # verify both API endpoints
make down              # stop everything
```

One-liner:

```bash
cp .env.example .env && make up && sleep 15 && make test
```

---

## Endpoints

| Method | Path      | Description                          | Example response                              |
|--------|-----------|--------------------------------------|-----------------------------------------------|
| GET    | `/`       | Hello + DB connectivity status       | `{"message":"Hello from Docker course 🚀","db":"ok"}` |
| GET    | `/health` | Liveness probe                       | `{"status":"ok"}`                             |

---

## Environment Variables

Copy `.env.example` to `.env` and adjust values. Never commit `.env`.

| Variable            | Used by         | Description                          |
|---------------------|-----------------|--------------------------------------|
| `POSTGRES_USER`     | `db` container  | PostgreSQL superuser name            |
| `POSTGRES_PASSWORD` | `db` container  | PostgreSQL superuser password        |
| `POSTGRES_DB`       | `db` container  | Database name to create on startup   |
| `DATABASE_URL`      | `app` container | Full connection string (must match the three above) |

`DATABASE_URL` format: `postgresql://<POSTGRES_USER>:<POSTGRES_PASSWORD>@db:5432/<POSTGRES_DB>`

The hostname `db` is the Docker Compose service name — reachable only inside the `app-net` network.

---

## Makefile Targets

| Target      | Command                         | Description                              |
|-------------|---------------------------------|------------------------------------------|
| `make up`   | `docker compose up -d --build`  | Build image and start all services       |
| `make down` | `docker compose down`           | Stop and remove containers               |
| `make test` | `curl` both endpoints           | Smoke-test the running API               |
| `make logs` | `docker compose logs -f`        | Stream logs from all containers          |
| `make build`| `docker build -t demo-app .`    | Build image only (no Compose)            |
| `make clean`| `docker compose down -v`        | Stop and delete containers + volumes     |

---

## Dockerfile Explained

```
FROM python:3.11-slim AS builder          # Stage 1: install deps with uv
  COPY requirements.txt .
  RUN pip install -q uv && uv pip install --target=/packages ...

FROM gcr.io/distroless/python3-debian12   # Stage 2: minimal runtime
  COPY --from=builder /packages /packages # copy only packages, not uv/pip
  COPY app/ .
  ENV PYTHONPATH=/packages
  USER nonroot                            # uid 65532, pre-defined in distroless
  ENTRYPOINT ["python3"]                  # explicit entrypoint
  CMD ["-m", "uvicorn", ...]              # run uvicorn
```

**Why two stages?** The builder stage has uv and build tools. The runtime stage does not — they are never copied over. This keeps the final image lean (~129 MB) and reduces the attack surface.

**Why distroless?** No shell, no package manager, no unnecessary OS utilities. The image contains only Python and the C runtime. Compared to `python:3.11-slim`, the attack surface is significantly smaller.

**Why uv?** Fast, reliable Rust-based package installer. ~10x faster than pip, with better dependency resolution and lower image size due to optimized installation.

**Cache optimisation:** `requirements.txt` is copied and installed before the app source. Docker caches the uv layer and only re-runs it when `requirements.txt` changes — not on every code change.

---

## docker-compose.yml Explained

```yaml
services:
  app:
    depends_on:
      db:
        condition: service_healthy   # waits for pg_isready before starting
    restart: unless-stopped          # auto-restarts on crash

  db:
    image: postgres:16-alpine        # minimal Postgres image
    volumes:
      - pg-data:/var/lib/postgresql/data   # survives container restarts
    healthcheck:
      test: pg_isready               # built-in Postgres readiness probe

networks:
  app-net:                           # isolated bridge; db is not exposed to host

volumes:
  pg-data:                           # named volume managed by Docker
```

**Secure configuration:** secrets live in `.env` (gitignored). The `env_file` directive loads them into both containers at runtime. No credentials appear in `docker-compose.yml` or the image layers.
