"""Full public-schema archives must restore without cleaning existing resources."""

import pytest

from app.ops.backup import disposable_restore_list


def test_skip_only_duplicate_public_namespace_preserving_business_and_extension_entries():
    listing = b"""; Archive inventory
6; 2615 2200 SCHEMA - public fixture_admin
8; 2615 3000 SCHEMA - public_extra fixture_admin
10; 3079 4000 EXTENSION - vector
11; 0 0 COMMENT - SCHEMA public fixture_admin
22; 1259 5000 TABLE public orders fixture_admin
23; 0 5000 TABLE DATA public orders fixture_admin
24; 1259 5001 TABLE public outbound_messages fixture_admin
25; 0 5001 TABLE DATA public outbound_messages fixture_admin
"""
    plan = disposable_restore_list(listing)
    assert plan == listing.replace(b"6; 2615 2200 SCHEMA - public fixture_admin\n", b"")
    for entry in [
        b"TABLE DATA public orders",
        b"TABLE DATA public outbound_messages",
        b"EXTENSION - vector",
        b"SCHEMA - public_extra",
    ]:
        assert entry in plan


@pytest.mark.parametrize(
    "listing",
    [None, "not bytes", b"x" * (8 * 1024 * 1024 + 1), b"\xff"],
    ids=["missing", "wrong-type", "oversized", "invalid-utf8"],
)
def test_invalid_archive_inventory_fails_before_new_database_creation(listing):
    with pytest.raises((ValueError, UnicodeError)):
        disposable_restore_list(listing)
