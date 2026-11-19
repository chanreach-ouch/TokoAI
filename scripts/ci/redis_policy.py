"""Explicit service commands; disabled default user never gains permissions."""
import hashlib
import re

BASELINE = "redis@sha256:7b1753b4c5ad8458906c272a8132b8c15f5557b000379eb115fb239706a384b7"
FIXED = "redis:8.4.8-alpine@sha256:35b3979c49e47dd206645bf8416fad4f93dd7527f925a6426a2594cf16bf6e63"
COMMANDS = (
    "ping", "echo", "select", "quit", "hello", "client|setinfo", "client|setname",
    "get", "mget", "set", "setnx", "setex", "psetex", "del", "exists", "expire", "pexpire", "ttl", "pttl",
    "incr", "incrby", "decr", "decrby", "multi", "exec", "discard", "watch", "unwatch",
    "zadd", "zcard", "zscore", "zrange", "zrangebyscore", "zrem", "zremrangebyscore", "zincrby",
    "rpush", "lpush", "lrange", "llen", "lpop", "ltrim", "scan", "keys",
    "eval", "evalsha", "script|load", "script|exists", "info", "dbsize",
)


def app_acl(username, password):
    if not re.fullmatch(r"[a-z][a-z0-9_]{0,31}", username) or username == "default" or len(password) < 32:
        raise ValueError("Explicit named service user and strong generated credential required")
    digest = hashlib.sha256(password.encode()).hexdigest()
    return "user default reset off\nuser " + username + " reset on #" + digest + " ~* -@all " + " ".join("+" + c for c in COMMANDS) + "\n"


def operator_acl(password):
    if len(password) < 32:
        raise ValueError("Generated inspection credential required")
    return "user inspection reset on #" + hashlib.sha256(password.encode()).hexdigest() + " ~* -@all +ping +info +acl|getuser +acl|dryrun\n"
