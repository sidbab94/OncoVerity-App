# Combined image for the FastAPI backend and plain-HTML frontend.
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim

# Application code.
WORKDIR /app
COPY . /app

# Install backend dependencies from the lockfile.
# The lockfile keeps the container reproducible.
WORKDIR /app/backend
RUN uv sync --frozen --no-dev

WORKDIR /app

# The frontend and backend run in the same container.
EXPOSE 8000

CMD ["uv", "run", "--directory", "/app/backend", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]