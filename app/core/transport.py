"""Consistent certificate and hostname verification for API, worker and migrations."""

from arq.connections import RedisSettings
from sqlalchemy.engine import make_url
import ssl
from urllib.parse import unquote


def database_options(config):
    url = make_url(config.DATABASE_URL)
    if url.query.get("ssl") == "verify-full":
        context = ssl.create_default_context(cafile=config.DATABASE_TLS_CA_FILE)
        return url.difference_update_query(["ssl"]), {"ssl": context}
    return config.DATABASE_URL, {}


def redis_options(config):
    if not config.REDIS_URL.startswith("rediss://"):
        return {}
    options = {"ssl_cert_reqs": "required", "ssl_check_hostname": True}
    if config.REDIS_TLS_CA_FILE:
        options["ssl_ca_certs"] = str(config.REDIS_TLS_CA_FILE)
    return options


def arq_settings(config):
    result = RedisSettings.from_dsn(config.REDIS_URL)
    # ARQ's parser leaves URI escaping intact; redis-py decodes it. Keep both
    # clients on the same named ACL identity and password.
    result.username = unquote(result.username) if result.username else None
    result.password = unquote(result.password) if result.password else None
    if result.ssl:
        result.ssl_check_hostname = True
        result.ssl_cert_reqs = "required"
        result.ssl_ca_certs = (
            str(config.REDIS_TLS_CA_FILE) if config.REDIS_TLS_CA_FILE else None
        )
    return result
