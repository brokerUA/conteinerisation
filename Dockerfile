# ── Stage 1: builder ─────────────────────────────────────────────────────────
FROM python:3.11-slim AS builder

WORKDIR /app

# Copy requirements first — separate layer so uv cache survives app code changes
COPY app/requirements.txt .

RUN pip install -q uv && uv pip install --no-cache-dir --target=/packages -r requirements.txt

# ── Stage 2: runtime (distroless) ────────────────────────────────────────────
FROM gcr.io/distroless/python3-debian12 AS runtime

WORKDIR /app

# Copy installed packages from builder
COPY --from=builder /packages /packages

# Copy application source — owned by nonroot (uid 65532) so the runtime user
# can read it and write __pycache__ bytecode without permission errors
COPY --chown=nonroot:nonroot app/ .

# Make packages importable
ENV PYTHONPATH=/packages

# distroless ships a pre-defined non-root user: nonroot (uid 65532)
USER nonroot

EXPOSE 8000

ENTRYPOINT ["python3"]
CMD ["-m", "uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
