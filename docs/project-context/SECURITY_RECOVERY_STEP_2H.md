# Security recovery Step 2H: fresh isolated synthetic environment

Completed 2026-11-11, Asia/Bangkok; work began November 10. Branch
`feature/v7-development`, unchanged checkpoint
`2e3cf1741342ecc17ffe83466f8a15e8f7ef93ab`.

**Fresh disposable infrastructure is created and verified.** PostgreSQL
16.15/pgvector 0.8.6 and Redis 7.4.12 run with new volumes and independently
generated test credentials, no published ports and restart=no. The current
source migrated the empty new database through `20261109_0006`; generated
fixtures contain two synthetic owners with one shop each and AI paused.
Final Linux/container regression run: **296 passed, zero failed/errors/skips**.

The original five containers remain stopped/restart=no; no original volume was
mounted, queried, copied or migrated. Legacy data remains **potentially sensitive
or mixed**, with backup, credential and schema recovery obligations unchanged.
This is an isolated test environment, not an application deployment or approval
to start Batch 7.

## Preflight and configuration provenance

- Local Docker context `desktop-linux` was verified. All 18 pre-existing
  containers matched the retained baseline and were stopped. All five original
  TokoAI services had restart=no, and no running container consumed either
  original volume. Existing names were checked for collisions before creation.
- Eight existing Docker networks and 24 existing volumes were inventoried using
  metadata only. No original filesystem contents, customer records, retained
  test data or database secrets were opened. Native Windows PostgreSQL 17 was
  identified separately from Docker PostgreSQL 16.
- Approximately 26.47 GiB free on C: passed a conservative 8 GiB incremental
  test-environment budget plus 4 GiB remaining headroom. Final free space is
  approximately 23.50 GiB. This budget is for fresh synthetic infrastructure;
  it does not replace Step 2E's original-data recovery storage requirements.
- A curated 107-file source/configuration manifest copied current app,
  migrations and tracked test Python files plus minimal build inputs. It
  excluded `.env`, Git metadata, uploads, media, old container files, retained
  fixtures and provider configuration. Application/migration/test source hashes
  still match the workspace. The unused static URL was removed only from the
  disposable copy of `alembic.ini`; migration code reads explicit test settings.
- PG, Redis, JWT, webhook and metrics credentials were independently generated
  with `secrets.token_urlsafe(48)`. No old environment file was loaded or copied.
  Provider access tokens are empty; the model key and merchant identifier are
  explicit synthetic non-provider placeholders. No live integration was enabled.
- `APP_ENV=test`, `TOKOAI_KEEP_TEST_SCHEMAS=1`, generated explicit URLs and
  per-run identity/egress guards are required. No recreate/legacy seed script ran.

### Private test artifacts

Task-owned root, ignored by Git:

```text
C:\Users\Chanreach\Documents\TokoAI\.venv\tokoai-syn-2h-ffc8fb8016a3
```

Only this new directory's ACL was changed: inheritance disabled; FullControl
for the current operator, SYSTEM and built-in Administrators only. Read-back
verified exactly those three rules. Parent/global permissions were not changed.
`private/` contains generated configuration; `context/` contains curated source;
`results/` contains private initialization, JUnit, runner and build evidence.
No credential values, password hashes or fixture records are included here.

C: and Docker backing storage remain unencrypted. This destination is approved
only for newly generated synthetic data and disposable credentials. It is not
suitable for the retained legacy clone/backup. Docker/host administrators remain
trusted and can inspect container environment credentials; no host-wide access
policy was modified. Do not copy this private directory into Git/build contexts
or add actual secrets/customer data to it.

## Exact new resources

All carry `io.tokoai.synthetic.run=1e751f0fd1f2445f81da0f6a8b4649b0`,
`io.tokoai.synthetic.only=true` and project
`tokoai-syn-2h-ffc8fb8016a3` labels.

| Resource | Exact identity | Final state |
|---|---|---|
| PostgreSQL | `tokoai-syn-2h-ffc8fb8016a3-postgres` | Running; restart=no |
| Redis | `tokoai-syn-2h-ffc8fb8016a3-redis` | Running; restart=no |
| Regression runner | `tokoai-syn-2h-ffc8fb8016a3-runner` | Exited 0; restart=no |
| PG volume | `tokoai-syn-2h-ffc8fb8016a3-pgdata` | New local Linux volume, attached only to new PG |
| Redis volume | `tokoai-syn-2h-ffc8fb8016a3-redisdata` | New local Linux volume, attached only to new Redis |
| Private network | `tokoai-syn-2h-ffc8fb8016a3-private` | New bridge, Internal=true |

Full immutable IDs:

```text
PostgreSQL 5342d261a95d48d5c3635440c00b2c205dd33b7e73c1cb7775268513dbae0e56
Redis      2aea74ce9e305cd22b2b5e32a7cba50cbfec13e3969ad47d3bd3b7cc1f457adc
Runner     a9ad775dec7e3e469cbc4728b70bb0db2780238d65872904896395c0569b6379
Network    fbf0ef407a6c3314e04baa2542ddd51980c4759fc7be74a05e88df01749cd7a2

PG image
sha256:ccc6e83d6e35e931dc7c5def2022729d5a6c370318d099181995567ff1fb4d6b
Redis image
sha256:7b1753b4c5ad8458906c272a8132b8c15f5557b000379eb115fb239706a384b7
Final Python 3.12 runner image
sha256:518334fdbdeffbd432a95edf137c6490764cfd8f126111ebf7dc923238c49747
Python base repository digest
python@sha256:5e2bdb1b0d542d5039cffb8181c65930093949194a65c365dfb1b0fe13a4fa5b
```

Reusing the verified official PG binary image does not reuse its old container,
volume, configuration or credentials. No old application image was used.
Both new volumes were created at `2026-11-10T16:58:08Z`.

### Network and process isolation

PG owns the sole endpoint on the new Internal=true bridge (observed
`172.23.0.2`). Redis and the runner share **only this new PG container's network
namespace**. Thus localhost in tests reaches the new PG/Redis, preserving existing
strict localhost/dedicated-database fixture guards without a host port or a
connection to native Windows PostgreSQL. This deliberate test topology does not
reuse the old `tokoai_default` network.

All three have no port bindings, no privileged flag, no Docker socket, no
volumes-from/links and restart=no. Only PG/Redis mount their respective new data
volumes. The non-root runner has a read-only root, all capabilities dropped,
no-new-privileges, bounded resources/tmpfs and only its new results directory
mounted writable. Official database initialization uses its normal container
permissions with no-new-privileges and resource limits.

A test-only `sitecustomize.py` rejects Python DNS/TCP access outside the new PG
address and namespace loopback. It is inherited by the mocked ARQ subprocess;
the guard's refusal of an external reserved `.invalid` name was checked before
running work. The internal bridge provides a separate network control. These
checks do not certify isolation from a malicious Docker administrator or all host
forwarding paths. No external reachability probing was performed.

## Database initialization and synthetic fixtures

The runner authenticated to the exact new server/role and verified **zero
user-created database objects** before invoking current
`python -m app.ops.bootstrap_test`. Reviewed Alembic revisions ran normally;
no adoption stamp was used for initialization. The resulting schema has head
`20261109_0006`, 18 application tables plus `alembic_version`, and vector 0.8.6.
All 18 application tables were empty before fixture generation.

Two independently generated `@example.invalid` owners and shops were inserted
under `APP_ENV=test`, with generated unretained passwords, role OWNER, active
accounts and `ai_enabled=false`. One shop per owner was verified. No legacy
seed script, fixture export or original Redis job was used.

Final database layout on **the new server only**:

| Database | Purpose | Verification |
|---|---|---|
| `tokoai_synthetic_fixture_test` | Migrated application fixture database | Head 0006, 19 public tables, two synthetic owners/two shops, AI paused |
| `tokoai_payment_test` | Dedicated regression database | Public has zero tables; 127 newly generated test schemas retained |

The first run used `tokoai_payment_test` for both roles. After verifying no
connections to that new database, it was renamed to
`tokoai_synthetic_fixture_test`, preserving all generated data/evidence. A second
empty `tokoai_payment_test` was created from template0 on the same new server.
No database was overwritten/dropped and no original server was contacted.
The first run's test schemas are also retained in the renamed database.

Fresh Redis initially had zero DB15 keys. Final application DB0 has zero keys;
DB15 has one retained synthetic fixture marker. Default unauthenticated access
is rejected; the new fixture ACL requires its independent random credential.
AOF is enabled and last-write status is OK; RDB status is OK. No Redis restart
or persistence crash rehearsal was performed in this step.

`fixture_admin` is the new PostgreSQL bootstrap superuser, required for these
disposable DDL/extension fixtures. It is test-only and is not evidence of a
least-privilege production application role. No native or legacy role changed.

## Tests and corrections

Final command inside the isolated Linux runner:

```text
python -m pytest <26 selected tests/test_*.py files> -v -p no:cacheprovider --junitxml=/results/pytest-final.xml
```

**296 passed, zero failures/errors/skips, 215.401 seconds.**

| Coverage group | Passed |
|---|---:|
| Authoritative auth, auth migrations, browser sessions/CSRF/revocation, tenant identity | 34 |
| Automation policy changes, takeover and current permissions | 23 |
| Orders/inventory, checkout and variants | 56 |
| Payment authorization/settlement and KHQR validation | 54 |
| Durable messaging/webhooks, real Redis limits/debounce, actual ARQ crash recovery | 32 |
| Manual fulfillment/COD and PostgreSQL guards | 27 |
| Merchant reporting/consultant | 18 |
| Private media/security | 33 |
| Operations | 5 |
| RAG unit test | 1 |
| Alembic schema reconciliation/base and incremental upgrades | 13 |

Meaningful exercised cases include concurrent checkout without overselling,
duplicate checkout/cancellation, cancellation versus settlement, exact stock
restoration, cross-shop/staff denial, stale roles, suspended accounts, CSRF and
session revocation, duplicate inbound events, lost Redis notifications,
disabled adapters, policy changes before dispatch and crash-to-owner-review
without model/business replay. The real ARQ child uses an injected generator and
unique synthetic queue; the test intentionally kills only that child. No live
application worker/server or provider interaction was started.

Additional final container checks: **pip check passes; 103 Python files parse;
SQLAlchemy 2.0.54 is installed**; both new databases/Redis respond with generated
credentials and correct aggregate identities. Final original/resource checks pass.

Corrections and initial failures are retained rather than hidden:

1. New-directory ACL setup initially failed to map textual SIDs before any
   secrets were written. Explicit SID objects fixed the task-owned directory.
2. Unlocked requirements initially resolved SQLAlchemy 2.1.8. That image did not
   run migrations/tests. The disposable image was rebuilt with 79 constraints
   from the already tested environment, including SQLAlchemy 2.0.54. Repository
   requirements were not changed; a complete reproducible dependency lock is
   still a development follow-up.
3. An identity assertion compared `inet_server_addr()::text` (CIDR notation) to
   an address. A new-server-only metadata check verified the empty target;
   using `host(inet_server_addr())` fixed the fixture harness before migration.
4. Initial full run: **283 passed, 13 failed, zero skips**. Twelve failures were
   migration-fixture/public-schema interference; one KHQR checksum test lacked
   an explicit synthetic merchant value. Separating the two new databases and
   setting a synthetic non-bank identifier fixed test configuration. No
   application, migration or repository test source/guard was changed.

Only two owned exited diagnostic runners were removed without force/-v after
their private results were retained. A final aggregate/syntax verifier
`e67cce0877c78aa298e1fb017cd01892041923e18911fb85326d8282028ae11b`
exited 0 and was similarly removed. Final runner remains exited 0.

Not run: `test_backup_rehearsal.py` (backup/rehearsal outside this step's scope),
the repository/Git-dependent `test_simulator_security.py` (not copied into the
curated context), frontend/browser suites, the full Compose application stack,
remote CI or live provider tests. These exclusions are distinct from pytest
skips. The unsafe root-level live-AI script was never included. Linux/container
PG, Redis, Python build and backend tests are now verified; this is not full
frontend/container/deployment readiness.

## Preservation evidence and remaining limits

Final Docker snapshot: `2026-11-10T17:16:16.690695Z` / November 11 00:16:16
Bangkok. Native-service/listener/WSL recheck: 00:14:47 Bangkok.

- All **18 pre-existing container records** match the preflight snapshot,
  including image IDs, state/timestamps, policies, mounts and network names.
  The original five remain stopped/restart=no, including PostgreSQL
  `3e601f38083339943df3b084bcb84f8e3bed9fb508446151d883a0b02cc4e857`
  and Redis
  `fa8c5109f95eaeaf4aff0c2b60c897143a696078b2cb81e7a32f1105eda45e95`.
- Original `tokoai_postgres_data` / `tokoai_redis_data` metadata and their mount
  references are identical. No active source-volume consumer exists. Original
  filesystem contents were neither accessed nor hashed, so byte-level equality
  is not claimed from metadata alone.
- Original network
  `1d443d45adb642f8491f57b98e7fdc0161029c9dddae0e38d93ede3a846da0c5`
  remains unchanged with zero active endpoints. All eight original network
  identities/configuration and all 24 original volume-list metadata entries
  match; label serialization order was normalized for comparison. The only
  additions are one network, two volumes and three retained new containers.
- All 13 unrelated containers are unchanged. Native PostgreSQL service PID
  5576 and pgAgent PID 6872 remain running/Auto; native postgres PID 6416 still
  owns IPv4/IPv6 wildcard 5432. No host 6379/3000/8000 listener appeared. WSL
  Ubuntu/docker-desktop state is unchanged. This does not resolve native-service
  exposure or the earlier firewall/WSL forwarding uncertainty.
- Branch/HEAD and all source manifest hashes are unchanged. No legacy
  credential/account/session/schema change, original backup, firewall/host
  setting change, deployment, commit/push/history rewrite or Batch 7 work ran.

Sanitized ownership/preservation evidence is retained under ignored
`.venv/security-step2h-{plan,before,after,resource-inventory,host-before,host-after,verification}.json`.
Private detailed JUnit/initialization/postcheck logs remain under the protected
root above. Ignored `step2h_*` helpers record the concrete setup and verification
operations; they are not general production provisioning tools.

Repository document changes in this step: this new report, `CURRENT_STATE.md`,
`CONTEXT_INDEX.md`, `SECURITY_RECOVERY_PLAN.md`, `OPERATIONS_RUNBOOK.md`,
`TECHNICAL_AUDIT.md` and `DEVELOPMENT_GUIDELINES.md`. Earlier uncommitted simulator
remediation and other recovery documents are preserved. Product source,
repository tests, migration revisions, dependencies and Docker/CI/Compose
configuration were not edited. Documentation/link/source-manifest checks and
`git diff --check` pass; Git reports only its existing LF/CRLF conversion notices.

## Next development step and operating constraints

The independent synthetic test track is ready for a separately authorized next
development batch. Obtain the Batch 7 scope/approval before beginning it. Keep
the legacy recovery track separate: original backup still requires verified
encrypted storage and the agreed controls, followed by explicitly scoped real
credential/account/schema recovery. This step resolves neither historical
credential exposure nor unknown remote/provider usage.

Leave the new PG/Redis running privately with restart=no and the runner exited;
do not publish ports or connect default/root `.env`/Compose to this environment.
Images/source are a frozen checkpoint of this run, not a hot-mounted app.
Do not restart either initializer or the tests-only command blindly: their
empty-database gates are intentionally one-shot. Future code validation needs a
reviewed rebuilt runner and fresh generated regression schemas/database while
preserving the retained test evidence. Any eventual cleanup must target verified
new project IDs/labels only; do not run global prune, broad Compose down or
delete the original volumes. No cleanup beyond the owned helper removals above
was performed.

**Stopped after reporting.** No additional permission is being requested for
already completed Step 2H work.
