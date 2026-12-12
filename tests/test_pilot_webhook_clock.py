"""Synthetic duplicate retries must preserve provider bytes across clock ticks."""

import json
from types import SimpleNamespace
from datetime import datetime, timezone

import httpx
import pytest
from scripts.pilot import execute


@pytest.mark.asyncio
async def test_duplicate_fixture_webhook_keeps_identical_bytes_across_clock_boundary(
    tmp_path, monkeypatch
):
    moments = iter([datetime.fromtimestamp(x, timezone.utc) for x in [100, 101, 102]])
    monkeypatch.setattr(
        execute, "datetime", SimpleNamespace(now=lambda _: next(moments))
    )
    requests = []

    def receive(request):
        requests.append(request.content)
        return httpx.Response(200, json={"accepted": True})

    actor = {
        "shop_id": "synthetic-shop-a",
        "channel": {"webhook_path": "/synthetic-hook"},
        "webhook_secret": "synthetic-only",
    }
    pilot = execute.Pilot(tmp_path)
    async with httpx.AsyncClient(
        transport=httpx.MockTransport(receive), base_url="http://test"
    ) as client:
        await pilot.webhook(client, actor, buyer=1, event=42, message="same source")
        await pilot.webhook(client, actor, buyer=1, event=42, message="same source")
        await pilot.webhook(
            client,
            {**actor, "shop_id": "synthetic-shop-b"},
            buyer=1,
            event=42,
            message="same source",
        )
    assert requests[0] == requests[1]
    assert json.loads(requests[0])["message"]["date"] == 100
    assert json.loads(requests[2])["message"]["date"] == 102
