"""Fixture-only provider adapter for the existing fenced outbox.

No worker constructs this adapter. Live delivery remains DisabledAdapter.
The outbox owns current policy locks, attempts, retries and unknown outcomes.
"""

import uuid

import httpx
from sqlalchemy import select, func

from app.models import ChannelConnection, InboundEvent, OutboundMessage
from app.integrations.messaging.client import ProviderClient
from app.integrations.messaging.contracts import ProviderError
from app.services.channels import effective_credentials
from app.services.delivery import DeliveryResult


def select_provider_adapter(sessions, *, transport=None):
    """Explicit transport selection, still incapable of live submission.

    Runtime and any real/default HTTP transport always select DisabledAdapter.
    Future live transport needs a separately reviewed contract/activation design.
    """
    if isinstance(transport, httpx.MockTransport):
        return FixtureProviderAdapter(sessions, transport)
    from app.services.delivery import DisabledAdapter

    return DisabledAdapter()


class FixtureProviderAdapter:
    def __init__(self, sessions, transport):
        if not isinstance(transport, httpx.MockTransport):
            raise ValueError("Only an explicit isolated provider fixture is supported")
        self.sessions, self.transport = sessions, transport

    async def send(self, *, shop_id, channel, recipient_id, text, command_id):
        async with self.sessions() as session:
            row = (
                await session.execute(
                    select(OutboundMessage, ChannelConnection)
                    .join(
                        ChannelConnection,
                        ChannelConnection.id == OutboundMessage.connection_id,
                    )
                    .where(
                        OutboundMessage.id == uuid.UUID(command_id),
                        OutboundMessage.shop_id == shop_id,
                        OutboundMessage.channel == channel,
                        OutboundMessage.buyer_id == recipient_id,
                        OutboundMessage.status == "sending",
                        ChannelConnection.shop_id == shop_id,
                        ChannelConnection.provider == channel,
                        ChannelConnection.version == OutboundMessage.connection_version,
                        ChannelConnection.status == "verified",
                        ChannelConnection.identity_confirmed.is_(True),
                        ChannelConnection.inbound_enabled.is_(True),
                    )
                )
            ).one_or_none()
            if row is None:
                return DeliveryResult("rejected", "forbidden")
            out, connection = row
            from app.services.outbox import fingerprint, now

            if out.request_hash != fingerprint(out.conversation_id, text) or (
                connection.expires_at and connection.expires_at <= now()
            ):
                return DeliveryResult("rejected", "forbidden")
            last = (
                await session.execute(
                    select(func.max(InboundEvent.provider_occurred_at)).where(
                        InboundEvent.shop_id == shop_id,
                        InboundEvent.channel == channel,
                        InboundEvent.connection_id == connection.id,
                        InboundEvent.buyer_id == recipient_id,
                    )
                )
            ).scalar_one()
            try:
                client = ProviderClient(
                    channel,
                    connection.external_account_id,
                    effective_credentials(connection),
                    transport=self.transport,
                )
                return await client.send_text(recipient_id, text, last_inbound_at=last)
            except ProviderError:
                return DeliveryResult("rejected", "unauthorized")
