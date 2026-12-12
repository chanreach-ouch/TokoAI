const test = require('node:test');
const assert = require('node:assert/strict');
const ts = require('typescript');
const vm = require('node:vm');
const fs = require('node:fs');
const moduleFixture = { exports: {} };
vm.runInNewContext(ts.transpileModule(fs.readFileSync('src/lib/channels.ts', 'utf8'), {
  compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2020 },
}).outputText, { module: moduleFixture, exports: moduleFixture.exports });
const { channelStatus, attachmentPath } = moduleFixture.exports;
test('saved identifiers, expired credentials and local disconnect never imply live connectivity', () => {
  assert.equal(channelStatus(), 'Not configured');
  assert.equal(channelStatus({ status: 'configured', identity_verified: false }), 'Saved; identity unverified');
  assert.equal(channelStatus({ status: 'verified', identity_verified: true }), 'Identity verified; live delivery off');
  assert.equal(channelStatus({ status: 'expired', identity_verified: true }), 'Credentials expired');
  assert.equal(channelStatus({ status: 'disconnected', identity_verified: true }), 'Disconnected locally');
});
test('private media paths accept only two opaque UUIDs, never provider URLs or credentials', () => {
  const id = '00000000-0000-4000-8000-000000000001';
  assert.equal(attachmentPath(id, id), `/seller/inbox/${id}/attachments/${id}`);
  for (const unsafe of ['../other-shop', 'https://provider.invalid/image', id+'?token=secret', id+'#fragment']) {
    assert.throws(() => attachmentPath(unsafe, id));
    assert.throws(() => attachmentPath(id, unsafe));
  }
});
