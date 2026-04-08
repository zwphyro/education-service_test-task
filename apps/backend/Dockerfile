FROM python:3.13.9-alpine3.22

ARG BACKEND_PORT=8000

ENV UV_NO_DEV=1
ENV UV_NO_CACHE=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PORT=${BACKEND_PORT}

RUN pip install --no-cache-dir uv==0.9.5

WORKDIR /app

COPY pyproject.toml README.md ./

RUN uv sync

COPY . .

EXPOSE ${PORT}

CMD ["sh", "-c", "uv run uvicorn config.asgi:application --host 0.0.0.0 --port ${PORT}"]
