// Validate the locked frontend without an actual backend or provider credentials.
import assert from 'node:assert/strict';
import { spawn, spawnSync } from 'node:child_process';
import { cp, mkdir, readFile, readdir, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { randomUUID } from 'node:crypto';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const frontend = path.join(root, 'frontend');
const npm = process.platform === 'win32' ? 'npm.cmd' : 'npm';
const guard = path.join(root, 'scripts/ci/node-network.cjs').replaceAll('\\', '/');
assert.ok(!(await readdir(frontend)).some(name => name === '.env' || name.startsWith('.env.')), 'Private frontend env files are forbidden in synthetic validation');
const keep = new Set(['PATH', 'SYSTEMROOT', 'WINDIR', 'COMSPEC', 'TEMP', 'TMP', 'HOME', 'USERPROFILE', 'LOCALAPPDATA', 'APPDATA', 'PROCESSOR_ARCHITECTURE', 'NUMBER_OF_PROCESSORS', 'PATHEXT']);
const clean = Object.fromEntries(Object.entries(process.env).filter(([name]) => keep.has(name.toUpperCase())));
const priorPath = Object.entries(clean).find(([name]) => name.toUpperCase() === 'PATH')?.[1] || '';
for (const name of Object.keys(clean)) if (name.toUpperCase() === 'PATH') delete clean[name];
const env = { ...clean, PATH: path.dirname(process.execPath) + path.delimiter + priorPath, TOKOAI_CI_NETWORK: '1', NODE_OPTIONS: `--require="${guard}"`, NEXT_TELEMETRY_DISABLED: '1', NEXT_PUBLIC_API_URL: 'http://127.0.0.1:8000/api/v1' };

function run(command, args, options = {}) {
  return new Promise((resolve, reject) => {
    const child = spawn(command, args, { cwd: frontend, env, stdio: 'inherit', windowsHide: true, ...options });
    child.once('error', reject);
    child.once('exit', code => code === 0 ? resolve() : reject(new Error(`Frontend gate exited ${code}`)));
  });
}

const browser = process.argv.includes('--browser');
if (!browser) {
  const pkg = JSON.parse(await readFile(path.join(frontend, 'package.json')));
  assert.equal(process.version, 'v' + (await readFile(path.join(frontend, '.nvmrc'), 'utf8')).trim());
  // Invoke npm's JS entry point on Windows; avoid cmd.exe shell interpolation.
  const npmCLI = path.join(path.dirname(process.execPath), 'node_modules/npm/bin/npm-cli.js');
  const command = process.platform === 'win32' ? process.execPath : npm;
  const prefix = process.platform === 'win32' ? [npmCLI] : [];
  assert.match(pkg.packageManager, /^npm@11\.19\.1$/);
  const version = spawnSync(command, [...prefix, '--version'], { cwd: frontend, env, encoding: 'utf8', windowsHide: true });
  assert.equal(version.status, 0);
  assert.equal(version.stdout.trim(), pkg.packageManager.slice(4));
  await run(process.execPath, ['-e', "require('node:assert/strict').throws(()=>require('node:net').connect(443,'provider.invalid'),/denied/)"]);
  for (const gate of ['typecheck', 'lint', 'test', 'build']) await run(command, [...prefix, 'run', gate]);
} else {
  assert.ok(process.env.TOKOAI_BROWSER_BINARY, 'An installed Chromium binary is required; never silently skip');
  const standalone = path.join(frontend, '.next/standalone');
  await cp(path.join(frontend, 'public'), path.join(standalone, 'public'), { recursive: true });
  await cp(path.join(frontend, '.next/static'), path.join(standalone, '.next/static'), { recursive: true });
  const artifacts = path.join(root, '.venv', 'ci-browser-' + randomUUID());
  await mkdir(artifacts, { recursive: true });
  const server = spawn(process.execPath, [path.join(standalone, 'server.js')], { cwd: standalone, env: { ...env, PORT: '3100', HOSTNAME: '127.0.0.1' }, windowsHide: true, stdio: ['ignore', 'pipe', 'pipe'] });
  let output = '';
  server.stdout.on('data', chunk => { output += chunk; });
  server.stderr.on('data', chunk => { output += chunk; });
  try {
    const deadline = Date.now() + 45000;
    let ready = false;
    while (Date.now() < deadline && server.exitCode === null) {
      // Require this child to announce readiness before probing; an unrelated
      // listener on 3100 must never be mistaken for our synthetic server.
      try { if (output.includes('Ready in') && (await fetch('http://127.0.0.1:3100/login')).ok) { ready = true; break; } } catch {}
      await new Promise(resolve => setTimeout(resolve, 200));
    }
    assert.ok(ready, 'Standalone frontend did not become ready');
    await run(process.execPath, ['--test', 'tests/browser-smoke.cjs'], { env: { ...env, TOKOAI_BROWSER_BINARY: process.env.TOKOAI_BROWSER_BINARY, TOKOAI_BROWSER_URL: 'http://127.0.0.1:3100', TOKOAI_BROWSER_ARTIFACTS: artifacts } });
  } finally {
    server.kill('SIGTERM');
    await writeFile(path.join(artifacts, 'server.log'), output);
  }
}
