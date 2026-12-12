"""Read-only preflight. Never connects to a service or prints submitted values."""

import json
import os


def main():
    # Explicitly skip the workstation .env; secret files or explicit environment only.
    os.environ["TOKOAI_NO_DOTENV"] = "1"
    try:
        from app.config import Settings
        from app.core.runtime_config import validate_runtime

        config = Settings(_env_file=None)
        validate_runtime(config)
        if config.APP_ENV not in {"staging", "production"}:
            raise RuntimeError("Release preflight requires staging or production")
        from app.core.transport import database_options

        database_options(config)  # Verify CA readability/format without connecting.
        import ssl

        ssl.create_default_context(cafile=config.REDIS_TLS_CA_FILE)
    except Exception:
        print(
            json.dumps(
                {
                    "status": "FAIL",
                    "scope": "configuration only",
                    "detail": "Missing or unsafe configuration; values withheld",
                }
            )
        )
        return 1
    print(
        json.dumps(
            {
                "status": "PASS",
                "scope": "configuration only; not TLS connectivity, provider, deployment or release approval",
            }
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
