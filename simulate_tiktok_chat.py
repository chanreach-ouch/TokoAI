"""Opt-in loopback simulator for a separately provisioned disposable test API.

Never loads application settings/.env or borrows a provider signing secret.
Importing this module performs no configuration reads, signing or network I/O.
"""

import argparse
import asyncio
from dataclasses import dataclass, field
import hashlib
import hmac
import json
import os
import sys
from urllib.parse import urlsplit
import uuid

import httpx

MAX_BODY_BYTES = 65536
MAX_ACK_BYTES = 8192


class SimulatorConfigurationError(ValueError):
    pass


class SafeArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(
            2, "Invalid simulator arguments; use --help for the test-only interface\n"
        )


@dataclass(frozen=True)
class SimulatorConfig:
    url: str
    secret: str = field(repr=False)
    buyer_id: str = field(repr=False)
    recipient_id: str = field(repr=False)


def load_config(environ):
    if (
        environ.get("APP_ENV") != "test"
        or environ.get("TOKOAI_SIMULATOR_ENABLED") != "1"
    ):
        raise SimulatorConfigurationError(
            "Simulator requires APP_ENV=test and TOKOAI_SIMULATOR_ENABLED=1"
        )
    secret = environ.get("TOKOAI_SIMULATOR_SECRET", "")
    if (
        not isinstance(secret, str)
        or not 32 <= len(secret) <= 4096
        or not secret.isascii()
        or any(c.isspace() for c in secret)
    ):
        raise SimulatorConfigurationError(
            "An explicit ASCII TOKOAI_SIMULATOR_SECRET of at least 32 characters is required"
        )
    url = environ.get("TOKOAI_SIMULATOR_URL", "")
    try:
        target = urlsplit(url)
        safe = (
            target.scheme == "http"
            and target.hostname in {"127.0.0.1", "::1"}
            and target.port is not None
            and 1 <= target.port <= 65535
            and not target.username
            and not target.password
            and not target.query
            and not target.fragment
            and "?" not in url
            and "#" not in url
            and target.path == "/api/v1/webhooks/tiktok/"
        )
    except (ValueError, TypeError):
        safe = False
    if not safe:
        raise SimulatorConfigurationError(
            "TOKOAI_SIMULATOR_URL must name the explicit numeric-loopback test webhook and port"
        )
    identities = []
    for name in ("TOKOAI_SIMULATOR_BUYER_ID", "TOKOAI_SIMULATOR_RECIPIENT_ID"):
        value = environ.get(name, "")
        if (
            not isinstance(value, str)
            or not value.startswith("test-")
            or not 6 <= len(value) <= 128
            or any(c.isspace() for c in value)
        ):
            raise SimulatorConfigurationError(
                "Explicit test-prefixed fixture buyer and recipient IDs are required"
            )
        identities.append(value)
    return SimulatorConfig(url, secret, *identities)


async def send_simulation(config, message, client):
    body = json.dumps(
        {
            "message_id": str(uuid.uuid4()),
            "sender_id": config.buyer_id,
            "recipient_id": config.recipient_id,
            "text": message,
        },
        ensure_ascii=False,
    ).encode("utf-8")
    if len(body) > MAX_BODY_BYTES:
        raise SimulatorConfigurationError(
            "Simulator message exceeds the webhook body limit"
        )
    signature = hmac.new(
        config.secret.encode("ascii"), body, hashlib.sha256
    ).hexdigest()
    async with client.stream(
        "POST",
        config.url,
        content=body,
        headers={
            "Content-Type": "application/json",
            "x-tiktok-signature": signature,
        },
        follow_redirects=False,
    ) as response:
        if response.status_code != 200:
            return False
        acknowledgment = bytearray()
        async for chunk in response.aiter_bytes():
            acknowledgment.extend(chunk)
            if len(acknowledgment) > MAX_ACK_BYTES:
                return False
    try:
        data = json.loads(acknowledgment)
    except (ValueError, UnicodeError):
        return False
    return isinstance(data, dict) and data.get("status") == "accepted"


async def main(argv=None):
    parser = SafeArgumentParser(description=__doc__)
    parser.add_argument(
        "message", nargs="*", help="Synthetic test text only; never real customer data"
    )
    arguments = parser.parse_args(argv)
    try:
        config = load_config(os.environ)
        message = " ".join(arguments.message) or "How much is the black streetwear tee?"
        async with httpx.AsyncClient(
            trust_env=False,
            follow_redirects=False,
            timeout=httpx.Timeout(10, connect=5, write=5, pool=5),
        ) as client:
            accepted = await send_simulation(config, message, client)
    except SimulatorConfigurationError as error:
        print(
            str(error), file=sys.stderr
        )  # all messages are fixed; never supplied values
        return 2
    except httpx.HTTPError:
        print(
            "Simulator request failed; inspect the disposable test service",
            file=sys.stderr,
        )
        return 1
    if not accepted:
        print("Test webhook did not acknowledge durable acceptance", file=sys.stderr)
        return 1
    print(
        "Durable test input accepted; AI processing and outbound delivery are not verified"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
