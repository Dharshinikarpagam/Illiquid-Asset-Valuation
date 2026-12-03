
# Stage 1: Build React frontend
FROM node:24-alpine AS frontend-build

WORKDIR /app/frontend

COPY frontend/package*.json ./
RUN npm ci

COPY frontend/ ./
RUN npm run build


# Stage 2: Run Python backend
FROM python:3.14-slim

WORKDIR /app

# Install pinned Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend source and saved model
COPY src/ ./src/
COPY models/ ./models/

# Copy production React build
COPY --from=frontend-build /app/frontend/dist ./frontend/dist

# Start FastAPI
EXPOSE 8000

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
