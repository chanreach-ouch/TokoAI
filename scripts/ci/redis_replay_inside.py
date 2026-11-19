"""Pure synthetic raw/ARQ persistence and negative ACL tests; no business jobs."""
import asyncio
import json
import os
import sys

from arq import Retry, create_pool
from arq.connections import RedisSettings
from arq.worker import Worker
import redis.asyncio as redis
from redis.exceptions import AuthenticationError, NoPermissionError


def require_default(acl):
    if "off" not in acl["flags"] or acl["commands"] or acl.get("categories") != ["-@all"] or acl["keys"] or acl.get("channels"):
        raise RuntimeError("Default ACL is not disabled and permissionless")


def require_denial(decision):
    if decision == "OK":
        raise RuntimeError("Service admin command allowed")
    if not isinstance(decision, str) or "no permissions" not in decision.lower():
        raise RuntimeError("Unrecognized ACL denial response")


async def echo(ctx, value):
    if value == "pending":
        await ctx["redis"].incr("replay:executions")
    return value


async def retry(ctx):
    if ctx["job_try"] < 2:
        raise Retry(defer=0.1)
    return "retried"


async def main():
    if os.getenv("APP_ENV") != "test" or os.getenv("TOKOAI_SYNTHETIC_ONLY") != "1":
        raise RuntimeError("Synthetic mode required")
    phase = sys.argv[1]
    pool = await create_pool(RedisSettings.from_dsn(os.environ["REDIS_URL"]))
    inspection = redis.from_url(os.environ["OPS_REDIS_URL"], decode_responses=True)
    summary = {"phase": phase}
    try:
        acl = await inspection.acl_getuser("default")
        require_default(acl)
        anonymous = redis.Redis(host="127.0.0.1", port=6379)
        try:
            try:
                await anonymous.ping()
            except AuthenticationError:
                summary["anonymous_denied"] = True
            else:
                raise RuntimeError("Anonymous access succeeded")
        finally:
            await anonymous.aclose()
        if os.environ["POLICY"] == "restricted":
            if await inspection.execute_command("ACL", "DRYRUN", "fixture", "PING") != "OK":
                raise RuntimeError("Inspection DRYRUN permission not verified")
            for command in [("config", "get", "dir"), ("acl", "list"), ("flushall",), ("flushdb",), ("shutdown",), ("module", "list"), ("client", "list"), ("vcard", "replay:unused")]:
                try:
                    decision = await inspection.execute_command("ACL", "DRYRUN", "fixture", *command)
                except NoPermissionError:
                    pass
                else:
                    require_denial(decision)
            for command in [("CONFIG", "GET", "dir"), ("ACL", "LIST")]:
                try:
                    await pool.execute_command(*command)
                except NoPermissionError:
                    pass
                else:
                    raise RuntimeError("Direct service admin access succeeded")
            disabled = redis.Redis(host="127.0.0.1", username="default", password="synthetic-invalid-password")
            try:
                try:
                    await disabled.ping()
                except AuthenticationError:
                    pass
                else:
                    raise RuntimeError("Disabled default account authenticated")
            finally:
                await disabled.aclose()
            summary["service_admin_commands_denied"] = True
            summary["default_auth_rejected"] = True
        info = await inspection.info("persistence")
        if info["aof_enabled"] != 1 or info["aof_last_write_status"] != "ok":
            raise RuntimeError("AOF persistence unhealthy")
        server = await inspection.info("server")
        summary.update(redis_version=server["redis_version"], aof_enabled=True, default_off_no_permissions=True)
        modules = await inspection.info("modules")
        names = sorted(m["name"] for m in modules.get("modules", []))
        # Released Redis8 core unconditionally registers INCLUDE_VEC_SETS in
        # moduleLoadInternalModules(). Its commands remain denied to our user.
        external = [name for name in names if name != "vectorset"]
        if os.environ["POLICY"] == "restricted" and external:
            raise RuntimeError("Unrequested external Redis modules were loaded")
        summary.update(loaded_modules=names, external_modules_loaded=external)
        if phase == "before":
            if await pool.dbsize() != 0:
                raise RuntimeError("Replay server was not empty")
            await pool.set("replay:standalone", "synthetic", ex=3600)
            await pool.zadd("replay:standalone-zset", {"synthetic": 1})
            async with pool.pipeline(transaction=True) as transaction:
                transaction.psetex("replay:transaction", 3600000, "synthetic")
                transaction.zadd("replay:transaction-zset", {"synthetic": 1})
                await transaction.execute()
            job = await pool.enqueue_job("echo", "pending", _job_id="replay-pending", _queue_name="replay:queue")
            if not job or not await pool.exists("arq:job:replay-pending") or await pool.zcard("replay:queue") != 1:
                raise RuntimeError("Pending ARQ fixture was not saved")
            if await pool.exists("replay:transaction", "replay:transaction-zset") != 2:
                raise RuntimeError("Raw transaction did not commit")
            summary.update(raw_transaction_written=True, pending_job_written=True, pending_ttl=await pool.ttl("arq:job:replay-pending"))
        else:
            summary.update(standalone_survived=await pool.get("replay:standalone") == b"synthetic" and await pool.zscore("replay:standalone-zset", "synthetic") == 1,
                           transaction_survived=await pool.get("replay:transaction") == b"synthetic" and await pool.zscore("replay:transaction-zset", "synthetic") == 1,
                           transaction_ttl=await pool.ttl("replay:transaction"),
                           pending_job_survived=bool(await pool.exists("arq:job:replay-pending")) and await pool.zcard("replay:queue") == 1)
            if not summary["standalone_survived"] or not summary["transaction_survived"] or not summary["pending_job_survived"] or not 0 < summary["transaction_ttl"] <= 3600:
                summary["blocked"] = True
                print(json.dumps(summary), flush=True)
                return 1
            if await pool.enqueue_job("echo", "pending", _job_id="replay-pending", _queue_name="replay:queue") is not None:
                raise RuntimeError("Duplicate pending job accepted")
            retried = await pool.enqueue_job("retry", _queue_name="replay:queue")
            worker = Worker([echo, retry], redis_pool=pool, queue_name="replay:queue", burst=True, handle_signals=False,
                            poll_delay=0.05, keep_result=60, max_jobs=1)
            try:
                async with asyncio.timeout(20):
                    await worker.async_run()
                if await pool.get("replay:executions") != b"1" or worker.jobs_failed or worker.jobs_complete != 2 or worker.jobs_retried != 1:
                    raise RuntimeError("ARQ completion/retry counts failed")
                if await retried.result(timeout=3) != "retried":
                    raise RuntimeError("ARQ retry result failed")
                if await pool.enqueue_job("echo", "pending", _job_id="replay-pending", _queue_name="replay:queue") is not None:
                    raise RuntimeError("Completed fixture duplicate accepted")
                summary.update(pending_executed_once=True, duplicate_rejected=True, retry_verified=True, blocked=False)
            finally:
                await worker.close()
        print(json.dumps(summary), flush=True)
        return 0
    finally:
        await inspection.aclose()
        await pool.aclose()


if __name__ == "__main__":
    try:
        raise SystemExit(asyncio.run(main()))
    except Exception as error:
        print(json.dumps({"phase": sys.argv[1], "error_type": type(error).__name__, "reason": str(error) if type(error) is RuntimeError else "withheld", "blocked": True}))
        raise SystemExit(1) from None
