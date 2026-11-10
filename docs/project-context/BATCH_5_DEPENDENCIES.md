# Batch 5 dependency security evidence

Review date: 2026-11-10. [Complete baseline audit](BATCH_5_AUDIT_BASELINE.json) includes every GHSA, affected range, installed path and npm-proposed fix. The original 14 entries are affected package groups, including multiple underlying advisories, rather than 14 unique GHSAs.

| Affected package | Severity | Original dependency path | Remediation |
|---|---|---|---|
| next | critical | direct | 16.4.6, matching React/DOM 19.3.1 |
| eslint-config-next | high | direct | 16.4.6 |
| @next/eslint-plugin-next | high | eslint-config-next | Matching 16.4.6; old glob path removed |
| glob | high | eslint-config-next → @next/eslint-plugin-next | Vulnerable path removed |
| @typescript-eslint/eslint-plugin | moderate | direct | 8.72.2 and patched matcher graph |
| @typescript-eslint/parser | moderate | direct | 8.72.2 and patched matcher graph |
| @typescript-eslint/type-utils | moderate | eslint-plugin | Matching 8.72.2 graph |
| @typescript-eslint/typescript-estree | moderate | parser / type-utils / utils | Matching 8.72.2 graph and scoped matcher override |
| @typescript-eslint/utils | moderate | eslint-plugin / type-utils | Matching 8.72.2 graph |
| minimatch | moderate | typescript-estree / glob | 11.0.5 for vulnerable consumers; glob path removed |
| follow-redirects | high | axios | 1.16.3 |
| postcss | high | next (nested) | 8.5.23 through Next |
| postcss-selector-parser | moderate | tailwindcss / selector-parser consumers | 6.1.6 |
| source-map-js | high | postcss | 1.2.2 |

## Compatibility decision

Next 16.4.6 / React and React DOM 19.3.1 / React types 19.3.0 / ESLint 10.14.0 / typescript-eslint 8.72.2 use Node 24.22.2/npm 11.19.1. Next 14 and ESLint 9 are outside their support lifecycles at this review date. No App Router redesign, React Compiler or Cache Components was introduced. The application has no synchronous server request API or middleware callers requiring a routing architecture change.

Official guidance: [Next 16 upgrade](https://nextjs.org/docs/app/guides/upgrading/version-16), [React 19 upgrade](https://react.dev/blog/2024/04/25/react-19-upgrade-guide), [Next ESLint configuration](https://nextjs.org/docs/app/api-reference/config/eslint), [Next support](https://nextjs.org/support-policy), [ESLint support](https://eslint.org/version-support/).

Next 16 removes next lint and build-time linting. Explicit ESLint flat configuration and separate type/lint/test/build gates replace that command. CI and Docker include the full-tree low-severity audit gate. No force fix, legacy-peer flags, advisory exclusions or new rule/build suppression is used.

The official eslint-config-next 16.4.6 package supplies rule-context compatibility adapters for the legacy React/import plugins on ESLint 10. npm still emits upstream peer metadata warnings from eslint-plugin-react 7.37.5, eslint-plugin-import 2.32.0 and eslint-plugin-jsx-a11y 6.10.2, which declare ESLint through v9. These are recorded rather than hidden. Runtime coverage probes exercise React, accessibility, TypeScript and Next rules. Installation uses normal npm resolution; strict-peer installation is not claimed.

The vulnerable minimatch range is >=7 <11.0.1 (GHSA-g3hv-75wg-m249). Only typescript-estree, config-array and eslint are overridden to 11.0.5. The named minimatch function and Minimatch class APIs used by these consumers are regression-tested, including source/generated-file matching. Legacy v3 consumers are untouched. Remove these scoped overrides when upstream adopts the fixed range.

The reviewed full-lockfile audit reports zero info/low/moderate/high/critical vulnerabilities. Runtime/build/browser evidence and any remaining compatibility blockers are recorded in BATCH_5_REPORT.md after validation. An audit is a point-in-time advisory check, not proof that no unknown vulnerability exists.

## Runtime security boundary

Docker and .nvmrc move from Node 24.12.0 to the latest published 24.x patch, [24.22.2](https://nodejs.org/en/blog/release/v24.22.2). This includes the [October security fixes](https://nodejs.org/en/blog/vulnerability/october-2026-security-releases), including DNS/TLS, Brotli, HTTP-agent and runtime dependency updates. Local verification uses an official portable workspace runtime; archive SHA256 ca1bff5d8ead13c9f2ea404a176db46bd430704d5b5113734049fa365e7799e2 matches the official release checksum. No global runtime was replaced.

The official [November security pre-alert](https://github.com/nodejs/nodejs.org/blob/main/apps/site/pages/en/blog/vulnerability/november-2026-security-releases.md) announces further fixes for November 11, 2026, with highest severity HIGH, affecting supported 22/24/26 lines. On this November 10 review the patch and exact CVE identifiers are not available. This is a remaining release blocker: apply the published security patch and rerun checks before any approved rollout. Zero npm advisories does not audit Node, the OS or container base. Docker/Linux execution was not available locally.
