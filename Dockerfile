# Controlled adoption proposal; apply only with paired CI and operator approval.
FROM python:3.12-alpine3.24@sha256:c5ba3deef00c7758561a0f03c26f44f10589263d40e732b8748e0d1f38f6dd89 AS dependencies
WORKDIR /build
COPY --from=ghcr.io/astral-sh/uv@sha256:9f130421e930bfbdc563c00740466603f8723158e90297d07957c2294640262b /uv /usr/local/bin/uv
COPY requirements.txt requirements-bootstrap.txt ./
RUN uv venv --no-python-downloads /opt/venv \
    && uv pip install --no-cache --python=/opt/venv/bin/python --only-binary=:all: --require-hashes -r requirements.txt -r requirements-bootstrap.txt \
    && /opt/venv/bin/python -m pip check

FROM python:3.12-alpine3.24@sha256:c5ba3deef00c7758561a0f03c26f44f10589263d40e732b8748e0d1f38f6dd89 AS runtime
WORKDIR /app
ENV PYTHONPATH=/app PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
ENV PATH="/opt/venv/bin:$PATH"
RUN apk upgrade --no-cache \
    && apk add --no-cache ca-certificates libstdc++ zlib \
    && addgroup -S -g 10001 tokoai \
    && adduser -S -D -H -u 10001 -G tokoai tokoai \
    && mkdir -p /app/var/media && chown -R 10001:10001 /app/var
COPY --from=dependencies /opt/venv /opt/venv
RUN /usr/local/bin/python -m pip uninstall -y pip setuptools wheel \
    && /usr/local/bin/python -c "import shutil; shutil.rmtree('/usr/local/lib/python3.12/ensurepip/_bundled', ignore_errors=True)" \
    && /opt/venv/bin/python -m pip uninstall -y pip
COPY --chown=10001:10001 app ./app
COPY --chown=10001:10001 alembic ./alembic
COPY --chown=10001:10001 alembic.ini ./
USER 10001:10001
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log", "--log-config", "app/core/logging.json"]
