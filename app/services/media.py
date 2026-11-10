"""Bounded image storage and opt-in HTTPS media fetching, outside executable/static files."""

import asyncio
import base64
import binascii
import io
import ipaddress
from pathlib import Path
import socket
import uuid
import warnings

import httpx
from PIL import Image, UnidentifiedImageError

from app.config import settings

MAX_IMAGE_BYTES = 5 * 1024 * 1024
MAX_AUDIO_BYTES = 10 * 1024 * 1024
MAX_PIXELS = 16_000_000
FORM_LIMIT = MAX_IMAGE_BYTES + 64 * 1024
FORMATS = {"JPEG": ("image/jpeg", ".jpg"), "PNG": ("image/png", ".png"), "WEBP": ("image/webp", ".webp")}


class MediaError(ValueError):
    pass


def public_peer(value):
    address = ipaddress.ip_address(value)
    if not address.is_global or address.is_reserved or address.is_multicast:
        return False
    # NAT64 can encode private IPv4 destinations while is_global still returns True.
    if address.version == 6 and any(address in network for network in (
        ipaddress.ip_network("64:ff9b::/96"), ipaddress.ip_network("64:ff9b:1::/48"),
    )):
        return False
    return True


def validate_image(data: bytes, mime: str, filename: str | None = None):
    if not data or len(data) > MAX_IMAGE_BYTES:
        raise MediaError("Image must be nonempty and at most 5 MiB")
    if filename is not None:
        if not filename or any(c in filename for c in "/\\:\x00") or filename.startswith("."):
            raise MediaError("Invalid image filename")
        if Path(filename).suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
            raise MediaError("Only JPEG, PNG and WebP images are supported")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(data)) as image:
                fmt = image.format
                if fmt not in FORMATS or image.width * image.height > MAX_PIXELS or getattr(image, "n_frames", 1) != 1:
                    raise MediaError("Unsupported image dimensions, format or animation")
                expected_mime, ext = FORMATS[fmt]
                if mime != expected_mime:
                    raise MediaError("Image content does not match its declared type")
                if filename and Path(filename).suffix.lower() not in ({".jpg", ".jpeg"} if fmt == "JPEG" else {ext}):
                    raise MediaError("Image content does not match its extension")
                image.load()
                # New pixels-only image removes EXIF, comments and embedded trailing content.
                clean = Image.new("RGBA" if "A" in image.getbands() and fmt != "JPEG" else "RGB", image.size)
                clean.paste(image.convert(clean.mode))
                output = io.BytesIO()
                clean.save(output, format=fmt)
                result = output.getvalue()
                if len(result) > MAX_IMAGE_BYTES:
                    raise MediaError("Decoded image exceeds the storage limit")
                return result, expected_mime, ext
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError, Image.DecompressionBombWarning) as exc:
        raise MediaError("Invalid or unsafe image content") from exc


def image_path(owner_id: uuid.UUID, asset_id: uuid.UUID, ext: str, *, create=False):
    root = settings.UPLOAD_ROOT.resolve()
    directory = root / str(uuid.UUID(str(owner_id)))
    if create:
        root.mkdir(parents=True, exist_ok=True)
        directory.mkdir(exist_ok=True)
    if directory.is_symlink() or (hasattr(directory, "is_junction") and directory.is_junction()):
        raise MediaError("Unsafe image storage directory")
    resolved = directory.resolve()
    if resolved.parent != root or ext not in {".jpg", ".png", ".webp"}:
        raise MediaError("Unsafe image storage path")
    target = resolved / (str(uuid.UUID(str(asset_id))) + ext)
    if target.is_symlink():
        raise MediaError("Unsafe image storage path")
    return target


def store_image(owner_id, data, mime, filename):
    clean, media_type, ext = validate_image(data, mime, filename)
    asset_id = uuid.uuid4()
    target = image_path(owner_id, asset_id, ext, create=True)
    # Exclusive creation: even a forced UUID collision cannot overwrite anything.
    with target.open("xb") as output:
        output.write(clean)
    return asset_id, clean, media_type


def read_image(owner_id, asset_id):
    for ext, mime in [(".jpg", "image/jpeg"), (".png", "image/png"), (".webp", "image/webp")]:
        target = image_path(owner_id, asset_id, ext)
        if target.is_file():
            with target.open("rb") as source:
                data = source.read(MAX_IMAGE_BYTES + 1)
            return validate_image(data, mime)[:2]
    raise FileNotFoundError("Image not found")


async def fetch_remote_media(url: str, *, allowed_types: set[str], limit: int):
    """No proxy/redirect/second DNS lookup: pin a validated global address and TLS hostname."""
    try:
        parsed = httpx.URL(url)
    except (httpx.InvalidURL, TypeError) as exc:
        raise MediaError("Invalid remote media URL") from exc
    host = parsed.host.lower().rstrip(".")
    allowed = {h.lower().rstrip(".") for h in settings.MEDIA_ALLOWED_HOSTS}
    if parsed.scheme != "https" or parsed.port not in {None, 443} or parsed.userinfo or host not in allowed:
        raise MediaError("Remote media host is not approved")
    answers = await asyncio.wait_for(
        asyncio.get_running_loop().getaddrinfo(host, 443, type=socket.SOCK_STREAM), timeout=5.0,
    )
    addresses = [item[4][0] for item in answers]
    if not addresses or any(not public_peer(ip) for ip in addresses):
        raise MediaError("Remote media address is not public")
    pinned = parsed.copy_with(host=addresses[0])
    async with httpx.AsyncClient(trust_env=False, follow_redirects=False, timeout=10.0) as client:
        async with client.stream("GET", pinned, headers={"Host": host, "Accept-Encoding": "identity"}, extensions={"sni_hostname": host}) as response:
            if response.status_code != 200:
                raise MediaError("Remote media fetch failed")
            if response.headers.get("content-encoding", "identity").lower() != "identity":
                raise MediaError("Compressed remote media responses are unsupported")
            mime = response.headers.get("content-type", "").split(";")[0].lower()
            if mime not in allowed_types:
                raise MediaError("Remote media type is unsupported")
            length = response.headers.get("content-length")
            if length and (len(length) > 20 or not length.isdigit() or int(length) > limit):
                raise MediaError("Remote media exceeds the size limit")
            data = bytearray()
            async for chunk in response.aiter_bytes():
                if len(data) + len(chunk) > limit:
                    raise MediaError("Remote media exceeds the size limit")
                data.extend(chunk)
            return bytes(data), mime


async def load_image_data(url=None, data=None, mime="image/jpeg", owner_id=None):
    if data is not None:
        return (await asyncio.to_thread(validate_image, data, mime))[:2]
    if not url:
        return None
    if url.startswith("/api/v1/products/images/") and owner_id:
        asset_id = uuid.UUID(url.removeprefix("/api/v1/products/images/"))
        return await asyncio.to_thread(read_image, owner_id, asset_id)
    if url.startswith("data:image/"):
        if len(url) > MAX_IMAGE_BYTES * 4 // 3 + 128:
            raise MediaError("Image data exceeds the size limit")
        header, encoded = url.split(",", 1)
        if not header.endswith(";base64"):
            raise MediaError("Only base64 image data is supported")
        try:
            raw = base64.b64decode(encoded, validate=True)
        except binascii.Error as exc:
            raise MediaError("Invalid image data") from exc
        return (await asyncio.to_thread(validate_image, raw, header[5:].split(";")[0]))[:2]
    raw, content_type = await fetch_remote_media(url, allowed_types={v[0] for v in FORMATS.values()}, limit=MAX_IMAGE_BYTES)
    return (await asyncio.to_thread(validate_image, raw, content_type))[:2]


class UploadBodyLimit:
    """Bound multipart bodies, including chunked uploads, before spooling all content."""
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        limits = {"/api/v1/products/extract-vision": FORM_LIMIT, "/api/v1/webhooks/tiktok/": 65536}
        if scope["type"] != "http" or scope.get("path") not in limits:
            return await self.app(scope, receive, send)
        limit = limits[scope["path"]]
        from fastapi import HTTPException
        from starlette.responses import JSONResponse
        length = dict(scope.get("headers", [])).get(b"content-length", b"")
        if length and (len(length) > 20 or not length.isdigit() or int(length) > limit):
            return await JSONResponse({"detail": "Upload body exceeds the size limit"}, status_code=413)(scope, receive, send)
        size = 0
        async def bounded_receive():
            nonlocal size
            message = await receive()
            size += len(message.get("body", b""))
            if size > limit:
                raise HTTPException(413, "Upload body exceeds the size limit")
            return message
        await self.app(scope, bounded_receive, send)
