"""Generate non-live, disposable Compose rehearsal secrets. Never production setup."""

from pathlib import Path
import hashlib
import os
import secrets
import uuid


def main():
    root = Path(".venv") / ("infra-test-" + uuid.uuid4().hex)
    root.mkdir(mode=0o700, parents=True)
    password, redis_password = secrets.token_urlsafe(36), secrets.token_urlsafe(36)
    values = {
        "postgres_password": password,
        "redis_health_password": redis_password,
        "redis_acl": f"user default off\nuser tokoai on #{hashlib.sha256(redis_password.encode()).hexdigest()} ~* &* +@all -flushall -flushdb -config -shutdown -module -debug\n",
        "DATABASE_URL": f"postgresql+asyncpg://postgres:{password}@postgres:5432/tokoai_payment_test",
        "REDIS_URL": f"redis://tokoai:{redis_password}@redis:6379/0",
        "JWT_SECRET_KEY": secrets.token_urlsafe(48),
        "OPS_METRICS_TOKEN": secrets.token_urlsafe(48),
        "GEMINI_API_KEY": "fixture-only-never-a-provider-credential",
    }
    for name, value in values.items():
        path = root / name
        path.write_text(value, encoding="utf-8")
        # Parent is owner-only; file-backed Compose mounts need service-user read.
        os.chmod(path, 0o444)
    (root / "compose.env").write_text(
        f"TOKOAI_SECRETS_DIR={root.resolve().as_posix()}\nAPP_ENV=test\nPOSTGRES_DB=tokoai_payment_test\nFRONTEND_URL=http://localhost:3000\nNEXT_PUBLIC_API_URL=http://localhost:8000/api/v1\nSESSION_COOKIE_SECURE=false\n",
        encoding="utf-8",
    )
    print(root.as_posix())  # paths only; never print generated credentials


if __name__ == "__main__":
    main()
