FROM python@sha256:5e2bdb1b0d542d5039cffb8181c65930093949194a65c365dfb1b0fe13a4fa5b AS dependencies
WORKDIR /build
COPY --from=ghcr.io/astral-sh/uv@sha256:9f130421e930bfbdc563c00740466603f8723158e90297d07957c2294640262b /uv /usr/local/bin/uv
COPY requirements.txt requirements-bootstrap.txt ./
RUN uv venv --no-python-downloads /opt/venv \
    && uv pip install --no-cache --python=/opt/venv/bin/python --only-binary=:all: --require-hashes -r requirements.txt -r requirements-bootstrap.txt \
    && /opt/venv/bin/python -m pip check

FROM python@sha256:5e2bdb1b0d542d5039cffb8181c65930093949194a65c365dfb1b0fe13a4fa5b AS runtime
WORKDIR /app
ENV PYTHONPATH=/app PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
ENV PATH="/opt/venv/bin:$PATH"
RUN apt-get update && apt-get install -y --no-install-recommends libpq5 ca-certificates zlib1g && rm -rf /var/lib/apt/lists/* \
    && groupadd --gid 10001 tokoai && useradd --uid 10001 --gid 10001 --no-create-home tokoai \
    && mkdir -p /app/var/media && chown -R 10001:10001 /app/var
COPY --from=dependencies /opt/venv /opt/venv
COPY requirements.txt requirements-bootstrap.txt ./
# Only the locked application venv is used. Remove unused vulnerable base tooling.
RUN /usr/local/bin/python -m pip uninstall -y pip setuptools wheel \
    && /usr/local/bin/python -c "import shutil; shutil.rmtree('/usr/local/lib/python3.12/ensurepip/_bundled', ignore_errors=True)" \
    && python -m pip check
COPY --chown=10001:10001 app ./app
COPY --chown=10001:10001 alembic ./alembic
COPY --chown=10001:10001 alembic.ini ./
USER 10001:10001
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log", "--log-config", "app/core/logging.json"]
