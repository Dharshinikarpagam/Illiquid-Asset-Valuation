
# Stage 1: Build React frontend
FROM node:24-alpine@sha256:da569d43a16b0fb87cfd57abdbf55e8bf7175a19683ebca4328bbddb68061a4c AS frontend-build

WORKDIR /app/frontend

COPY frontend/package*.json ./
RUN npm ci

COPY frontend/ ./
RUN npm run build


# Stage 2: Install Python dependencies once
FROM python:3.14-slim@sha256:f57c4c23b985d95deea5bc5249e2f9c8a512b4cc9d5d3fd31900cbd2f5f0a604 AS dependencies

WORKDIR /app

COPY requirements.txt .
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --prefix=/install -r requirements.txt


# Stage 3: Automated testing
FROM python:3.14-slim@sha256:f57c4c23b985d95deea5bc5249e2f9c8a512b4cc9d5d3fd31900cbd2f5f0a604 AS test

WORKDIR /app

COPY --from=dependencies /install /usr/local

COPY requirements.txt .
COPY requirements-dev.txt .
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -r requirements-dev.txt

COPY src/ ./src/
COPY models/ ./models/
COPY tests/ ./tests/

RUN python -m pytest tests/ -v && touch /tmp/tests-passed


# Stage 4: Production application
FROM python:3.14-slim@sha256:f57c4c23b985d95deea5bc5249e2f9c8a512b4cc9d5d3fd31900cbd2f5f0a604 AS production

WORKDIR /app

COPY --from=dependencies /install /usr/local
COPY --from=test /tmp/tests-passed /tmp/tests-passed

COPY src/ ./src/
COPY models/ ./models/
COPY scripts/ ./scripts/

COPY --from=frontend-build /app/frontend/dist ./frontend/dist

EXPOSE 8000

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
