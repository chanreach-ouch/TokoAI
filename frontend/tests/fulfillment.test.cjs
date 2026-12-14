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

test('confirmKhqrPayment rejects invalid or unattested payloads and posts exact ManualPaymentConfirmation contract', async () => {
  const { confirmKhqrPayment } = helpers();
  const requests = [];
  const client = {
    post: async (url, body) => {
      requests.push({ url, body });
      return {
        data: {
          payment_id: '00000000-0000-4000-8000-000000000099',
          order_id: 42,
          payment_status: 'MANUALLY_CONFIRMED',
          order_status: 'PAID',
          idempotent: false,
        },
      };
    },
  };
  const shopId = '00000000-0000-4000-8000-000000000001';
  const valid = {
    buyer_id: 7,
    merchant_id: 'shop_khqr@aba',
    amount: '25.5',
    currency: 'USD',
    bank_name: 'ABA Bank',
    transaction_reference: 'ABA-20261110:001',
    funds_received: true,
  };

  await assert.rejects(confirmKhqrPayment(shopId, 42, { ...valid, funds_received: false }, client), /checked your bank account/);
  await assert.rejects(confirmKhqrPayment('', 42, valid, client), /Shop identifier/);
  await assert.rejects(confirmKhqrPayment(shopId, 42, { ...valid, buyer_id: 0 }, client), /buyer identifier/);
  await assert.rejects(confirmKhqrPayment(shopId, 42, { ...valid, merchant_id: '   ' }, client), /Bakong Merchant ID/);
  await assert.rejects(confirmKhqrPayment(shopId, 42, { ...valid, bank_name: '' }, client), /bank name/);
  await assert.rejects(confirmKhqrPayment(shopId, 42, { ...valid, transaction_reference: '-bad ref' }, client), /transaction reference/);
  await assert.rejects(confirmKhqrPayment(shopId, 42, { ...valid, amount: '25.555' }, client), /USD amount/);
  await assert.rejects(confirmKhqrPayment(shopId, 42, { ...valid, amount: '0.00' }, client), /USD amount/);
  await assert.rejects(confirmKhqrPayment(shopId, 42, { ...valid, currency: 'KHR' }, client), /Only USD/);
  assert.equal(requests.length, 0);

  const result = await confirmKhqrPayment(
    ` ${shopId} `,
    42,
    {
      ...valid,
      merchant_id: ' shop_khqr@aba ',
      bank_name: ' ABA Bank ',
      transaction_reference: ' ABA-20261110:001 ',
      extra_field_must_not_send: 'ignored',
    },
    client,
  );

  assert.equal(requests.length, 1);
  assert.equal(requests[0].url, `/seller/shops/${shopId}/orders/42/confirm-payment`);
  assert.deepEqual(Object.keys(requests[0].body).sort(), [
    'amount',
    'bank_name',
    'buyer_id',
    'currency',
    'funds_received',
    'merchant_id',
    'transaction_reference',
  ]);
  assert.deepEqual({ ...requests[0].body }, {
    buyer_id: 7,
    merchant_id: 'shop_khqr@aba',
    amount: '25.50',
    currency: 'USD',
    bank_name: 'ABA Bank',
    transaction_reference: 'ABA-20261110:001',
    funds_received: true,
  });
  assert.equal(result.payment_status, 'MANUALLY_CONFIRMED');
  assert.equal(result.order_status, 'PAID');
});

test('OrderFulfillment preserves owner-only KHQR attestation boundary before parcel preparation', () => {
  const ui = {
    Button: props => React.createElement('button', { type: props.type }, props.children),
    Input: props => React.createElement('input', props),
  };
  const { OrderFulfillment } = load('src/components/OrderFulfillment.tsx', {
    '@/components/ui/design-system': ui,
    '@/lib/api': {},
    '@/lib/fulfillment': helpers(),
    'next/link': { __esModule: true, default: props => React.createElement('a', { href: props.href }, props.children) },
  });
  const unpaidKhqr = {
    id: 12,
    shop_id: '00000000-0000-4000-8000-000000000001',
    user_id: 7,
    status: 'PENDING',
    order_status: 'PENDING',
    payment_method: 'KHQR',
    payment_status: 'UNPAID',
    shipment_status: 'NONE',
    cod_status: 'NOT_APPLICABLE',
    total_amount_usd: 25.5,
    items: { name: 'Silk Scarf', qty: 1 },
  };
  const baseProps = { order: unpaidKhqr, send: async () => {}, onClose: () => {}, onSaved: async () => {} };

  const staffHtml = renderToStaticMarkup(React.createElement(OrderFulfillment, { ...baseProps, owner: false, merchantId: 'shop@aba' }));
  assert.match(staffHtml, /Only the shop owner can attest KHQR bank funds received before parcel preparation\./);
  assert.ok(!staffHtml.includes('Owner KHQR Bank Receipt Attestation'));
  assert.ok(!staffHtml.includes('Record parcel preparation'));

  const ownerWithMerchantHtml = renderToStaticMarkup(React.createElement(OrderFulfillment, { ...baseProps, owner: true, merchantId: 'shop@aba' }));
  assert.match(ownerWithMerchantHtml, /Owner KHQR Bank Receipt Attestation/);
  assert.match(ownerWithMerchantHtml, /value="shop@aba"/);
  assert.match(ownerWithMerchantHtml, /I checked my bank account directly and received the full stated USD funds\. Chat screenshots do not confirm payment\./);
  assert.ok(!ownerWithMerchantHtml.includes('Record parcel preparation'));

  const ownerWithoutMerchantHtml = renderToStaticMarkup(React.createElement(OrderFulfillment, { ...baseProps, owner: true }));
  assert.match(ownerWithoutMerchantHtml, /\/dashboard\/integrations/);

  const paidKhqrHtml = renderToStaticMarkup(
    React.createElement(OrderFulfillment, {
      ...baseProps,
      order: { ...unpaidKhqr, status: 'PAID', payment_status: 'OWNER_ATTESTED_KHQR' },
      owner: true,
    }),
  );
  assert.ok(!paidKhqrHtml.includes('Owner KHQR Bank Receipt Attestation'));
  assert.match(paidKhqrHtml, /Record parcel preparation/);
});
