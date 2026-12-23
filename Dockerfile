# Builds one image with the page and the app. docker-compose.yml and Railway both use it.

# Step 1: turn the page into plain files that a browser can load.
FROM node:24-alpine AS page
WORKDIR /page
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-fund --no-audit
COPY frontend/ ./
RUN npm run build

# Step 2: the app, which also hands out the page. Nothing of step 1 stays except those files.
FROM python:3.12-slim
WORKDIR /app/backend
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir --disable-pip-version-check -r requirements.txt
COPY backend/ ./
COPY --from=page /page/dist /app/frontend/dist

# If somebody breaks into the app, they are not the administrator of the container.
RUN useradd --no-create-home maskmitra
USER maskmitra
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1

# Create or update the tables, then start. A host such as Railway sets PORT.
CMD ["sh", "-c", "alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
