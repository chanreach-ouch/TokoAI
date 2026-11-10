import asyncio
import io
import socket
import uuid
from unittest.mock import AsyncMock, patch

import httpx
from PIL import Image
import pytest

from test_payments import api_client, auth_header, world
from app.config import settings
from app.services import media


def picture():
    output = io.BytesIO()
    Image.new("RGB", (8, 8), "red").save(output, format="PNG")
    return output.getvalue()


@pytest.mark.parametrize("method", ["get", "put"])
def test_persona_cross_tenant_and_staff_permissions(api_client, world, method):
    body = {"selling_signature_summary": "Changed"} if method == "put" else None
    target = f"/api/v1/seller/shops/{world.foreign_shop.id}/persona"
    call = lambda url, headers=None: api_client.request(method.upper(), url, json=body, headers=headers)
    assert call(target).status_code in {401, 403}
    assert call(target, auth_header(world.owner)).status_code == 404
    own = f"/api/v1/seller/shops/{world.shop.id}/persona"
    assert call(own, auth_header(world.staff, "AGENT")).status_code == 403
    # A stale OWNER claim cannot make a database AGENT a configuration owner.
    assert call(own, auth_header(world.staff)).status_code == 403
    world.owner.is_active = False
    assert call(own, auth_header(world.owner)).status_code == 403
    assert not world.db.added


def test_persona_owner_get_and_put_own_shop(api_client, world):
    world.db.commit = AsyncMock()
    url = f"/api/v1/seller/shops/{world.shop.id}/persona"
    headers = auth_header(world.owner)
    assert api_client.get(url, headers=headers).status_code == 200
    assert api_client.put(url, json={"selling_signature_summary": "Owner persona"}, headers=headers).status_code == 200
    assert api_client.get(url, headers=headers).json()["selling_signature_summary"] == "Owner persona"


def test_actual_file_size_limit_before_ai(api_client, world):
    with patch("app.api.v1.products.extract_vision_data") as vision:
        response = api_client.post("/api/v1/products/extract-vision", headers=auth_header(world.owner),
                                   files={"file": ("large.png", b"x" * (media.MAX_IMAGE_BYTES + 1), "image/png")})
    assert response.status_code == 413
    vision.assert_not_called()


@pytest.mark.parametrize("filename,mime,data", [
    ("../../app.py", "image/png", picture()),
    ("C:\\app.py", "image/png", picture()),
    ("evil.svg", "image/svg+xml", b"<svg/>"),
    ("fake.png", "image/png", b"not an image"),
    ("wrong.jpg", "image/jpeg", picture()),
    ("wrong.jpg", "image/png", picture()),
])
def test_bad_uploads_rejected_before_storage_and_ai(api_client, world, tmp_path, monkeypatch, filename, mime, data):
    monkeypatch.setattr(settings, "UPLOAD_ROOT", tmp_path / "private")
    with patch("app.api.v1.products.extract_vision_data") as vision:
        response = api_client.post("/api/v1/products/extract-vision", headers=auth_header(world.owner), files={"file": (filename, data, mime)})
    assert response.status_code == 422
    vision.assert_not_called()
    assert not (tmp_path / "private").exists()


def test_uploads_are_private_tenant_scoped_and_cannot_overwrite(api_client, world, tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "UPLOAD_ROOT", tmp_path / "private")
    with patch("app.api.v1.products.extract_vision_data", return_value={"name": "Product"}):
        first = api_client.post("/api/v1/products/extract-vision", headers=auth_header(world.owner), files={"file": ("same.png", picture(), "image/png")})
        second = api_client.post("/api/v1/products/extract-vision", headers=auth_header(world.owner), files={"file": ("same.png", picture(), "image/png")})
    assert first.status_code == second.status_code == 200
    url = first.json()["image_url"]
    assert url != second.json()["image_url"]
    assert api_client.get(url).status_code in {401, 403}
    assert api_client.get(url, headers=auth_header(world.other)).status_code == 404
    own = api_client.get(url, headers=auth_header(world.owner))
    assert own.status_code == 200 and own.headers["cache-control"] == "private, no-store"
    assert api_client.get(url, headers=auth_header(world.staff, "AGENT")).status_code == 200
    files = list((tmp_path / "private" / str(world.owner.id)).iterdir())
    assert len(files) == 2 and all(f.name != "same.png" for f in files)
    asset = uuid.UUID(url.rsplit("/", 1)[-1])
    before = files[0].read_bytes()
    with patch.object(media.uuid, "uuid4", return_value=asset), pytest.raises(FileExistsError):
        media.store_image(world.owner.id, picture(), "image/png", "same.png")
    assert files[0].read_bytes() == before
    assert api_client.get("/static/uploads/same.png").status_code == 404


def test_symlink_storage_directory_is_rejected(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "UPLOAD_ROOT", tmp_path)
    with patch.object(media.Path, "is_symlink", return_value=True), pytest.raises(media.MediaError):
        media.store_image(uuid.uuid4(), picture(), "image/png", "product.png")
    assert not list(tmp_path.rglob("*.png"))


def test_upload_size_limits_and_pixel_bombs(api_client, world, monkeypatch):
    monkeypatch.setattr(media, "MAX_IMAGE_BYTES", 64)
    response = api_client.post("/api/v1/products/extract-vision", headers={**auth_header(world.owner), "Content-Length": str(media.FORM_LIMIT + 1)}, content=b"x")
    assert response.status_code == 413
    with pytest.raises(media.MediaError):
        media.validate_image(b"x" * 65, "image/png")
    monkeypatch.setattr(media, "MAX_IMAGE_BYTES", 1024)
    monkeypatch.setattr(media, "MAX_PIXELS", 1)
    with pytest.raises(media.MediaError):
        media.validate_image(picture(), "image/png")


@pytest.mark.asyncio
async def test_chunked_multipart_body_limit():
    result = []
    async def receive(): return {"type":"http.request", "body": b"x" * (media.FORM_LIMIT + 1)}
    async def send(message): result.append(message)
    async def consumer(scope, receive, send):
        from fastapi import HTTPException
        with pytest.raises(HTTPException) as error:
            await receive()
        assert error.value.status_code == 413
    await media.UploadBodyLimit(consumer)({"type":"http", "path":"/api/v1/products/extract-vision", "headers": []}, receive, send)


def test_reencoding_strips_trailing_payload_and_rejects_animation():
    raw = picture()
    clean, _, _ = media.validate_image(raw + b"SECRET-TRAILING-PAYLOAD", "image/png", "image.png")
    assert b"SECRET-TRAILING-PAYLOAD" not in clean
    out = io.BytesIO()
    image = Image.new("RGB", (8, 8))
    image.save(out, format="PNG", save_all=True, append_images=[Image.new("RGB", (8, 8), "red")])
    with pytest.raises(media.MediaError):
        media.validate_image(out.getvalue(), "image/png", "animated.png")


@pytest.mark.parametrize("url", ["file:///etc/passwd", "http://127.0.0.1/a", "https://unapproved.invalid/a", "https://user:password@approved.invalid/a", "https://approved.invalid:8080/a"])
@pytest.mark.asyncio
async def test_remote_urls_fail_closed_without_network(monkeypatch, url):
    monkeypatch.setattr(settings, "MEDIA_ALLOWED_HOSTS", ["approved.invalid"])
    with patch.object(asyncio.get_running_loop(), "getaddrinfo", new_callable=AsyncMock) as dns:
        with pytest.raises(media.MediaError):
            await media.fetch_remote_media(url, allowed_types={"image/png"}, limit=100)
    dns.assert_not_called()


@pytest.mark.parametrize("address", ["127.0.0.1", "169.254.169.254", "10.0.0.1", "::1", "fd00::1", "64:ff9b::7f00:1", "224.0.0.1", "ff0e::1"])
@pytest.mark.asyncio
async def test_approved_host_cannot_resolve_to_internal_address(monkeypatch, address):
    monkeypatch.setattr(settings, "MEDIA_ALLOWED_HOSTS", ["approved.invalid"])
    answer = [(socket.AF_INET, socket.SOCK_STREAM, 6, "", (address, 443))]
    with patch.object(asyncio.get_running_loop(), "getaddrinfo", AsyncMock(return_value=answer)):
        with pytest.raises(media.MediaError):
            await media.fetch_remote_media("https://approved.invalid/a", allowed_types={"image/png"}, limit=100)


@pytest.mark.parametrize("mode", ["ok", "redirect", "oversize", "encoding"])
@pytest.mark.asyncio
async def test_remote_fetch_pins_dns_and_bounds_response(monkeypatch, mode):
    monkeypatch.setattr(settings, "MEDIA_ALLOWED_HOSTS", ["approved.invalid"])
    answer = [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", 443))]
    def handler(request):
        assert request.url.host == "93.184.216.34"
        assert request.headers["host"] == "approved.invalid"
        assert request.extensions["sni_hostname"] == "approved.invalid"
        headers = {"content-type": "image/png"}
        if mode == "encoding": headers["content-encoding"] = "br"
        if mode == "redirect": return httpx.Response(302, headers={"location": "https://127.0.0.1"})
        return httpx.Response(200, headers=headers, content=b"x" * (11 if mode == "oversize" else 3))
    original = httpx.AsyncClient
    def client(**kwargs): return original(transport=httpx.MockTransport(handler), **kwargs)
    with patch.object(asyncio.get_running_loop(), "getaddrinfo", AsyncMock(return_value=answer)), patch.object(media.httpx, "AsyncClient", client):
        if mode == "ok":
            data, mime = await media.fetch_remote_media("https://approved.invalid/a", allowed_types={"image/png"}, limit=10)
            assert data == b"xxx" and mime == "image/png"
        else:
            with pytest.raises(media.MediaError):
                await media.fetch_remote_media("https://approved.invalid/a", allowed_types={"image/png"}, limit=10)


@pytest.mark.asyncio
async def test_local_paths_and_foreign_internal_assets_are_never_model_inputs(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "UPLOAD_ROOT", tmp_path)
    with pytest.raises(media.MediaError):
        await media.load_image_data(str(tmp_path / "private-key"))
    owner, foreign = uuid.uuid4(), uuid.uuid4()
    asset, _, _ = media.store_image(owner, picture(), "image/png", "product.png")
    with pytest.raises(FileNotFoundError):
        await media.load_image_data(f"/api/v1/products/images/{asset}", owner_id=foreign)
