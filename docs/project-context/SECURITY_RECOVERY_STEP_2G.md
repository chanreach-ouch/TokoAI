# Security recovery Step 2G: legacy data sensitivity assessment

2026-11-10, Asia/Bangkok. Branch `feature/v7-development`, checkpoint
`2e3cf1741342ecc17ffe83466f8a15e8f7ef93ab`.

**Classification: Potentially sensitive or mixed data.** Provenance is
unverified, so the retained PostgreSQL database must be handled as potentially
sensitive. This is not a finding that real customer records or mixed data have
been observed: no business records were inspected.

**Recommended minimum path:** retain the original offline and unchanged, and
request approval for a new, strictly synthetic test environment independent of
the original database, Redis, credentials and retained fixture artifacts. A
legacy backup is not a prerequisite for that independent environment. Protected
backup/rehearsal remains required under the existing recovery gates before
changing the retained database/accounts/schema or bringing its data back into
service. No storage-security gate is relaxed by this assessment.

## Scope and evidence quality

This assessment read only existing sanitized reports, repository documentation,
fixture definitions, non-secret deployment descriptions and local Git source/
introduction metadata. Historical source was inspected as text/AST, never imported
or executed. Literal credentials, contacts and sample records were not exported.
No original volume, database, backup archive, Redis data, private application log
or retained protected fixture directory was opened. No Docker, WSL, database,
provider or remote service command was used to refresh runtime evidence.

Last runtime state comes from [Step 2F](SECURITY_RECOVERY_STEP_2F.md): all five
legacy containers stopped/restart=no, original volumes preserved, metadata helper
removed. That is dated evidence, not a fresh runtime verification by Step 2G.

Confidence is **high that the available evidence does not justify disposable
classification**, and **low about actual record composition or real-world use**.
The third possible outcome, insufficient evidence, describes the provenance gap;
the selected handling classification is potentially sensitive, as required when
provenance cannot be verified.

## Evidence and interpretation

| Evidence | Established fact | What it cannot establish |
|---|---|---|
| Exposure assessment and Steps 2C-2F | Existing persistent `tokoai_postgres_data` and Redis volumes, created September 29; old application images and legacy schema; later controlled shutdown and preservation | Who entered data, whether a tenant was a real merchant, or whether all records are disposable |
| Step 2F aggregate sizing | Approximately 64 MiB, 1,338 files/27 directories, no detected metadata errors/dependencies | Small size does not distinguish empty/template/catalog data from private accounts or a small real merchant dataset |
| `seed_mock_data.py`, `seed_rich_demo_data.py`, `seed_shop.py` | Demo/mock-oriented source exists and includes persisted DB writes using shared application settings; examined legacy versions have no explicit APP_ENV=test/dedicated-fixture-DB boundary | That these scripts ran on this volume, that their inputs were all invented, or that later real/manual writes never occurred |
| Git introduction dates | Mock/shop seed scripts introduced October 19 (`8c9a6a0`); rich-demo seed October 23 (`31248a6`); volume metadata predates those introductions | A complete initialization/execution lineage for the September volume; another earlier/manual initialization cannot be ruled out |
| Legacy auth/seller routes | Pre-hardening source implements registration/shop configuration and commits records | Actual real onboarding; an implemented route is not an execution record |
| Legacy worker/webhook/integration source | Pre-hardening source has message-processing/persistence paths and a TikTok HTTP client; the old runtime had provider credential fields present | Successful provider authentication, real message delivery, real customers or completed orders/payments |
| Legacy model definitions | Schemas support account password hashes/emails, shop access tokens, customer phones/addresses, order amounts/tracking and message content | Whether any such fields are populated, whether values are synthetic, or whether credentials remain valid |
| Batch 5 dashboard findings | Fabricated operational records/charts and false connectivity/payment displays existed and were removed | A screenshot, old revenue chart, badge or demo customer list is not evidence of actual DB/provider activity |
| Batches 4-6 tests/rehearsal | Documented fixtures/mocks and separately isolated synthetic migration/payment/message/backup tests exist | Provenance of this different persistent PostgreSQL 16 volume |
| Current provider readiness | Hardened outbound/carrier boundaries remain disabled/unverified; bank/OCR cannot settle under current code | That the old images were always disabled, that no manual real record was entered, or that old provider activity never occurred |
| Prior public GitHub/CI metadata assessment | No current-checkpoint deployment was verified; protected/other environments remained unknown | Absence of manual deployments, staging use, earlier real traffic or sensitive local data |

### Real merchant/customer onboarding

No trusted onboarding ledger, exclusive test-purpose creation manifest or
account-owner attestation binding this volume to synthetic-only operation was
found in the reviewed evidence. No account rows were queried in this assessment
or the earlier catalog-only checks. Registration/configuration source and a
persistent application environment make real/manual onboarding possible, but
do not prove it happened.

### Orders, payments and messages

No authoritative legacy business activity evidence was available within the
approved read-only documentary scope. This assessment establishes neither real
sales/messages/payments nor their absence. Historical demo UI and synthetic
payment tests must not be substituted for that missing evidence. Unsupported
provider APIs also do not prove records are fake: manual orders, contacts or
merchant-entered financial references can be sensitive without live integration.
No payment settlement or delivery outcome is inferred.

### Production/provider indicators

[CREDENTIAL_EXPOSURE_ASSESSMENT.md](CREDENTIAL_EXPOSURE_ASSESSMENT.md) records
TikTok/Gemini credential fields present in the former running apps and matching
local configuration, without validating their provider status. It also records
a confirmed historical DB-role password with superuser capability and older
signing/session behavior. These are exposure/configuration facts, not proof of
production business activity or compromise.

Representative pre-hardening source at `ab7facd` includes a TikTok client with
an HTTP POST path; old worker paths commit application records. It cannot be
assumed that every retained image exactly equals that commit merely because
dates align. Earlier assessments separately inspected selected bundled legacy
code and found missing modern guards. Current safeguards were not retroactively
deployed into those old images.

### Synthetic/demo indicators and contradictions

Current test source, including `tests/test_backup_rehearsal.py`, generates unique
fixture identities and uses the dedicated migration/test database contract.
Batch reports identify a separate PostgreSQL 17 test server/database on port
55439 with generated schemas, intercepted browser APIs and provider/model mocks.
The retained application volume is PostgreSQL 16 with a different legacy schema
and no verified Alembic revision. Those fixtures are positive evidence about
their own documented tests, not an identity match to this volume.

`app/ops/bootstrap_test.py` currently rejects non-test APP_ENV, a host other than
`postgres`, or a database other than `tokoai_payment_test` before applying reviewed
migrations. `scripts/prepare_infra_test.py` defines a unique generated test run.
These current guards contrast with the older shared-settings seed utilities.
No seed was run here. A file named demo/mock is not itself proof that every
literal originated as invented data; no claim is made about literal provenance.

The working-tree simulator has the previously implemented explicit test-only
guard; that change remains uncommitted and must not be mislabeled as proof about
all historical simulator copies or the old images. Retained old fixture folders
previously classified unknown remain unknown; they were not reopened/reused.

Relevant references: [Batch 5](BATCH_5_REPORT.md), [Batch 6](BATCH_6_REPORT.md),
[provider readiness](PROVIDER_READINESS.md), [Step 2D](SECURITY_RECOVERY_STEP_2D.md),
[Step 2E](SECURITY_RECOVERY_STEP_2E.md), [Step 2F](SECURITY_RECOVERY_STEP_2F.md).

## Classification decision and unresolved questions

The evidence does **not** support **Confirmed disposable synthetic data**. No
exclusive provenance chain establishes who created the database, what entered
it during the persistent runtime, which seed/import actions ran, or whether any
real contacts/credentials/business events were later added.

Treat the original and any future copies as **Potentially sensitive or mixed
data**, including account/authentication and integration configuration as well
as possible merchant/customer/business records. The presence of test code,
project-development status, small physical size, absent deployment evidence or
currently disabled integrations does not override that classification.

Unresolved: actual tenant/account populations, whether static demo material came
from real examples, successful provider activity, manual imports/onboarding,
business events, seeded-account validity, past remote use and completeness of
data/effect history. No representative sample was inspected and none is required
to reach the protective classification. Future reclassification would need
reliable provenance evidence; this report does not authorize opening records
to try to prove they are harmless.

## Minimum safe recovery strategy

| Approach | Can proceed without legacy access? | Prerequisites / decision |
|---|---|---|
| Preserve original offline, do source-only review/planning | Yes | Recommended now; no mount, query, rotation, deletion or startup. Continue original retention/security custody |
| New independent synthetic development/test environment | Yes, after explicit setup authorization | **Recommended next practical path**; new identities, credentials, DB/Redis volumes and test fixtures, no copied legacy data/configuration |
| Protected backup/clone/restore of original | No | Existing conditional Step 2D scope still needs verified encrypted working storage, access/operator controls and isolated clone/rehearsal; useful preservation prerequisite for later changes to original |
| More non-secret provenance review | Yes, within a separately scoped follow-up if needed | Owner records/initialization manifests can reduce uncertainty; absence of records cannot certify synthetic origin |
| Reuse old fixture artifacts, start original to inspect it, wipe/reseed it, or label it disposable | No | Not recommended/authorized; risks accessing, losing or reactivating unknown data/effects |

A fresh synthetic environment can use ordinary controlled development storage
for newly generated test-only data and independent throwaway secrets. The
legacy-copy encryption gate does not automatically apply to an environment that
contains no legacy/private data. This is **not** approval to put legacy samples,
real provider credentials, exports, accounts or copied configuration there.
Normal access controls, explicit isolation and adequate capacity still apply.

For the proposed fresh path:

1. Leave original containers/volumes and Redis jobs offline and unchanged. Do not
   mount them into a new project or silently reconnect its clients to them.
2. Use a unique disposable project/network/volume namespace and the current
   hardened source/test tooling, not the old application images. Create a new
   empty database and fresh Redis; never reuse native Windows PostgreSQL's
   unknown cluster or retained fixture datasets merely because they are local.
3. Use a clean explicit test environment, generated fixture credentials and
   synthetic-only identities; do not load/copy the root `.env`, live secret
   files or the legacy container environment. Keep all providers disabled and
   fixture runner/model/payment/bank/carrier calls mocked and network-isolated.
4. Only after approval, initialize **that new empty target** using reviewed
   versioned migrations/head `20261109_0006`, then generate controlled fixtures
   through current guards. Do not invoke the old recreate/seed scripts or
   stamp/migrate the retained original. Preserve one-shop-per-owner and all
   current payment/inventory/auth/tenant/policy/durability safeguards.
5. Verify target separation and fixture-only behavior before connecting any
   development process. Do not run old ARQ jobs, imports, copied provider
   settings or customer samples. Stop/report before Batch 7 feature work unless
   that work receives its own explicit authorization.

This separates development availability from preservation of unknown legacy
data. It does not complete recovery, certify production readiness or cancel the
original protection/backup/credential obligations.

Keeping originals offline does not encrypt their existing C: backing storage.
They remain retained potentially sensitive assets requiring owner-controlled
protection/retention; fresh fixtures are not a waiver of that responsibility.

## Is the original backup necessary before credential changes?

**Yes for the retained-database recovery path:** keep the agreed protected
backup/verified disposable restore prerequisite before modifying original
database roles/accounts, session-version records, schema or data, or performing
an original-data cutover. Its source is potentially sensitive and there is no
recoverable archive from Steps 2D-2F. Do not alter/reset the old role now, or
assume current version-column reset procedures work on the legacy schema.

**No for genuinely independent fixture credentials:** creating fresh test-only
credentials in a new isolated environment does not change the original and
does not require backing it up first. Never reuse the exposed historical keys,
real provider material or existing account credentials.

A database backup is also not a technical prerequisite to owner-controlled
external secret revocation/signing-key replacement that does not modify original
data. Such real actions still require exact environment/account/provider scope,
verified procedures and explicit approval. They are not authorized here, and
this distinction is not permission to defer urgent approved credential containment
solely because a DB backup is pending. Never restore an exposed credential into
active use as a rollback shortcut. Keep the old runtime stopped.

## Exact next authorization recommended

Approve **fresh synthetic test-environment setup and verification only**, scoped
as follows:

> Create a uniquely named disposable PostgreSQL 16/pgvector and Redis test
> project with new volumes, independent generated fixture credentials and a
> private isolated network with no published database/Redis ports. Use a clean
> fixture environment/current hardened source and a disposable verification
> runner; do not start legacy applications or a live messaging worker. Initialize
> only the new empty test database through reviewed migrations/head 0006 and
> generate synthetic-only fixtures. Verify isolation, current auth/tenant/
> commerce/provider-disabled guards and report. Do not access, copy, alter,
> delete, rotate or restart the legacy data/configuration or begin Batch 7.

This is a **proposed next authorization, not work performed or already approved
by Step 2G**. Review exact new resource names/configuration before creation.
Original backup/storage preparation can remain a separately authorized parallel
recovery track; unchanged Step 2D backup scope is already conditionally approved
once its gates pass, so no redundant backup approval is required merely due to
this assessment. No existing guard, 32 GiB copy-planning allowance or data handling
classification was weakened.

## Checks and unchanged state

Completed: required report review; local 18-commit metadata/history review;
value-minimized AST inspection of representative legacy source and current
fixture definitions; test/deployment contract checks; documentation consistency
checks. Source-only history findings are not activity logs. The first AST field
extractor omitted annotated declarations; it was corrected before interpreting
the stored-field evidence. Current working-tree sources are labeled separately
from committed historical versions.

No backend/frontend suite ran because tests can create databases/write fixtures
and this task permits documentary assessment only. No fresh Docker/runtime
inspection was performed; latest preserved runtime evidence remains Step 2F.
Only this report, affected context documentation and sanitized ignored
`.venv/security-step2g-*` source-evidence metadata were written. No original volume,
business records or stored database password hashes were accessed. Historical
source/fixture definitions were read, but actual credential/token values and
private customer records were not printed/exported. No mounts, containers, data copies, credential
changes, account resets, migrations, firewall/network changes, commit/push or
deployment occurred. Branch/commits and prior remediation are preserved.

**Stop after reporting.** The legacy database remains potentially sensitive;
fresh setup, protected backup, real credential recovery and Batch 7 have not
started.
