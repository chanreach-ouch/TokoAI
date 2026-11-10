const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const ts = require('typescript');
const axios = require('axios');

function compile(path, imports, globals = {}) {
  const module = { exports: {} };
  const code = ts.transpileModule(fs.readFileSync(path, 'utf8'), {
    compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2020, esModuleInterop: true, jsx: ts.JsxEmit.ReactJSX },
  }).outputText;
  vm.runInNewContext(code, { module, exports: module.exports, require: name => imports[name],
    process: { env: {} }, AbortController, Blob, URL, Event, ...globals }, { filename: path });
  return module.exports;
}

const base = 'https://api.example.invalid/api/v1';
const asset = '/api/v1/products/images/11111111-2222-3333-4444-555555555555';
const tick = () => new Promise(resolve => setImmediate(resolve));

test('private route resolution refuses credential leaks and unsafe paths', () => {
  const { productImageSource: source } = compile('src/lib/product-image.ts', { './api': {} });
  assert.equal(source(asset, base).privatePath, asset.replace('/api/v1', ''));
  for (const value of [`https://evil.invalid${asset}`, `${asset}?token=secret`, `${asset}#fragment`,
    'file:///private/path.png', '/static/uploads/old.png', '//evil.invalid' + asset,
    'https://name:secret@cdn.invalid/a.png', 'https://cdn.invalid/a.png?access_token=secret',
    '/api/v1/products/images/../../auth/me']) {
    assert.equal(JSON.stringify(source(value, base)), '{}', value);
  }
  assert.equal(source('https://cdn.invalid/a.png', base).publicURL, 'https://cdn.invalid/a.png');
});

test('cookie-authenticated image requests use credentials and an opaque session guard', async () => {
  const session = compile('src/lib/api.ts', { axios }, {window:{location:{},dispatchEvent:()=>{}},
    localStorage:{getItem:()=>assert.fail('API must not read stored JWTs')}});
  session.setBrowserSession('csrf-proof','opaque-view');
  const api = session.default;
  api.defaults.adapter = async config => {
    assert.equal(config.url, '/products/images/11111111-2222-3333-4444-555555555555');
    assert.equal(config.headers.Authorization, undefined);
    assert.equal(config.headers['X-Session-ID'], 'opaque-view');
    assert.equal(config.withCredentials,true);
    assert.equal(config.responseType, 'blob');
    assert.ok(!config.url.includes('session-secret'));
    return { data: new Blob(['image'], { type: 'image/png' }), status: 200, statusText: 'OK', headers: {}, config };
  };
  const revoked = [];
  const loader = compile('src/lib/product-image.ts', { './api': api }, {
    URL: { createObjectURL: () => 'blob:private-preview', revokeObjectURL: url => revoked.push(url) },
  });
  const ready = [];
  const dispose = loader.loadPrivateProductImage(asset.replace('/api/v1', ''), url => ready.push(url), () => assert.fail('unexpected error'));
  await tick();
  assert.deepEqual(ready, ['blob:private-preview']);
  dispose();
  assert.deepEqual(revoked, ['blob:private-preview']);
});

test('cancelled or expired media never exposes a previous response', async () => {
  let complete;
  const api = { get: () => new Promise(resolve => { complete = resolve; }) };
  const ready = [], errors = [];
  const loader = compile('src/lib/product-image.ts', { './api': api });
  const dispose = loader.loadPrivateProductImage('/products/images/id', value => ready.push(value), () => errors.push(true));
  dispose();
  complete({ data: new Blob(['private'], { type: 'image/png' }) });
  await tick();
  assert.deepEqual(ready, []);
  assert.deepEqual(errors, []);
  const expired = compile('src/lib/product-image.ts', { './api': { get: () => Promise.reject({ response: { status: 401 } }) } });
  expired.loadPrivateProductImage('/products/images/id', value => ready.push(value), () => errors.push(true));
  await tick();
  assert.deepEqual(ready, []);
  assert.deepEqual(errors, [true]);
});

test('401 interceptor clears a revoked session and redirects to login', async () => {
  const location = { origin: 'https://merchant.example.invalid' };
  let cleared = false;
  const api = compile('src/lib/api.ts', { axios }, { window: { location, dispatchEvent: () => { cleared = true; } },
  }).default;
  api.defaults.adapter = async () => { throw { response: { status: 401 } }; };
  await assert.rejects(api.get('/products/images/id'));
  assert.equal(cleared, true);
  assert.equal(location.href, 'https://merchant.example.invalid/login');
});

test('API interceptor never forwards session credentials to a foreign origin', async () => {
  const api = compile('src/lib/api.ts', { axios }, { window: { location: {} },
    localStorage: { getItem: () => 'private-session' },
  }).default;
  let submitted = false;
  api.defaults.adapter = async () => { submitted = true; return {}; };
  await assert.rejects(api.get('https://foreign.invalid/api/v1/products/images/id'));
  assert.equal(submitted, false);
});

test('server-rendered product preview never embeds private routes or JWTs in HTML', () => {
  const React = require('react');
  const { renderToStaticMarkup } = require('react-dom/server');
  const ProductImage = compile('src/components/ProductImage.tsx', {
    react: React, 'react/jsx-runtime': require('react/jsx-runtime'),
    '@/context/AuthContext': { useAuth: () => ({ token: 'private-jwt' }) },
    '@/lib/api': {}, '@/lib/product-image': {},
  }).default;
  const html = renderToStaticMarkup(React.createElement(ProductImage, { src: asset, alt: 'Product' }));
  assert.ok(html.includes('image unavailable'));
  assert.ok(!html.includes(asset) && !html.includes('private-jwt'));
});

test('mutations carry session-bound CSRF and stale session responses are rejected',async()=>{
  const state=compile('src/lib/api.ts',{axios});
  state.setBrowserSession('csrf-first','view-first');
  state.default.defaults.adapter=async config=>{
    assert.equal(config.headers['X-CSRF-Token'],'csrf-first');
    assert.equal(config.headers['X-Session-ID'],'view-first');
    state.setBrowserSession('csrf-new','view-new');
    return {data:{private:true},status:200,statusText:'OK',headers:{},config};
  };
  await assert.rejects(state.default.post('/orders/1',{status:'CONFIRMED'}),/Session changed/);
});

test('a late 401 from an old view cannot clear a newer browser session',async()=>{
  let invalidated=false;
  const state=compile('src/lib/api.ts',{axios},{window:{location:{},dispatchEvent:()=>{invalidated=true;}}});
  state.setBrowserSession('csrf-old','view-old');
  state.default.defaults.adapter=async config=>{
    state.setBrowserSession('csrf-new','view-new');
    throw {response:{status:401},config};
  };
  await assert.rejects(state.default.get('/seller/customers'));
  assert.equal(invalidated,false);
  assert.equal(state.browserCsrf(),'csrf-new');
});
