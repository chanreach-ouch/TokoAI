# Deployment preparation and future controlled rollout

**NOT AUTHORIZED TO EXECUTE AGAINST STAGING/PRODUCTION OR ORIGINALS.** Batch10 exercises only new private synthetic resources. This runbook reconciles [existing operations](../project-context/OPERATIONS_RUNBOOK.md), [Batch6 release procedure](../development/batch6-release-procedure.md) and [readiness](../development/release-readiness.md); it does not override their approvals.

## Preflight and review

1. Verify the exact release-blocker register and manifest. Preparation check must pass and the distinct GO gate must pass after independently reviewed approvals. Currently GO is denied. Owner manages Git; no publication/branch/history operation is part of this procedure.
2. Name the target, accepted release/security/data/on-call owners, maintenance window and measurable stop criteria. Recheck disk and aggregate Docker/WSL forecasts: at least30GiB projected C: reserve for local rehearsal. Inventory originals, Docera, previous evidence and owned-resource IDs before any signal.
3. Review current image recipes/locks/integrity, exact source-bound image digests/SBOMs, unsuppressed current vulnerability/secret results and actual hosted CI. Historical cached images run current mounted source for tests only. Do not relabel them as rebuilt production images. Confirm Redis licensing and PostgreSQL/Redis independent-copy compatibility/rollback. Earlier proposals must not be auto-applied.
4. Establish protected encrypted original backup/roles/media/key recovery, approved containment, actual account/provider rotations and owner history/publication review. Never attach original volumes to a synthetic application. Never change original volume permissions from an image's expected UID.

## Configuration package

The sanitized `ops/production.env.example` and application-only `ops/release/compose.proposed.yml` are review inputs. Production uses explicit private secret files and ignores `.env`. Require HTTPS origin, exact API hosts/trusted proxy IPs, independent JWT/metrics/encryption keys, verified PostgreSQL TLS and Redis named-ACL TLS, private writable media and mandatory worker readiness. Keep old decrypt keys available for retained credentials/backups; changing an active key is not a rotation/recovery procedure. Do not generate real credentials in a rehearsal or put DSNs in argv/output.

Run `python -m app.ops.validate_config` in the exact approved artifact/environment before service startup. It is read-only and prints no values. Check mounted CA/secret/media permissions as the runtime user. Then separately observe real TLS hostname verification and denied unauthorized ACL commands. Validate ingress Host handling, stripped forwarding claims, secure browser cookies/CSRF, upload limits, private files and rate limits. Server TLS, DNS, public certificate renewal and outbound provider/model allowlists are not supplied by the application proposal.

## Database boundary

Source head is20261119_0007 with22 application model tables. No automatic migration is a container startup command. On an approved **new synthetic** server, validate empty migration, compatible incremental upgrade, repeated head upgrade, schema/model constraints and vector extension. Current source must refuse old merchant schemas until separately reviewed migration/backup approval. Never recreate/stamp an unknown DB. Unknown historical channel identities or uncertain effects stay quarantined.

For any later real migration, inspect actual base/head/data/constraints and approve its exact forward plan plus tested backup/key/media recovery. Revision0007 refuses destructive downgrade. Restoring a backup does not erase effects already accepted by an external system. Do not advertise SQL downgrade as rollback.

## Bounded isolated rehearsal

Follow `scripts/release/README.md`. New labeled containers/volumes/internal network, cached pinned images, no data host ports or public exposure; new fake secrets only. Reuse actual pilot APIs/services for onboarding/catalog/channel fixtures/deterministic SDK checkout/takeover. Exercise actual application worker startup, heartbeat, protected metrics and dependency failure. Use existing exclusive backup/disposable restore code through an owned loopback tunnel; retain the archive and all DBs. Probe a paused restored DB and a verified prior same-head source snapshot for code rollback. No original/provider connection or real cutover occurs.

Observe application readiness (schema/vector/Redis/media/heartbeat), metrics authorization and safe logs. Health200 is not payment acceptance, delivery or durability proof. Require current DB authorization and ledger/business invariants, not only a live process. Stop on tenant leakage, unauthorized stock/payment, repeated business effects, unsafe resource identity, disk reserve breach or failed mandatory evidence.

## Future rollout boundary

Only after target-specific GO and explicit deployment approval may the named operator execute a separately reviewed exact command set. Keep provider delivery and real input disabled until separately authorized. Verify deployed digests/config, browser sessions, worker drain/health, backup/alerts and real sandbox gates before controlled consented onboarding. Record stop/rollback decisions and actual observers. This batch does not provide such approval or execute those steps.
