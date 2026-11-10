const test = require('node:test');
const assert = require('node:assert/strict');
const ts = require('typescript');
const vm = require('node:vm');
const fs = require('node:fs');
const axios = require('axios');

function load() {
  const module = { exports: {} };
  const code = ts.transpileModule(fs.readFileSync('src/lib/manual-reply.ts', 'utf8'), {
    compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2020, esModuleInterop: true },
  }).outputText;
  vm.runInNewContext(code, { module, exports: module.exports, require: () => ({}), crypto: { randomUUID: () => 'unused' } });
  return module.exports;
}
const receipt = { status: 'pending', outbox_id: 'outbox', message_id: 'message', delivery_enabled: false };

test('double-clicks share one HTTP command and one idempotency key', async () => {
  const client = axios.create();
  let finish;
  const requests = [];
  client.defaults.adapter = config => { requests.push(config); return new Promise(resolve => { finish = () => resolve({data: receipt, status:202, headers:{}, config}); }); };
  const { makeReplySender } = load();
  const send = makeReplySender(client, () => '11111111-2222-3333-4444-555555555555');
  const first = send('chat', 'Human reply');
  const second = send('chat', 'Human reply');
  assert.equal(requests.length, 1);
  assert.equal(requests[0].headers['Idempotency-Key'], '11111111-2222-3333-4444-555555555555');
  assert.ok(!requests[0].url.includes('11111111'));
  finish();
  assert.equal((await first).delivery_enabled, false);
  assert.equal((await second).message_id, 'message');
});

test('a lost acknowledgment reuses its ID; an acknowledged new intent gets a new ID', async () => {
  const client = axios.create();
  const keys = [];
  let calls = 0, ids = 0;
  client.defaults.adapter = async config => {
    keys.push(config.headers['Idempotency-Key']);
    if (++calls === 1) throw new Error('response lost');
    return { data: receipt, status:202, headers:{}, config };
  };
  const send = load().makeReplySender(client, () => `command-${++ids}`);
  await assert.rejects(send('chat', 'Reply'), /response lost/);
  await send('chat', 'Reply');
  await send('chat', 'Reply');
  assert.equal(keys[0], keys[1]);
  assert.notEqual(keys[1], keys[2]);
});

test('a different reply cannot replace an in-flight command', async () => {
  const client = axios.create();
  let finish;
  client.defaults.adapter = config => new Promise(resolve => { finish = () => resolve({data:receipt, status:202, headers:{}, config}); });
  const send = load().makeReplySender(client, () => 'command');
  const request = send('chat', 'Original');
  await assert.rejects(send('chat', 'Different'), /Wait for the current reply/);
  finish();
  await request;
});

test('delivery copy never converts acceptance or an unknown state into delivery confirmation', () => {
  const { deliveryLabel } = load();
  assert.equal(deliveryLabel('sent'), 'Provider accepted; delivery unconfirmed');
  assert.equal(deliveryLabel('failed', 'provider_disabled'), 'Saved; live delivery disabled');
  assert.match(deliveryLabel('review_required'), /Outcome unknown/);
  assert.match(deliveryLabel('submitted'), /unverified/);
  assert.equal(deliveryLabel('toString'), 'Delivery unknown');
});
