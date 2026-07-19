# DevMate AI — Backend Dockerfile
#
# Status: SKELETON — structure is defined, not yet built or tested.
# This will be completed and validated in Sprint 5 (Docker Compose sprint).
#
# Build:   docker build -t devmate-backend .
# Run:     docker run -p 8000:8000 --env-file .env devmate-backend

# --- Stage 1: Base image ---
# Using the slim variant to keep the image small.
# Pinned to 3.13-slim to match the development environment (Python 3.13.x on WSL).
FROM python:3.13-slim

# --- Working directory ---
# All subsequent commands run from /app inside the container.
WORKDIR /app

# --- System dependencies ---
# Install only what is needed. Clean up apt cache to reduce image size.
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        build-essential \
    && rm -rf /var/lib/apt/lists/*

# --- Python dependencies ---
# Copy requirements first so Docker can cache this layer.
# The layer is only rebuilt when requirements.txt changes.
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

# --- Application code ---
COPY . .

# --- Runtime configuration ---
# Do not run as root inside the container.
RUN adduser --disabled-password --gecos "" appuser
USER appuser

# --- Exposed port ---
EXPOSE 8000

# --- Health check ---
# Docker will mark the container unhealthy if /health stops returning 200.
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"

# --- Entrypoint ---
# Run uvicorn. Environment variables are injected at runtime via --env-file or docker-compose.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
