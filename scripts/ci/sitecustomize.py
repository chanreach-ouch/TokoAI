"""Synthetic Python processes only: deny network outside the new data namespace."""
import os
import socket

INSTALLED = False
if os.environ.get("TOKOAI_CI_NETWORK") == "1":
    allowed = {"127.0.0.1", "::1", os.environ["TOKOAI_CI_PG_IP"]}
    resolve = socket.getaddrinfo
    connect = socket.socket.connect
    connect_ex = socket.socket.connect_ex

    def guarded_resolve(host, *args, **kwargs):
        name = host.decode() if isinstance(host, bytes) else host
        if name not in allowed | {"localhost", "postgres", None}:
            raise PermissionError("Synthetic validation denied external DNS")
        result = resolve(host, *args, **kwargs)
        if any(item[4][0] not in allowed for item in result):
            raise PermissionError("Synthetic validation denied external address")
        return result

    def check(sock, address):
        if sock.family in (socket.AF_INET, socket.AF_INET6) and address[0] not in allowed:
            raise PermissionError("Synthetic validation denied external TCP")

    def guarded_connect(sock, address):
        check(sock, address)
        return connect(sock, address)

    def guarded_connect_ex(sock, address):
        check(sock, address)
        return connect_ex(sock, address)

    socket.getaddrinfo = guarded_resolve
    socket.socket.connect = guarded_connect
    socket.socket.connect_ex = guarded_connect_ex
    INSTALLED = True
