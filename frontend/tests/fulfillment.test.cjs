const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const ts = require('typescript');
const axios = require('axios');
const React = require('react');
const { renderToStaticMarkup } = require('react-dom/server');

function load(path, imports = {}) {
  const module = { exports: {} };
  const code = ts.transpileModule(fs.readFileSync(path, 'utf8'), {
    compilerOptions: { module:ts.ModuleKind.CommonJS, target:ts.ScriptTarget.ES2020, jsx:ts.JsxEmit.ReactJSX, esModuleInterop:true },
  }).outputText;
  vm.runInNewContext(code, { module, exports:module.exports, crypto:{randomUUID:()=> 'test-command'}, require:name=>imports[name] ?? require(name) });
  return module.exports;
}
const helpers = () => load('src/lib/fulfillment.ts', {'./api':{}});

test('fulfillment retries retain a UUID and double clicks share one command', async () => {
  const client = axios.create();
  const keys = [];
  let calls = 0, ids = 0;
  client.defaults.adapter = async config => {
    keys.push(config.headers['Idempotency-Key']);
    if (++calls === 1) throw new Error('acknowledgment lost');
    return { data:{shipment_status:'DISPATCHED',payment_status:'UNCOLLECTED'}, status:200, headers:{}, config };
  };
  const send = helpers().makeFulfillmentSender(client, ()=>`id-${++ids}`);
  const body = {action:'dispatch',note:'Physical handover',handover_confirmed:true};
  await assert.rejects(send(1,body), /lost/);
  const first = send(1,body), second = send(1,body);
  await Promise.all([first,second]);
  assert.deepEqual(keys,['id-1','id-1']);
  await send(1,{action:'deliver',note:'Actual proof',delivery_confirmed:true});
  assert.equal(keys[2],'id-2');
});

test('shipment and payment labels preserve the owner attestation boundary', () => {
  const {paymentLabel,shipmentLabel,isFundsAttested} = helpers();
  assert.equal(paymentLabel('UNCOLLECTED'),'COD funds not collected');
  assert.match(paymentLabel('OWNER_ATTESTED_COD'),/attested by owner/);
  assert.equal(shipmentLabel('LEGACY_UNKNOWN'),'Legacy shipping unverified');
  assert.equal(shipmentLabel('toString'),'Shipment unknown');
  assert.equal(isFundsAttested({status:'SHIPPED', payment_method:'COD',payment_status:'UNCOLLECTED'}),false);
  assert.equal(isFundsAttested({status:'PAID',payment_status:'UNVERIFIED'}),false);
  assert.equal(isFundsAttested({status:'SHIPPED',payment_status:'OWNER_ATTESTED_COD'}),true);
});

test('COD receipt form is owner-only and does not equate delivery with payment', () => {
  const ui = {
    Button:props=>React.createElement('button',{},props.children),
    Input:props=>React.createElement('input',props),
  };
  const { OrderFulfillment } = load('src/components/OrderFulfillment.tsx', {
    '@/components/ui/design-system':ui, '@/lib/api':{}, '@/lib/fulfillment':helpers(),
  });
  const props = { order:{id:1,status:'SHIPPED',shipment_status:'DELIVERED',payment_method:'COD',payment_status:'UNCOLLECTED',cod_status:'UNCOLLECTED',total_amount_usd:'11.50'}, send:async()=>{},onClose:()=>{},onSaved:async()=>{} };
  const staff = renderToStaticMarkup(React.createElement(OrderFulfillment,{...props,owner:false}));
  const owner = renderToStaticMarkup(React.createElement(OrderFulfillment,{...props,owner:true}));
  assert.ok(!staff.includes('Attest receipt of COD funds'));
  assert.match(owner,/Attest receipt of COD funds/);
  assert.match(owner,/Parcel delivery alone does not confirm payment/);
  assert.match(owner,/Live carrier booking is disabled/);
  assert.ok(!owner.includes('PAID (BAKONG)') && !owner.includes('tracking/'));
});
