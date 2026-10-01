# syntax=docker/dockerfile:1

FROM node:22-alpine AS frontend-build
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm ci
COPY frontend ./
RUN npm run build

FROM python:3.13-slim AS runtime
WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    COCKPIT_HOST=0.0.0.0 \
    COCKPIT_PORT=8006

COPY requirements.txt pyproject.toml README.md ./
RUN pip install --no-cache-dir -r requirements.txt

COPY backend ./backend
COPY config ./config
COPY data ./data
COPY main.py ./
COPY --from=frontend-build /app/frontend/dist ./frontend/dist

EXPOSE 8006
CMD ["python", "main.py", "--mode", "cockpit"]
