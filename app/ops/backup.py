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
    if not url.host or not url.database or not url.username:
        raise ValueError("Backup target requires an explicit host, database and user")
    allowed = {"sslmode", "ssl", "sslrootcert", "sslcert", "sslkey"}
    if set(url.query) - allowed:
        raise ValueError("Unsupported or ambiguous PostgreSQL connection option")
    if (
        "sslmode" in url.query
        and "ssl" in url.query
        and url.query["sslmode"] != url.query["ssl"]
    ):
        raise ValueError("Conflicting PostgreSQL TLS modes")
    # Inherited libpq service/passfile/TLS settings must not select a different
    # target or silently reuse a prior environment's connection configuration.
    env = {
        key: value
        for key, value in os.environ.items()
        if not key.upper().startswith("PG")
    }
    env.update(
        PGHOST=url.host,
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


async def run_tool(name, args, dsn, output=None, timeout=3600):
    if not 0 < timeout <= 86400:
        raise ValueError("Backup tool timeout must be positive and at most one day")
    child = await asyncio.create_subprocess_exec(
        tool(name),
        *args,
        env=pg_environment(dsn),
        stdout=output if output is not None else asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    try:
        async with asyncio.timeout(timeout):
            captured, _ = await child.communicate()
    except BaseException:
        if child.returncode is None:
            child.kill()
            await child.wait()
        raise
    if child.returncode:
        raise RuntimeError(
            f"{name} failed; inspect the private backup environment (exit {child.returncode})"
        )
    return captured


def disposable_restore_list(listing):
    """A new database already owns public; retain every table/data/ledger entry."""
    if not isinstance(listing, bytes) or len(listing) > 8 * 1024 * 1024:
        raise ValueError("Invalid or oversized archive inventory")
    lines = listing.decode("utf-8").splitlines(keepends=True)
    return "".join(
        line
        for line in lines
        if not re.match(r"^\d+;\s+\d+\s+\d+\s+SCHEMA\s+-\s+public(?:\s|$)", line)
    ).encode("utf-8")


async def backup(dsn, destination, schemas=()):
    pg_environment(dsn)  # Validate the exact target before creating any files.
    destination = Path(destination)
    if any(not re.fullmatch(r"[a-z_][a-z0-9_]{0,62}", schema) for schema in schemas):
        raise ValueError("Schema names must be exact identifiers, never patterns")
    destination.parent.mkdir(parents=True, exist_ok=True)
    manifest_path = destination.with_suffix(destination.suffix + ".json")
    if manifest_path.exists() or manifest_path.is_symlink():
        raise FileExistsError(
            "Backup manifest already exists; choose a new destination"
        )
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
    fd = os.open(manifest_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as output:
        json.dump(manifest, output, indent=2)
    return manifest


async def restore_disposable(dsn, source):
    pg_environment(dsn)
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
    if manifest.get("format") != "postgres-custom":
        raise ValueError("Unsupported backup format")
    with source.open("rb") as stream:
        digest = hashlib.file_digest(stream, "sha256").hexdigest()
    if manifest.get("sha256") != digest or manifest.get("file") != source.name:
        raise ValueError("Backup manifest or checksum does not match")
    listing = await run_tool("pg_restore", ["--list", str(source.resolve())], dsn)
    restore_list = disposable_restore_list(listing)
    target = "tokoai_restore_test_" + uuid.uuid4().hex
    list_path = source.parent / (target + ".restore-list")
    fd = os.open(list_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    with os.fdopen(fd, "wb") as output:
        output.write(restore_list)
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
            "--use-list",
            str(list_path.resolve()),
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
