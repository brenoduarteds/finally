# Stage 1: Build frontend static export
FROM node:20-slim AS frontend-build

WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json* ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# Stage 2: Python backend with frontend static files
FROM python:3.12-slim

# Install uv
RUN pip install uv

WORKDIR /app/backend

# Copy backend project files and install dependencies
COPY backend/pyproject.toml backend/uv.lock ./
RUN uv sync --frozen --no-dev

# Copy backend source code
COPY backend/ ./

# Copy frontend build output into backend/static/ (where main.py serves from)
COPY --from=frontend-build /app/frontend/out/ ./static/

# Create db directory for SQLite volume mount
RUN mkdir -p /app/db

# Environment: SQLite database path
ENV FINALLY_DB_PATH=/app/db/finally.db

EXPOSE 8003

CMD ["uv", "run", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8003"]
