const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { ESLint } = require('eslint');

test('supported lint configuration executes React, accessibility, TypeScript and Next checks', async () => {
  const lint = new ESLint();
  const [result] = await lint.lintText(`export default function Probe() {
    const unused = true;
    const value: any = 1;
    return <div><img src="/fixture.png" />can't "escape" {value}</div>;
  }`, { filePath: 'src/lint-policy-probe.tsx' });
  const rules = new Set(result.messages.map(message => message.ruleId));
  for (const rule of ['@typescript-eslint/no-unused-vars', '@typescript-eslint/no-explicit-any',
    'jsx-a11y/alt-text', 'react/no-unescaped-entities', '@next/next/no-img-element']) {
    assert.ok(rules.has(rule), `${rule} was lost or failed to execute during the tooling migration`);
  }
  assert.equal(result.fatalErrorCount, 0);
});

test('source files remain covered and generated output remains excluded', async () => {
  const lint = new ESLint();
  const config = await lint.calculateConfigForFile('src/lib/api.ts');
  assert.equal(config.rules['@typescript-eslint/no-explicit-any'][0], 2);
  assert.equal(config.rules['react-hooks/rules-of-hooks'][0], 2);
  assert.equal(await lint.isPathIgnored('.next/server/app/page.js'), true);
  assert.equal(await lint.isPathIgnored('src/lib/api.ts'), false);
});

test('patched matcher keeps the APIs used by all lint consumers', () => {
  for (const consumer of ['@typescript-eslint/typescript-estree', '@eslint/config-array', 'eslint']) {
    const resolved = require.resolve('minimatch', { paths: [path.dirname(require.resolve(consumer))] });
    let folder = path.dirname(resolved), version;
    while (folder !== path.dirname(folder)) {
      const manifest = path.join(folder, 'package.json');
      if (fs.existsSync(manifest)) {
        const data = JSON.parse(fs.readFileSync(manifest, 'utf8'));
        if (data.name === 'minimatch') { version = data.version; break; }
      }
      folder = path.dirname(folder);
    }
    assert.equal(version, '11.0.13');
    const matcher = require(resolved);
    assert.equal(matcher.minimatch('src/lib/api.ts', 'src/**/*.ts', { dot: true }), true);
    assert.equal(matcher.minimatch('.next/server/page.js', 'src/**/*.ts', { dot: true }), false);
    assert.equal(new matcher.Minimatch('src/**/*.tsx', { windowsPathsNoEscape: true }).match('src/app/page.tsx'), true);
  }
});
