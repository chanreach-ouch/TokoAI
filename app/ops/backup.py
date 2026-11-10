"""Operator-invoked logical backups; restore always creates a new disposable DB."""

import argparse
import asyncio
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import uuid

import asyncpg
from sqlalchemy.engine import make_url


def tool(name):
    configured = os.getenv("TOKOAI_PG_BIN")
    result = (
        str(Path(configured) / (name + (".exe" if os.name == "nt" else "")))
        if configured
        else shutil.which(name)
    )
    if not result or not Path(result).is_file():
        raise RuntimeError(
            "PostgreSQL client tools are required; configure TOKOAI_PG_BIN"
        )
    return result


def pg_environment(dsn):
    url = make_url(dsn)
    if url.drivername not in {"postgresql", "postgresql+asyncpg"}:
        raise ValueError("A PostgreSQL URL is required")
    env = dict(os.environ)
    for name in ("PGHOSTADDR", "PGSERVICE", "PGSERVICEFILE", "PGOPTIONS"):
        env.pop(name, None)
    env.update(
        PGHOST=url.host or "127.0.0.1",
        PGPORT=str(url.port or 5432),
        PGDATABASE=url.database or "",
        PGUSER=url.username or "",
        PGPASSWORD=url.password or "",
    )
    sslmode = url.query.get("sslmode", url.query.get("ssl"))
    if sslmode:
        if sslmode not in {
            "disable",
            "allow",
            "prefer",
            "require",
            "verify-ca",
            "verify-full",
        }:
            raise ValueError("Unsupported PostgreSQL TLS mode")
        env["PGSSLMODE"] = sslmode
    for query, variable in [
        ("sslrootcert", "PGSSLROOTCERT"),
        ("sslcert", "PGSSLCERT"),
        ("sslkey", "PGSSLKEY"),
    ]:
        if query in url.query:
            env[variable] = url.query[query]
    # Credentials never appear in argv, manifests or subprocess error output.
    return env


def checksum(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


async def run_tool(name, args, dsn, output=None):
    child = await asyncio.create_subprocess_exec(
        tool(name),
        *args,
        env=pg_environment(dsn),
        stdout=output if output is not None else asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    try:
        _, _ = await child.communicate()
    except BaseException:
        if child.returncode is None:
            child.kill()
            await child.wait()
        raise
    if child.returncode:
        raise RuntimeError(
            f"{name} failed; inspect the private backup environment (exit {child.returncode})"
        )


async def backup(dsn, destination, schemas=()):
    destination = Path(destination)
    if any(not re.fullmatch(r"[a-z_][a-z0-9_]{0,62}", schema) for schema in schemas):
        raise ValueError("Schema names must be exact identifiers, never patterns")
    destination.parent.mkdir(parents=True, exist_ok=True)
    args = ["--format=custom", "--no-owner", "--no-acl"]
    for schema in schemas:
        args.extend(["--schema", schema])
    # Exclusive creation prevents accidentally replacing a known-good backup.
    fd = os.open(destination, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, "wb") as output:
        await run_tool("pg_dump", args, dsn, output)
    digest = await asyncio.to_thread(checksum, destination)
    manifest = {
        "format": "postgres-custom",
        "sha256": digest,
        "file": destination.name,
        "schemas": list(schemas),
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    manifest_path = destination.with_suffix(destination.suffix + ".json")
    fd = os.open(manifest_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as output:
        json.dump(manifest, output, indent=2)
    return manifest


async def restore_disposable(dsn, source):
    url = make_url(dsn)
    if (
        url.host not in {"127.0.0.1", "localhost"}
        or url.database != "tokoai_payment_test"
    ):
        raise ValueError(
            "Restore rehearsal requires the dedicated loopback tokoai_payment_test server"
        )
    source = Path(source)
    manifest = json.loads(
        source.with_suffix(source.suffix + ".json").read_text(encoding="utf-8")
    )
    with source.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if manifest.get("sha256") != digest or manifest.get("file") != source.name:
        raise ValueError("Backup manifest or checksum does not match")
    target = "tokoai_restore_test_" + uuid.uuid4().hex
    connection = await asyncpg.connect(
        str(url.set(drivername="postgresql").render_as_string(hide_password=False))
    )
    try:
        await connection.execute(f'CREATE DATABASE "{target}"')
    finally:
        await connection.close()
    target_url = url.set(database=target, drivername="postgresql")
    connection = await asyncpg.connect(target_url.render_as_string(hide_password=False))
    try:
        await connection.execute("CREATE EXTENSION IF NOT EXISTS vector")
    finally:
        await connection.close()
    await run_tool(
        "pg_restore",
        [
            "--exit-on-error",
            "--no-owner",
            "--no-acl",
            "--dbname",
            target,
            str(source.resolve()),
        ],
        target_url.render_as_string(hide_password=False),
    )
    return target  # retained even on failure; never clean/drop/reuse a database


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["backup", "restore-disposable"])
    parser.add_argument("file", type=Path)
    parser.add_argument(
        "--database-env",
        required=True,
        help="Name of the environment variable containing the explicitly selected DSN",
    )
    parser.add_argument("--schema", action="append", default=[])
    args = parser.parse_args()
    dsn = os.environ.get(args.database_env)
    if not dsn:
        raise ValueError(
            "The explicitly selected database environment variable is empty"
        )
    if args.action == "backup":
        await backup(dsn, args.file, args.schema)
        print(json.dumps({"status": "backup_complete"}))
    else:
        target = await restore_disposable(dsn, args.file)
        print(json.dumps({"status": "restored_disposable", "database": target}))


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except Exception as error:
        # Operator errors must not print a connection URL or driver detail.
        print(json.dumps({"status": "failed", "error_type": type(error).__name__}))
        raise SystemExit(1) from None
