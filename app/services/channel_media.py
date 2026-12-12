"""Private tenant-scoped attachment cache; provider locators never reach a browser."""
import asyncio
import io
import uuid

from sqlalchemy import select

from app.integrations.messaging.client import ProviderClient
from app.integrations.messaging.contracts import ProviderError
from app.models import InboundEvent, MessageAttachment
from app.services import media
from app.services.channel_secrets import unseal
from app.services.channels import effective_credentials

AUDIO_TYPES = {"audio/ogg", "audio/mpeg", "audio/wav", "audio/mp4", "audio/webm"}


def audio_path(owner_id, identity, *, create=False):
    path = media.image_path(owner_id, identity, ".png", create=create).with_suffix(".audio")
    if path.is_symlink():
        raise media.MediaError("Unsafe attachment path")
    return path


def validate_audio(data, mime):
    signatures = {"audio/ogg": data.startswith(b"OggS"),
        "audio/mpeg": data.startswith(b"ID3") or (len(data) > 1 and data[0] == 255 and data[1] & 224 == 224),
        "audio/wav": data.startswith(b"RIFF") and data[8:12] == b"WAVE",
        "audio/mp4": len(data) > 12 and data[4:8] == b"ftyp",
        "audio/webm": data.startswith(b"\x1a\x45\xdf\xa3")}
    if not data or len(data) > media.MAX_AUDIO_BYTES or not signatures.get(mime):
        raise media.MediaError("Unsupported audio bytes")
    return data


def store(owner_id, data, mime, kind):
    if kind == "image":
        if mime == "application/octet-stream":
            from PIL import Image
            with Image.open(io.BytesIO(data)) as image:
                mime = media.FORMATS.get(image.format, (None, None))[0]
        identity, clean, actual = media.store_image(owner_id, data, mime, None)
        return identity, clean, actual
    validate_audio(data, mime)
    identity = uuid.uuid4()
    with audio_path(owner_id, identity, create=True).open("xb") as output:
        output.write(data)
    return identity, data, mime


async def read(owner_id, attachment):
    try:
        if attachment.kind == "image":
            return await asyncio.to_thread(media.read_image, owner_id, attachment.storage_id)
        def load():
            with audio_path(owner_id, attachment.storage_id).open("rb") as source:
                return validate_audio(source.read(media.MAX_AUDIO_BYTES + 1), attachment.content_type), attachment.content_type
        return await asyncio.to_thread(load)
    except (OSError, media.MediaError, ValueError):
        raise ProviderError("attachment_cache_unavailable") from None


async def materialize(session, shop, connection, attachment, *, client_factory=None, fetcher=None):
    if (attachment.shop_id, attachment.connection_id, attachment.provider) != (shop.id, connection.id, connection.provider):
        raise ProviderError("attachment_tenant_mismatch")
    if attachment.status == "available":
        return await read(shop.owner_id, attachment)
    if attachment.kind not in {"image", "audio"}:
        raise ProviderError("unsupported_attachment")
    source = unseal(attachment.encrypted_source, shop_id=shop.id, object_id=attachment.id,
        provider=connection.provider, purpose="attachment")
    limit = media.MAX_IMAGE_BYTES if attachment.kind == "image" else media.MAX_AUDIO_BYTES
    declared_size = source.get("size")
    if declared_size is not None and (type(declared_size) is not int or not 0 < declared_size <= limit):
        raise ProviderError("attachment_size")
    try:
        if connection.provider == "telegram":
            client = (client_factory or ProviderClient)(connection.provider, connection.external_account_id, effective_credentials(connection))
            data, mime = await client.telegram_file(source.get("file_id", ""), limit=limit)
            if mime == "application/octet-stream":
                mime = source.get("mime") or mime
        else:
            allowed = set(media.FORMATS[fmt][0] for fmt in media.FORMATS) if attachment.kind == "image" else AUDIO_TYPES
            data, mime = await (fetcher or media.fetch_remote_media)(source.get("url", ""), allowed_types=allowed, limit=limit)
        if not data or len(data) > limit:
            raise ProviderError("attachment_size")
        identity, data, mime = await asyncio.to_thread(store, shop.owner_id, data, mime, attachment.kind)
    except ProviderError:
        raise
    except Exception:
        raise ProviderError("attachment_fetch_rejected") from None
    attachment.status, attachment.storage_id = "available", identity
    attachment.content_type, attachment.size, attachment.error_code = mime, len(data), None
    return data, mime


async def turn_media(ticket, sessions):
    """Run only after policy capture, before token reservation or generation."""
    from app.services.automation import policy, AutomationBlocked
    async with sessions() as session, session.begin():
        current = await policy(session, ticket.shop_id, ticket.buyer_id, ticket.channel, lock=True, expected=ticket)
        attachments = (await session.execute(select(MessageAttachment).join(InboundEvent,
            InboundEvent.id == MessageAttachment.event_id).where(MessageAttachment.shop_id == ticket.shop_id,
            InboundEvent.shop_id == ticket.shop_id, InboundEvent.turn_id == ticket.turn_id))).scalars().all()
        if not attachments:
            return None
        if len(attachments) != 1 or attachments[0].kind not in {"image", "audio"}:
            raise AutomationBlocked("Media requires human review; no model request was made")
        from app.models import Shop, ChannelConnection
        shop = (await session.execute(select(Shop).where(Shop.id == current.shop_id))).scalar_one()
        connection = (await session.execute(select(ChannelConnection).where(ChannelConnection.id == current.connection_id,
            ChannelConnection.shop_id == current.shop_id, ChannelConnection.provider == current.channel))).scalar_one()
        try:
            data, mime = await materialize(session, shop, connection, attachments[0])
        except ProviderError as error:
            attachments[0].status, attachments[0].error_code = "blocked", error.code
            # Commit only this private failure state; caller handles turn/pause.
            result = ("blocked", None, error.code)
        else:
            result = (attachments[0].kind, data, mime)
    if result[0] == "blocked":
        raise AutomationBlocked(result[2])
    return result
