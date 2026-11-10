"""Explicit bootstrap credentials; no default account or password."""
import os
from app.api.v1.auth import RegisterRequest


def bootstrap_credentials():
    email, password = os.getenv("TOKOAI_BOOTSTRAP_EMAIL", ""), os.getenv("TOKOAI_BOOTSTRAP_PASSWORD", "")
    if not email or len(password) < 12:
        raise RuntimeError("Set explicit TOKOAI_BOOTSTRAP_EMAIL and a strong TOKOAI_BOOTSTRAP_PASSWORD (12+ characters)")
    RegisterRequest(email=email, password=password)
    return email, password
