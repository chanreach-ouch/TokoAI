"""Check native dependencies inside the production image, without any I/O providers."""
import bz2
import ctypes
import importlib
import importlib.metadata
import io
import json
import lzma
from pathlib import Path
import sqlite3
import ssl
import subprocess
import sys

REQUIRED_IMPORTS = ("asyncpg", "psycopg2", "greenlet", "grpc", "google.genai", "pgvector.sqlalchemy", "cffi")


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def check_extension_closure(roots, optional_gui_root=None, python_loader=False):
    """Reject empty/missing inventories and failed/timeout linker diagnostics."""
    checked = set()
    for root in roots:
        require(root.is_dir(), "Expected native extension directory is missing")
        for path in root.rglob("*.so*"):
            # Official Python slim deliberately excludes tkinter's GUI libraries
            # from dependency retention. This is not a server/API/OCR dependency.
            if optional_gui_root == root and path.name.startswith("_tkinter."):
                continue
            if not path.is_file():
                continue
            resolved = path.resolve()
            require(resolved.is_relative_to(root.resolve()), "Native extension escapes its directory")
            if resolved in checked:
                continue
            # musl's standalone ldd has no embedding Python symbol namespace.
            # A fresh Python loader resolves every dependency with RTLD_NOW;
            # missing libraries/symbols still fail, rather than ignoring ldd text.
            command = ([sys.executable, "-c", "import ctypes,sys;ctypes.CDLL(sys.argv[1])", str(path)]
                       if python_loader else ["ldd", str(path)])
            result = subprocess.run(command, capture_output=True, timeout=10)
            if result.returncode or b"not found" in result.stdout + result.stderr:
                raise RuntimeError("A runtime native library dependency is unresolved or could not be verified")
            checked.add(resolved)
    require(bool(checked), "Native extension inventory is empty")
    return len(checked)


def main():
    if sys.version_info[:2] != (3, 12) or sys.platform != "linux":
        raise RuntimeError("The runtime compatibility probe requires Linux Python3.12")
    for name in REQUIRED_IMPORTS:
        importlib.import_module(name)
    # pgvector0.5 no longer requires NumPy; test the actual SQLAlchemy/list path.
    from pgvector.sqlalchemy import Vector
    encoded = Vector(3).bind_processor(None)([1.0, 2.0, 3.0])
    require(json.loads(encoded) == [1.0, 2.0, 3.0], "Vector adapter compatibility failed")
    ssl.create_default_context()
    require(bool(ctypes.CDLL(None)), "Native process symbols are unavailable")
    connection = sqlite3.connect(":memory:")
    try:
        require(connection.execute("select 1").fetchone() == (1,), "SQLite compatibility failed")
    finally:
        connection.close()
    require(bz2.decompress(bz2.compress(b"fixture")) == b"fixture", "bz2 compatibility failed")
    require(lzma.decompress(lzma.compress(b"fixture")) == b"fixture", "lzma compatibility failed")
    from PIL import Image
    for fmt in ("PNG", "JPEG", "WEBP"):
        stream = io.BytesIO()
        Image.new("RGB", (8, 8), color="white").save(stream, format=fmt)
        stream.seek(0)
        with Image.open(stream) as decoded:
            decoded.load()
            require(decoded.size == (8, 8), "Image codec round-trip failed")
    # Verify the installed extension closure, not only importable top-level modules.
    roots = [Path("/opt/venv/lib/python3.12/site-packages"), Path("/usr/local/lib/python3.12/lib-dynload")]
    musl = any(Path("/lib").glob("ld-musl-*.so.1"))
    checked = check_extension_closure(roots, optional_gui_root=roots[1], python_loader=musl)
    return {"python": sys.version.split()[0], "native_libraries_checked": checked,
            "image_codecs": ["PNG", "JPEG", "WEBP"], "database_and_sdk_imports": True,
            "vector_adapter_roundtrip": True,
            "dependency_checker": "python-dlopen-RTLD_NOW" if musl else "ldd",
            "optional_gui_not_provided": ["tkinter (official slim image policy)"],
            "installed_packages": sorted((d.metadata["Name"], d.version) for d in importlib.metadata.distributions())}


if __name__ == "__main__":
    print(json.dumps(main()))
