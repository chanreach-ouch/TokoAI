const { test } = require('node:test');
const assert = require('node:assert/strict');
const { confirmedCancellation } = require('./browser-interception.cjs');

test('an invalid interception remains a failure without browser cancellation evidence', async () => {
  assert.equal(await confirmedCancellation(new Error('Invalid InterceptionId.'), 'request', new Set()), false);
});
test('cancellation evidence can arrive after the CDP command rejection', async () => {
  const canceled = new Set();
  setTimeout(() => canceled.add('request'), 20);
  assert.equal(await confirmedCancellation(new Error('Invalid InterceptionId.'), 'request', canceled), true);
});
test('one canceled request cannot hide another invalid interception', async () => {
  assert.equal(await confirmedCancellation(new Error('Invalid InterceptionId.'), 'other', new Set(['request'])), false);
});
test('browser cancellation cannot hide assertions or unknown protocol errors', async () => {
  assert.equal(await confirmedCancellation(new Error('Missing CSRF proof'), 'request', new Set(['request'])), false);
  assert.equal(await confirmedCancellation(new Error('Invalid InterceptionId.'), undefined, new Set(['request'])), false);
});
test('a replaced document loader proves an old frame request was discarded', async () => {
  assert.equal(await confirmedCancellation(new Error('Invalid InterceptionId.'), undefined, new Set(), { previousLoader: 'old-document', currentLoader: () => 'new-document' }), true);
});
test('a live document cannot excuse a protocol error without cancellation', async () => {
  assert.equal(await confirmedCancellation(new Error('Invalid InterceptionId.'), undefined, new Set(), { previousLoader: 'same-document', currentLoader: () => 'same-document' }), false);
});
