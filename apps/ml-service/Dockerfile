FROM python:3.13.9-alpine3.22

ARG ML_SERVICE_PORT=8000

ENV UV_NO_DEV=1
ENV UV_NO_CACHE=1
ENV PORT=${ML_SERVICE_PORT}

RUN pip install --no-cache-dir uv==0.9.5

WORKDIR /app

COPY pyproject.toml uv.lock ./

RUN uv sync --locked

COPY . .

EXPOSE ${PORT}

CMD ["sh", "-c", "uv run uvicorn src.main:app --host 0.0.0.0 --port ${PORT}"]
