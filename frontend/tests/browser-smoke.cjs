// Opt-in real Chromium smoke checks. Only fixture APIs are allowed; no backend
// or provider is contacted. Uses Node's CDP WebSocket, without a browser package.
const { test, before, after } = require('node:test');
const assert = require('node:assert/strict');
const { spawn } = require('node:child_process');
const { mkdir, writeFile } = require('node:fs/promises');
const path = require('node:path');
const { randomUUID } = require('node:crypto');
const { confirmedCancellation } = require('./browser-interception.cjs');
const delay = ms => new Promise(resolve => setTimeout(resolve, ms));
const appURL = process.env.TOKOAI_BROWSER_URL;
const binary = process.env.TOKOAI_BROWSER_BINARY;

if (!appURL || !binary) {
  test('real Chromium UI smoke', { skip: 'Set TOKOAI_BROWSER_URL and TOKOAI_BROWSER_BINARY; start the local frontend first' }, () => {});
} else {
  const origin = new URL(appURL);
  const fixtureAPI = new URL(process.env.TOKOAI_BROWSER_API_URL || 'http://localhost:8000/api/v1');
  assert.ok(fixtureAPI.protocol==='http:' && ['127.0.0.1','localhost'].includes(fixtureAPI.hostname));
  assert.ok(origin.protocol === 'http:' && ['127.0.0.1','localhost'].includes(origin.hostname) && origin.port === '3100');
  const artifacts = path.resolve(process.env.TOKOAI_BROWSER_ARTIFACTS || '../.venv/batch6-browser');
  const token = Buffer.from('{"alg":"HS256"}').toString('base64url') + '.' + Buffer.from(JSON.stringify({
    sub:'00000000-0000-4000-8000-000000000001', exp:Math.floor(Date.now()/1000)+3600,
  })).toString('base64url') + '.fixture-only-not-a-signature';
  const conversation = '00000000-0000-4000-8000-000000000002';
  const asset = '00000000-0000-4000-8000-000000000003';
  const order = { id:1,user_id:1,status:'CONFIRMED',order_status:'CONFIRMED',payment_method:'COD',payment_status:'UNCOLLECTED',
    shipment_status:'NONE',cod_status:'UNCOLLECTED',total_amount_usd:11.5,customer_phone:'012345678',
    delivery_address:'Fixture Street, Phnom Penh',items:{name:'Fixture tee',sku:'FIXTURE',qty:1,inventory_version:1},created_at:'2026-11-09T12:00:00Z' };
  const messages = [{id:'incoming',role:'user',content:'Fixture buyer inquiry',delivery_status:'received',created_at:'2026-11-09T12:00:00Z'}];
  const requests = [], faults = [], replies = [];
  let fixtureChannels = [];
  let fixtureAssigned = null, fixtureUnread = 1;
  let aiPreferences = {preferred_language:'auto',greeting:'once',recommendation_policy:'relevant',bulk_handoff_quantity:10,business_information:'',shipping_policy_reference:'',payment_policy_reference:''};
  let child, ws, cdp, imageAvailable=true, id=0;
  let merchantMode='commerce', failWrite=false, newShop=false, role='OWNER';
  const integration = () => ({shop_exists:!newShop,shop_id:newShop?null:'fixture-shop',shop_name:'Fixture shop',tiktok_page_id:'saved-page',bakong_merchant_id:'saved-bank',
    tiktok:{configured:true,connection_verified:false,delivery_enabled:false,status:'PROVIDER_DISABLED'},bakong:{configured:true,connection_verified:false,verification_enabled:false,status:'MANUAL_ATTESTATION_ONLY'},carrier:{booking_enabled:false,status:'MANUAL_ONLY'}});
  const metrics = () => ({as_of:'2026-11-10T05:00:00Z',total_sales_usd:merchantMode==='populated'?11.5:0,total_orders:merchantMode==='populated'?1:0,paid_orders:merchantMode==='populated'?1:0,
    pending_orders:0,cod_uncollected_orders:0,legacy_orders:0,owner_attested_bank_receipts:0,owner_attested_cod_receipts:merchantMode==='populated'?1:0,bank_verified_receipts:0,
    ai_assisted_receipts:0,ai_assisted_sales_usd:0,total_chats:0,total_products:0,total_customers:0,ai_messages_used:0,ai_message_limit:50,ai_enabled:false,ai_trust_mode:'CAUTIOUS',subscription_tier:'FREE',
    attribution_note:'Other receipts have unknown provenance.',daily_receipts:[{date:'2026-11-10',attested_usd:merchantMode==='populated'?11.5:0,ai_assisted_usd:0,unattributed_usd:merchantMode==='populated'?11.5:0}]});
  const pending = new Map();
  const canceled = new Set();
  const loaders = new Map();
  const requestDocuments = new Map();
  const domReady = new Set();
  const conv = () => ({id:conversation,customer_id:'fixture-buyer',customer_name:'Fixture buyer',channel:'tiktok',updated_at:'2026-11-09T12:00:00Z',
    unread_count:fixtureUnread,assigned_to:fixtureAssigned,is_human_takeover:replies.length>0,last_message:messages.at(-1).content,last_delivery_status:messages.at(-1).delivery_status});

  before(async () => {
    await mkdir(artifacts,{recursive:true});
    const profile = path.resolve('../.venv/browser-profiles/batch4-'+randomUUID());
    child = spawn(binary,['--headless=new','--remote-debugging-port=0','--remote-debugging-address=127.0.0.1',
      '--user-data-dir='+profile,'--no-first-run','--no-default-browser-check','--disable-background-networking',
      '--disable-component-update','--disable-sync','about:blank'],{windowsHide:true,stdio:['ignore','ignore','pipe']});
    let stderr='';
    child.stderr.on('data',data=>{stderr+=data;});
    const deadline=Date.now()+20000;
    while(!stderr.includes('DevTools listening on ') && Date.now()<deadline) await delay(100);
    const endpoint=stderr.match(/DevTools listening on (ws:\/\/[^\s]+)/)?.[1];
    if (!endpoint) await writeFile(path.join(artifacts,'browser-startup.log'),stderr);
    assert.ok(endpoint,'Chromium did not start its isolated debug endpoint; private startup log retained');
    const debug = new URL(endpoint);
    const targets=await (await fetch('http://'+debug.host+'/json/list')).json();
    ws=new WebSocket(targets.find(t=>t.type==='page').webSocketDebuggerUrl);
    await new Promise((resolve,reject)=>{ws.addEventListener('open',resolve,{once:true});ws.addEventListener('error',reject,{once:true});});
    cdp=(method,params={})=>new Promise((resolve,reject)=>{const request=++id;pending.set(request,{resolve,reject});ws.send(JSON.stringify({id:request,method,params}));});
    ws.addEventListener('message',event=>{
      const data=JSON.parse(event.data);
      if(data.id){const p=pending.get(data.id);pending.delete(data.id);if(data.error)p?.reject(new Error(data.error.message));else p?.resolve(data.result);}
      if(data.method==='Network.loadingFailed' && data.params.canceled) canceled.add(data.params.requestId);
      if(data.method==='Page.frameNavigated') loaders.set(data.params.frame.id,data.params.frame.loaderId);
      if(data.method==='Network.requestWillBeSent') requestDocuments.set(data.params.requestId,{loaderId:data.params.loaderId,frameId:data.params.frameId});
      if(data.method==='Page.lifecycleEvent' && data.params.name==='DOMContentLoaded')domReady.add(data.params.loaderId);
      if(data.method==='Fetch.requestPaused') {
        // A paused request can arrive after its old document was replaced.
        // Bind cancellation evidence to that request's actual originating loader.
        const document=requestDocuments.get(data.params.networkId);
        const frameId=document?.frameId || data.params.frameId;
        const previousLoader=document?.loaderId || loaders.get(frameId);
        void intercept(data.params).catch(async error=>{
          if(!await confirmedCancellation(error,data.params.networkId,canceled,{previousLoader,currentLoader:()=>loaders.get(frameId)}))faults.push(error.message);
        });
      }
      if(data.method==='Runtime.exceptionThrown') faults.push(data.params.exceptionDetails.text);
    });
    await cdp('Page.enable'); await cdp('Runtime.enable');
    await cdp('Page.setLifecycleEventsEnabled',{enabled:true});
    await cdp('Fetch.enable',{patterns:[{urlPattern:'*'}]});
    await cdp('Network.enable');
    await cdp('Network.setCookie',{name:'tokoai_session',value:token,domain:'127.0.0.1',path:'/',httpOnly:true,sameSite:'Strict',secure:false});
    await viewport(1440,1000);
  });

  async function intercept({requestId,request}) {
    const url=new URL(request.url);
    assert.ok(!request.url.includes(token),'Access token appeared in a URL');
    if(url.pathname.startsWith('/api/v1/') && ['127.0.0.1','localhost'].includes(url.hostname) && url.port===fixtureAPI.port) {
      const pathname=url.pathname.replace(/\/$/,'');
      const headers=Object.fromEntries(Object.entries(request.headers).map(([key,value])=>[key.toLowerCase(),value]));
      if(request.method!=='OPTIONS') {
        assert.equal(headers.authorization,undefined,'Browser exposed a Bearer JWT');
        if(!['/api/v1/auth/session','/api/v1/auth/logout'].includes(pathname))assert.equal(headers['x-session-id'],'fixture-session-view');
        if(!['GET','HEAD'].includes(request.method))assert.equal(headers['x-csrf-token'],'fixture-csrf');
        requests.push({pathname,method:request.method,key:headers['idempotency-key']});
      }
      let body={},status=200,type='application/json';
      if(request.method==='OPTIONS')status=204;
      else if(pathname==='/api/v1/auth/session' && merchantMode==='expired'){status=401;body={detail:'Expired session'};}
      else if(pathname==='/api/v1/auth/session')body={session_id:'fixture-session-view',csrf_token:'fixture-csrf',expires_at:Math.floor(Date.now()/1000)+3600,user:{id:'00000000-0000-4000-8000-000000000001',email:'fixture@example.invalid',role,is_superadmin:false,shop_id:'fixture-shop'}};
      else if(pathname==='/api/v1/auth/logout'){merchantMode='expired';body={status:'success',scope:'all_sessions'};}
      else if(['error','denied','expired'].includes(merchantMode)){status=merchantMode==='error'?500:merchantMode==='denied'?403:401;body={detail:merchantMode==='error'?'Fixture records unavailable':'Fixture access denied'};}
      else if(failWrite && request.method==='POST'){status=503;body={detail:'Fixture save unavailable'};}
      else if(pathname==='/api/v1/seller/analytics')body=metrics();
      else if(pathname==='/api/v1/seller/analytics/payments')body={summary:metrics(),data:merchantMode==='populated'?[{order_id:1,amount_usd:11.5,reference:'ACTUAL-COD-REFERENCE',source:'OWNER_ATTESTED_COD',received_at:'2026-11-10T05:00:00Z',ai_assisted:false}]:[]};
      else if(pathname==='/api/v1/seller/analytics/business-intelligence')body={products_forecast:[],pnl_summary:{gross_revenue_usd:0,gross_revenue_khr:0,total_cogs_usd:0,gross_profit_usd:0,gross_margin_pct:null},critical_stockouts_count:0,drop_off_metrics:{cart_abandoned:null,payment_pending:0,bargain_exit:null}};
      else if(pathname==='/api/v1/seller/customers')body=[];
      else if(pathname==='/api/v1/seller/channels' && request.method==='GET')body={channels:fixtureChannels,can_manage:role==='OWNER',credential_storage_configured:true,platform_webhook_configured:false,staff:[{id:asset,email:'fixture-staff@example.invalid'}]};
      else if(pathname==='/api/v1/seller/channels' && request.method==='POST'){
        const command=JSON.parse(request.postData);
        assert.equal(command.provider,'telegram'); assert.ok(command.credentials.access_token);
        fixtureChannels=[{id:asset,provider:'telegram',account_id:command.account_id,label:command.label,status:'configured',version:1,identity_verified:false,inbound_enabled:false,delivery_enabled:false,credential_present:true,webhook_mode:'merchant',webhook_path:'/api/v1/webhooks/messaging/'+asset}];
        body=fixtureChannels[0];status=201;
      }
      else if(pathname.endsWith('/verify')){fixtureChannels[0].status='verified';fixtureChannels[0].identity_verified=true;body=fixtureChannels[0];}
      else if(pathname.endsWith('/disconnect')){fixtureChannels[0].status='disconnected';fixtureChannels[0].identity_verified=false;fixtureChannels[0].credential_present=false;body=fixtureChannels[0];}
      else if(pathname.endsWith('/assignment')){fixtureAssigned=JSON.parse(request.postData).assigned_to;body={assigned_to:fixtureAssigned,is_human_takeover:true};}
      else if(pathname.endsWith('/read')){fixtureUnread=0;body={unread_count:0};}
      else if(pathname==='/api/v1/seller/integrations')body=integration();
      else if(pathname==='/api/v1/orders')body={data:merchantMode==='commerce'?[order]:[],total:merchantMode==='commerce'?1:0};
      else if(pathname.endsWith('/fulfillment')) {
        assert.match(headers['idempotency-key'],/^[0-9a-f-]{36}$/i);
        const command=JSON.parse(request.postData);
        if(command.action==='prepare'){order.shipment_status='PREPARED';order.shipment={id:'fixture-parcel',mode:'MANUAL',status:'PREPARED',carrier:command.carrier,tracking_number:command.tracking_number};}
        if(command.action==='dispatch'){assert.ok(command.handover_confirmed);order.shipment_status='DISPATCHED';order.status='SHIPPED';}
        if(command.action==='deliver'){assert.ok(command.delivery_confirmed);order.shipment_status='DELIVERED';}
        if(command.action==='collect_cod'){assert.ok(command.funds_received);assert.equal(command.amount,'11.50');order.cod_status='OWNER_ATTESTED';order.payment_status='OWNER_ATTESTED_COD';}
        body={shipment_status:order.shipment_status,payment_status:order.payment_status,cod_status:order.cod_status};
      } else if(pathname==='/api/v1/seller/inbox')body=merchantMode==='commerce'?[conv()]:[];
      else if(pathname.endsWith('/reply')) {
        replies.push(headers['idempotency-key']);
        const reply=JSON.parse(request.postData);
        messages.push({id:'saved',role:'human_agent',content:reply.content,delivery_status:'failed',delivery:{error_code:'provider_disabled'},created_at:'2026-11-09T12:01:00Z'});
        await delay(350);
        body={status:'pending',outbox_id:'fixture-outbox',message_id:'saved',delivery_enabled:false,notice:'Reply saved. Live delivery is disabled.'};
      } else if(pathname==='/api/v1/seller/inbox/'+conversation)body={...conv(),messages,automation_turns:[]};
      else if(pathname==='/api/v1/seller/settings'){
        if(request.method==='POST')aiPreferences=JSON.parse(request.postData).ai_preferences;
        body={ai_enabled:merchantMode==='commerce',bot_tone:'Friendly',ai_trust_mode:merchantMode==='commerce'?'AUTOPILOT':'CAUTIOUS',ai_token_usage:0,ai_message_limit:50,subscription_tier:'FREE',ai_preferences:aiPreferences};
      }
      else if(pathname==='/api/v1/seller/settings/simulate'){
        assert.equal(JSON.parse(request.postData).message,'price FIXTURE');
        body={reply:'Fixture product [FIXTURE]: $10.00 · available: 1',mode:'deterministic_preview',live_model_used:false};
      }
      else if(pathname==='/api/v1/products/extract-vision')body={name:'Visible tee draft',price:null,min_negotiation_price:null,description:'Unverified visible draft'};
      else if(pathname==='/api/v1/products')body=merchantMode==='commerce'?[{id:'fixture-product',name:'Fixture product',price:10,stock:1,variants:[],image_url:'/api/v1/products/images/'+asset}]:[];
      else if(pathname==='/api/v1/auth/staff')body=[];
      else if(pathname==='/api/v1/seller/faqs')body=[];
      else if(pathname.startsWith('/api/v1/products/images/')) {
        type='image/png';status=imageAvailable?200:404;
        body=imageAvailable?Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jf0sAAAAASUVORK5CYII=','base64'):Buffer.from('missing');
      } else {status=404;body={detail:'No fixture for this route'};}
      await cdp('Fetch.fulfillRequest',{requestId,responseCode:status,responseHeaders:[{name:'Content-Type',value:type},
        {name:'Access-Control-Allow-Origin',value:origin.origin},{name:'Access-Control-Allow-Credentials',value:'true'},
        {name:'Access-Control-Allow-Methods',value:'GET,POST,PUT,PATCH,DELETE,OPTIONS'},
        {name:'Access-Control-Allow-Headers',value:'authorization,content-type,idempotency-key,x-session-id,x-csrf-token'}],body:status===204?'':Buffer.isBuffer(body)?body.toString('base64'):Buffer.from(JSON.stringify(body)).toString('base64')});
    } else if(url.origin===origin.origin || request.url.startsWith('blob:'+origin.origin)) await cdp('Fetch.continueRequest',{requestId});
    else await cdp('Fetch.failRequest',{requestId,errorReason:'BlockedByClient'});
  }
  async function evaluate(expression){const r=await cdp('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw new Error(r.exceptionDetails.text);return r.result.value;}
  async function wait(expression){const until=Date.now()+25000;while(Date.now()<until){if(faults.length)throw Error(faults.join('; '));if(await evaluate(`document.readyState!=='loading' && document.body!==null && (${expression})`))return;await delay(100);}throw Error('UI did not reach: '+expression);}
  const viewport=(width,height)=>cdp('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:width<600});
  const navigate=async route=>{
    const result=await cdp('Page.navigate',{url:origin.origin+route});
    assert.ok(!result.errorText,'Fixture document navigation failed');
    if(result.loaderId){
      const deadline=Date.now()+25000;
      while(!domReady.has(result.loaderId) && Date.now()<deadline)await delay(25);
      assert.ok(domReady.has(result.loaderId),'Fixture document did not reach DOMContentLoaded');
    }
  };
  const click=text=>evaluate(`Array.from(document.querySelectorAll('button')).find(b=>b.textContent.trim()===${JSON.stringify(text)}).click()`);
  async function input(label,value){await evaluate(`(()=>{const el=Array.from(document.querySelectorAll('label')).find(l=>l.textContent.includes(${JSON.stringify(label)})).querySelector('input');Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(el,${JSON.stringify(value)});el.dispatchEvent(new Event('input',{bubbles:true}));el.dispatchEvent(new Event('change',{bubbles:true}));})()`);}
  async function screenshot(name){await delay(350);const r=await cdp('Page.captureScreenshot',{format:'png'});await writeFile(path.join(artifacts,name+'.png'),Buffer.from(r.data,'base64'));}

  test('manual parcel transitions keep COD unpaid until explicit owner receipt', {timeout:90000}, async()=>{
    await navigate('/dashboard/orders'); await wait(`document.body.textContent.includes('Manage fulfillment')`);
    await screenshot('orders-desktop');
    await viewport(390,844); await screenshot('orders-mobile');
    await viewport(1440,1000); await click('Manage fulfillment');
    await wait(`document.querySelector('dialog[open]')!==null`);
    await input('Evidence or operational note','Fixture handover evidence');
    await click('Record parcel preparation');
    await wait(`document.querySelector('dialog').textContent.includes('Prepared manually')`);
    await evaluate(`document.querySelector('dialog input[type="checkbox"]').click()`); await click('Record physical handover');
    await wait(`document.querySelector('dialog').textContent.includes('Handover recorded')`);
    assert.ok(await evaluate(`document.querySelector('dialog').textContent.includes('COD funds not collected')`));
    await evaluate(`document.querySelector('dialog input[type="checkbox"]').click()`); await click('Record delivery');
    await wait(`document.querySelector('dialog').textContent.includes('Delivery recorded manually')`);
    assert.ok(await evaluate(`document.querySelector('dialog').textContent.includes('COD funds not collected')`));
    await input('USD amount actually received','11.50'); await input('Per-parcel collection receipt reference','FIXTURE-COD');
    await evaluate(`document.querySelector('dialog input[type="checkbox"]').click()`); await click('Attest receipt of COD funds');
    await wait(`document.querySelector('dialog').textContent.includes('COD funds attested by owner')`);
    assert.equal(requests.filter(r=>r.pathname.endsWith('/waybill')).length,0);
    assert.equal(requests.filter(r=>r.pathname.endsWith('/fulfillment')).length,4);
    await click('Close');
  });
  test('inbox double-clicks save one command and retain disabled delivery visibility', {timeout:60000}, async()=>{
    await navigate('/dashboard/inbox'); await wait(`document.body.textContent.includes('Fixture buyer inquiry')`);
    await evaluate(`(()=>{const el=document.querySelector('input[placeholder^="Type"]');Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(el,'Fixture manual reply');el.dispatchEvent(new Event('input',{bubbles:true}));})()`);
    await evaluate(`(()=>{const b=document.querySelector('button[aria-label="Save reply"]');b.click();b.click();})()`);
    await wait(`document.body.textContent.includes('Fixture manual reply') && document.body.textContent.includes('Saved; live delivery disabled')`);
    assert.equal(replies.length,1); assert.match(replies[0],/^[0-9a-f-]{36}$/i);
    await screenshot('inbox-desktop');
  });
  test('private product images use authenticated blobs and safe missing-image placeholders', {timeout:60000}, async()=>{
    await navigate('/dashboard/knowledge-base'); await wait(`Array.from(document.querySelectorAll('img')).some(img=>img.src.startsWith('blob:') && img.naturalWidth>0)`);
    assert.ok(requests.some(r=>r.pathname.includes('/products/images/')));
    assert.equal(await evaluate(`Array.from(document.querySelectorAll('img')).some(img=>img.src.includes('access_token')||img.src.includes('/api/v1/products/images/'))`),false);
    imageAvailable=false; await cdp('Page.reload',{ignoreCache:true});
    await wait(`document.querySelector('[aria-label="Fixture product: image unavailable"]')!==null`);
    await viewport(390,844); await screenshot('catalog-mobile-missing-image');
    assert.deepEqual(faults,[]);
  });
  test('empty merchant APIs show truthful empty states without demo commerce', {timeout:90000}, async()=>{
    merchantMode='empty';await viewport(1440,1000);
    assert.equal(await evaluate(`localStorage.getItem('tokoai_token')`),null);
    assert.ok(!await evaluate(`document.cookie.includes('tokoai_session')`));
    for(const [route,expected] of [['/dashboard','No products recorded'],['/dashboard/analytics','No owner-attested receipts in the last 30 days'],['/dashboard/customers','No customers recorded yet'],['/dashboard/payments','No owner-attested receipts recorded'],['/dashboard/integrations','connection unverified'],['/dashboard/settings','Manage plan & billing'],['/dashboard/consultant','No product data yet']]){
      await navigate(route); await wait(`document.body.textContent.includes(${JSON.stringify(expected)})`);
      const text=await evaluate('document.body.textContent');
      for(const fake of ['54,143','Sokha Ry','TX-9201','84%','Bakong Verified','8,200 / 10,000']) assert.ok(!text.includes(fake),route+' contains '+fake);
    }
    await navigate('/dashboard');await wait(`document.body.textContent.includes('No products recorded')`);await screenshot('dashboard-empty-desktop');
    await viewport(390,844);await screenshot('dashboard-empty-mobile');
    assert.ok(await evaluate('document.documentElement.scrollWidth <= innerWidth'));
  });
  test('operational API failures and access denial never render zero or fallback records', {timeout:120000}, async()=>{
    for(const mode of ['error','denied']){
      merchantMode=mode;
      for(const route of ['/dashboard','/dashboard/analytics','/dashboard/customers','/dashboard/payments','/dashboard/integrations','/dashboard/settings','/onboarding']){
        await navigate(route);await wait(`document.querySelector('[role="alert"]')!==null`);
        const text=await evaluate('document.body.textContent');
        assert.ok(!text.includes('$0.00')&&!text.includes('No customers recorded yet'),route+' masked a failure');
        assert.ok(text.includes(mode==='error'?'Fixture records unavailable':'Access denied'),route+' has no truthful failure');
      }
    }
  });
  test('actual COD receipt references remain owner attestations and not verified bank payments', {timeout:60000}, async()=>{
    merchantMode='populated';await navigate('/dashboard/payments');await wait(`document.body.textContent.includes('ACTUAL-COD-REFERENCE')`);
    const text=await evaluate('document.body.textContent');assert.ok(text.includes('COD funds attested by owner')&&text.includes('Unattributed'));
    assert.ok(!text.includes('Bank verified')&&!text.includes('NBC Verification'));
    await screenshot('receipts-mobile');
  });
  test('failed integration and onboarding writes do not advance or claim success', {timeout:60000}, async()=>{
    merchantMode='empty';failWrite=true;
    await navigate('/dashboard/integrations');await wait(`document.body.textContent.includes('Save identifiers')`);await click('Save identifiers');
    await wait(`document.body.textContent.includes('Fixture save unavailable')`);
    assert.ok(!await evaluate(`document.body.textContent.includes('Identifiers saved.')`));
    newShop=true;await navigate('/onboarding');await wait(`document.body.textContent.includes('Save shop details')`);
    await input('Shop name','Actual fixture shop');await input('TikTok business page identifier','actual-fixture-page');await click('Save shop details');
    await wait(`document.body.textContent.includes('Fixture save unavailable')`);
    assert.ok(await evaluate(`document.body.textContent.includes('Step 1 of 3')`));
    assert.ok(!await evaluate(`document.body.textContent.includes('Closed sale autonomously')`));
    failWrite=false;newShop=false;
  });
  test('channel setup clears rejected secrets, verifies identity separately and disconnects locally', {timeout:90000}, async()=>{
    merchantMode='commerce';role='OWNER';failWrite=false;
    await navigate('/dashboard/integrations');await wait(`document.body.textContent.includes('Telegram (optional)')`);
    await evaluate(`Array.from(document.querySelectorAll('button')).find(b=>b.textContent==='Configure channel' && b.parentElement.textContent.includes('Telegram')).click()`);
    await input('Account ID','10001');await input('Bot token','10001:fixture-only-secret');await input('Webhook secret','fixture-secret-of-at-least-32-characters');
    failWrite=true;await click('Save encrypted configuration');
    await wait(`document.body.textContent.includes('Change was not confirmed')`);
    assert.ok(await evaluate(`Array.from(document.querySelectorAll('input[type=password]')).every(i=>i.value==='')`));
    assert.ok(!await evaluate(`document.body.textContent.includes('Identity verified')`));
    failWrite=false;await input('Bot token','10001:fixture-only-secret');await input('Webhook secret','fixture-secret-of-at-least-32-characters');
    await click('Save encrypted configuration');await wait(`document.body.textContent.includes('Saved; identity unverified')`);
    await click('Manage channel');await click('Verify account identity');
    await wait(`document.body.textContent.includes('Identity verified; live delivery off')`);
    assert.ok(!await evaluate(`JSON.stringify(localStorage).includes('fixture-only-secret') || document.body.textContent.includes('fixture-only-secret')`));
    await click('Manage channel');await click('Disconnect locally');await wait(`document.body.textContent.includes('Disconnected locally')`);
    await viewport(390,844);await screenshot('batch7-channels-mobile');
    assert.ok(await evaluate('document.documentElement.scrollWidth <= innerWidth'));
    await viewport(1440,1000);
  });
  test('inbox saves assignment and read state without asserting provider delivery', {timeout:60000}, async()=>{
    merchantMode='commerce';await navigate('/dashboard/inbox');await wait(`document.querySelector('select[aria-label="Assigned staff"]')!==null`);
    await evaluate(`(()=>{const el=document.querySelector('select[aria-label="Assigned staff"]');Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype,'value').set.call(el,'${asset}');el.dispatchEvent(new Event('change',{bubbles:true}));})()`);
    await wait(`document.querySelector('select[aria-label="Assigned staff"]').value==='${asset}'`);
    assert.equal(fixtureAssigned,asset);
    await click('Mark loaded messages read');await wait(`!document.body.textContent.includes('1 unread')`);assert.equal(fixtureUnread,0);
    await screenshot('batch7-inbox-assignment');
  });
  test('image review leaves unknown prices blank and cannot save an unpriced draft', {timeout:60000}, async()=>{
    role='OWNER';merchantMode='commerce';failWrite=false;
    const picture=path.join(artifacts,'synthetic-product.png');
    await writeFile(picture,Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jf0sAAAAASUVORK5CYII=','base64'));
    await navigate('/dashboard/knowledge-base');await wait("!!document.querySelector('input[type=file]')");
    const documentNode=await cdp('DOM.getDocument');const inputNode=await cdp('DOM.querySelector',{nodeId:documentNode.root.nodeId,selector:'input[type=file]'});
    await cdp('DOM.setFileInputFiles',{nodeId:inputNode.nodeId,files:[picture]});
    await wait("document.body.textContent.includes('Vision AI Extracted Product Draft')");
    assert.deepEqual(await evaluate("Array.from(document.querySelectorAll('input[type=number]')).slice(-3).map(e=>e.value)"),['','','0']);
    const before=requests.filter(r=>r.pathname==='/api/v1/products' && r.method==='POST').length;
    await click('Confirm & Index');await wait("document.body.textContent.includes('Enter a product name, positive USD price')");
    assert.equal(requests.filter(r=>r.pathname==='/api/v1/products' && r.method==='POST').length,before);
    await screenshot('batch8-unpriced-image-draft');await click('Discard');
  });

  test('AI preferences persist only after a successful save and preview states its limits', {timeout:90000}, async()=>{
    merchantMode='commerce';failWrite=false;role='OWNER';
    await navigate('/dashboard/settings');await wait("!!document.querySelector('[aria-label=\"Response language\"]')");
    await evaluate(`(()=>{const e=document.querySelector('[aria-label="Response language"]');e.value='en';e.dispatchEvent(new Event('change',{bubbles:true}));})()`);
    await click('Save settings');await wait("document.body.textContent.includes('AI safeguards and tone saved.')");
    assert.equal(aiPreferences.preferred_language,'en');
    await navigate('/dashboard/settings');await wait("document.querySelector('[aria-label=\"Response language\"]')?.value==='en'");
    failWrite=true;await click('Save settings');await wait("document.body.textContent.includes('Fixture save unavailable')");failWrite=false;
    await navigate('/dashboard/ai-setup');await wait("document.body.textContent.includes('This deterministic preview uses your catalog without Gemini.') && document.body.textContent.includes('It does not send messages, place orders or confirm payment.')");
    assert.equal(await evaluate("document.body.textContent.includes('100% Block') || document.body.textContent.includes('Persona Live')"),false);
    await evaluate(`(()=>{const e=document.querySelector('[aria-label="Preview question"]');Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(e,'price FIXTURE');e.dispatchEvent(new Event('input',{bubbles:true}));})()`);
    await click('Send');await wait("document.body.textContent.includes('Fixture product [FIXTURE]: $10.00')");
    await viewport(390,844);assert.equal(await evaluate('document.documentElement.scrollWidth > innerWidth'),false);await screenshot('batch8-ai-preview-mobile');await viewport(1440,1000);
  });

  test('logout submits CSRF, hides private data and prevents restoration after reload', {timeout:60000}, async()=>{
    role='OWNER';merchantMode='empty';await navigate('/dashboard');await wait(`document.body.textContent.includes('No products recorded')`);
    await evaluate(`document.querySelector('button[title="Log out"]').click()`);
    await wait(`location.pathname==='/login'`);
    await wait(`!sessionStorage.getItem('tokoai_logout_pending')`);
    assert.equal(requests.filter(r=>r.pathname==='/api/v1/auth/logout').length,1);
    await navigate('/dashboard/customers');await wait(`location.pathname==='/login'`);
    assert.ok(!await evaluate(`document.body.textContent.includes('ACTUAL-COD-REFERENCE')`));
  });
  test('current staff permissions hide owner data and expired sessions return to login', {timeout:60000}, async()=>{
    role='AGENT';merchantMode='empty';await navigate('/dashboard/analytics');await wait(`document.body.textContent.includes('Access denied')`);
    assert.ok(!await evaluate(`document.body.textContent.includes('Download CSV')`));
    role='OWNER';merchantMode='expired';await navigate('/dashboard/customers');await wait(`location.pathname==='/login'`);
    assert.deepEqual(faults,[]);
  });
  after(async()=>{try{if(cdp)await Promise.race([cdp('Browser.close'),delay(3000)]);}catch{}if(ws)ws.close();if(child&&child.exitCode===null&&!child.killed)child.kill();});
}
