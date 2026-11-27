# Этап 1: сборка зависимостей (multi-stage build по практике БФТ)
FROM python:3.12-slim AS builder

WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src

RUN python3 -m pip install --no-cache-dir --prefix=/install .

# Этап 2: легковесный production-образ с непривилегированным пользователем
FROM python:3.12-slim AS production

ENV API_PORT=8080 \
    PYTHONUNBUFFERED=1

WORKDIR /app
COPY --from=builder /install /usr/local
COPY data ./data

RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8080
CMD ["sh", "-c", "python3 -m water_dss.cli --serve --port ${API_PORT}"]
