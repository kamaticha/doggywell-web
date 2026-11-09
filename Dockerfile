# ======= DOGGYWELL — Production image (Railway / Fly / Render) =======
FROM python:3.11-slim

# System deps
RUN apt-get update && apt-get install -y --no-install-recommends \
      gcc \
      libpq-dev \
      curl \
    && rm -rf /var/lib/apt/lists/*

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Install Python deps (cached layer — only changes when requirements.txt changes)
COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --upgrade pip && pip install -r /app/backend/requirements.txt

# Copy the rest of the app
COPY backend /app/backend
COPY frontend /app/frontend
COPY scripts /app/scripts

# Railway sets $PORT at runtime. Default to 8000 for local Docker runs.
ENV PORT=8000
EXPOSE 8000

# Seed DB on startup (idempotent — safe to run on every container boot),
# then start uvicorn.
WORKDIR /app/backend
CMD python /app/scripts/seed.py && \
    uvicorn app.main:app --host 0.0.0.0 --port ${PORT}
