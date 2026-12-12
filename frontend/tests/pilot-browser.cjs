// Actual application HTTP/PG/Redis. Only external requests are denied. The
// optional catalog outage below is transport fault injection, never fake data.
const {test,before,after}=require('node:test');
const assert=require('node:assert/strict');
const {spawn}=require('node:child_process');
const fs=require('node:fs/promises');
const path=require('node:path');
const {randomUUID}=require('node:crypto');
const {confirmedCancellation}=require('./browser-interception.cjs');
const app=new URL(process.env.TOKOAI_PILOT_BROWSER_URL);
const api=new URL(process.env.TOKOAI_PILOT_API_URL);
assert.equal(app.origin,'http://127.0.0.1:3100');
assert.equal(api.hostname,'127.0.0.1');assert.equal(api.protocol,'http:');
const artifacts=path.resolve(process.env.TOKOAI_PILOT_BROWSER_ARTIFACTS);
const inputState=path.resolve(process.env.TOKOAI_PILOT_MERCHANT_STATE);
const delay=ms=>new Promise(resolve=>setTimeout(resolve,ms));
let child,ws,cdp,nextId=0,merchants,blockCatalog=false,blockOrders=false;
const pending=new Map(),canceled=new Set(),loaders=new Map(),faults=[],requests=[];
const requestDocuments=new Map();
const interceptionErrors=[];
const domReady=new Set();

before(async()=>{
  merchants=JSON.parse(await fs.readFile(inputState,'utf8'));assert.equal(merchants.length,5);
  await fs.mkdir(artifacts,{recursive:true});
  const profile=path.join(artifacts,'chrome-profile-'+randomUUID());
  child=spawn(process.env.TOKOAI_BROWSER_BINARY,['--headless=new','--remote-debugging-port=0','--remote-debugging-address=127.0.0.1','--user-data-dir='+profile,'--no-first-run','--no-default-browser-check','--disable-background-networking','--disable-component-update','--disable-sync','about:blank'],{windowsHide:true,stdio:['ignore','ignore','pipe']});
  let stderr='';child.stderr.on('data',data=>{stderr+=data;});
  const deadline=Date.now()+20000;while(!stderr.includes('DevTools listening on ')&&Date.now()<deadline)await delay(100);
  const endpoint=stderr.match(/DevTools listening on (ws:\/\/[^\s]+)/)?.[1];assert.ok(endpoint,'Isolated Chromium startup failed');
  const debug=new URL(endpoint);const targets=await(await fetch('http://'+debug.host+'/json/list')).json();
  ws=new WebSocket(targets.find(t=>t.type==='page').webSocketDebuggerUrl);
  await new Promise((resolve,reject)=>{ws.addEventListener('open',resolve,{once:true});ws.addEventListener('error',reject,{once:true});});
  cdp=(method,params={})=>new Promise((resolve,reject)=>{const id=++nextId;pending.set(id,{resolve,reject});ws.send(JSON.stringify({id,method,params}));});
  ws.addEventListener('message',event=>{
    const data=JSON.parse(event.data);
    if(data.id){const p=pending.get(data.id);pending.delete(data.id);if(data.error)p?.reject(new Error(data.error.message));else p?.resolve(data.result);}
    if(data.method==='Page.frameNavigated')loaders.set(data.params.frame.id,data.params.frame.loaderId);
    if(data.method==='Page.lifecycleEvent' && data.params.name==='DOMContentLoaded')domReady.add(data.params.loaderId);
    if(data.method==='Network.requestWillBeSent')requestDocuments.set(data.params.requestId,{loaderId:data.params.loaderId,frameId:data.params.frameId});
    if(data.method==='Network.loadingFailed'&&data.params.canceled)canceled.add(data.params.requestId);
    if(data.method==='Runtime.exceptionThrown')faults.push(data.params.exceptionDetails.text);
    if(data.method==='Fetch.requestPaused'){
      const document=requestDocuments.get(data.params.networkId);
      const frameId=document?.frameId || data.params.frameId;
      const previousLoader=document?.loaderId || loaders.get(frameId);
      void intercept(data.params).catch(async error=>{if(!await confirmedCancellation(error,data.params.networkId,canceled,{previousLoader,currentLoader:()=>loaders.get(frameId)})){interceptionErrors.push({error:error.message,method:data.params.request.method,path:new URL(data.params.request.url).pathname,networkId:data.params.networkId,frameId,previousLoader,currentLoader:loaders.get(frameId),canceled:canceled.has(data.params.networkId),document});faults.push(error.message);}});
    }
  });
  await cdp('Page.enable');await cdp('Page.setLifecycleEventsEnabled',{enabled:true});await cdp('Runtime.enable');await cdp('Network.enable');await cdp('Fetch.enable',{patterns:[{urlPattern:'*'}]});await viewport(1440,1000);
  if(process.env.TOKOAI_PILOT_FOCUS_MODAL==='1')await login('b9-browser-support-'+(process.env.TOKOAI_PILOT_BROWSER_ATTEMPT||'3')+'@example.invalid','Pilot9!Browser');
});

async function intercept({requestId,request}){
  const url=new URL(request.url);
  if(url.origin===api.origin&&url.pathname.startsWith('/api/v1/')){
    const headers=Object.fromEntries(Object.entries(request.headers).map(([k,v])=>[k.toLowerCase(),v]));
    assert.equal(headers.authorization,undefined,'Browser must use its HttpOnly session');
    assert.ok(!/[?&](token|access_token)=/i.test(request.url));
    requests.push({method:request.method,path:url.pathname});
    if(blockOrders&&request.method==='GET'&&url.pathname.replace(/\/$/,'')==='/api/v1/orders'){
      await cdp('Fetch.failRequest',{requestId,errorReason:'ConnectionRefused'});return;
    }
    if(blockCatalog&&request.method==='GET'&&url.pathname.replace(/\/$/,'')==='/api/v1/products'){
      await cdp('Fetch.failRequest',{requestId,errorReason:'ConnectionRefused'});return;
    }
    await cdp('Fetch.continueRequest',{requestId});return;
  }
  if(url.origin===app.origin||request.url.startsWith('blob:'+app.origin)){await cdp('Fetch.continueRequest',{requestId});return;}
  await cdp('Fetch.failRequest',{requestId,errorReason:'BlockedByClient'});
}
async function evaluate(expression){const r=await cdp('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw new Error(r.exceptionDetails.text);return r.result.value;}
async function wait(expression){const deadline=Date.now()+30000;while(Date.now()<deadline){if(faults.length)throw Error(faults.join('; '));if(await evaluate(`document.readyState!=='loading' && !!document.body && !!(${expression})`))return;await delay(100);}throw Error('UI timeout: '+expression);}
async function navigate(route){const result=await cdp('Page.navigate',{url:app.origin+route});assert.ok(!result.errorText,'Document navigation failed');if(result.loaderId){const deadline=Date.now()+30000;while(!domReady.has(result.loaderId)&&Date.now()<deadline)await delay(25);assert.ok(domReady.has(result.loaderId),'Document did not reach DOMContentLoaded');}}
const viewport=(width,height)=>cdp('Emulation.setDeviceMetricsOverride',{width,height,deviceScaleFactor:1,mobile:width<600});
async function fill(selector,value){await evaluate(`(()=>{const e=document.querySelector(${JSON.stringify(selector)});if(!e)throw Error('Input not found');Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(e,${JSON.stringify(value)});e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));})()`);}
async function labelFill(label,value){await evaluate(`(()=>{const e=Array.from(document.querySelectorAll('label')).find(e=>e.textContent.includes(${JSON.stringify(label)}))?.querySelector('input');if(!e)throw Error('Label not found');Object.getOwnPropertyDescriptor(HTMLInputElement.prototype,'value').set.call(e,${JSON.stringify(value)});e.dispatchEvent(new Event('input',{bubbles:true}));})()`);}
async function click(text){await evaluate(`(()=>{const b=Array.from(document.querySelectorAll('button')).find(b=>b.textContent.trim()===${JSON.stringify(text)});if(!b)throw Error('Button not found');b.click();})()`);}
async function screenshot(name){await delay(200);const r=await cdp('Page.captureScreenshot',{format:'png'});await fs.writeFile(path.join(artifacts,name+'.png'),Buffer.from(r.data,'base64'));}
async function logout(){await evaluate("document.querySelector('button[title=\"Log out\"]').click()");await wait("location.pathname==='/login'");}
async function login(email,password,target='/dashboard'){await navigate('/login');await wait("!!document.querySelector('input[type=email]')");await fill('input[type=email]',email);await fill('input[type=password]',password);await evaluate("document.querySelector('form button[type=submit]').click()");await wait(`location.pathname===${JSON.stringify(target)}`);}

test('real signup, cookie authentication and merchant onboarding', {timeout:90000},async()=>{
  await navigate('/register');await wait("!!document.querySelector('input[type=email]')");
  await fill('input[type=email]','b9-browser-support-'+(process.env.TOKOAI_PILOT_BROWSER_ATTEMPT||'1')+'@example.invalid');await fill('input[type=password]','Pilot9!Browser');
  await evaluate("document.querySelector('form button[type=submit]').click()");await wait("location.pathname==='/onboarding' && document.body.textContent.includes('Step 1 of 3')");
  await labelFill('Shop name','SIMULATED Browser Support Shop');await click('Save shop details');await wait("document.body.textContent.includes('Step 2 of 3')");
  await labelFill('Product name','SIMULATED Reviewed notebook');await labelFill('Price USD','6.75');await labelFill('Available stock','3');
  await click('Save reviewed product');await wait("document.body.textContent.includes('Review your recorded configuration')");
  const cookies=(await cdp('Network.getAllCookies')).cookies;
  assert.ok(cookies.some(c=>c.name==='tokoai_session'&&c.httpOnly&&c.sameSite==='Strict'));
  assert.equal(await evaluate("Object.keys(localStorage).some(k=>/token|jwt/i.test(k))"),false);
  await screenshot('actual-onboarding');
});

test('manual catalog entry has no invented values and stock edits use current state', {timeout:90000},async()=>{
  await navigate('/dashboard/knowledge-base');await wait("document.body.textContent.includes('SIMULATED Reviewed notebook')");await click('Add Product Manually');
  await wait("document.activeElement?.getAttribute('aria-label')==='Product name'");
  assert.deepEqual(await evaluate("['Retail price USD','Cost price USD','Product variants'].map(label=>document.querySelector('[aria-label=\"'+label+'\"]').value)"),['','','']);
  await evaluate("document.querySelector('[aria-label=\"Close product form\"]').focus()");
  await cdp('Input.dispatchKeyEvent',{type:'keyDown',key:'Tab',code:'Tab',windowsVirtualKeyCode:9,modifiers:8});
  await cdp('Input.dispatchKeyEvent',{type:'keyUp',key:'Tab',code:'Tab',windowsVirtualKeyCode:9,modifiers:8});
  assert.equal(await evaluate("document.activeElement.textContent.trim()"),'Add to Catalog');
  await cdp('Input.dispatchKeyEvent',{type:'keyDown',key:'Escape',code:'Escape',windowsVirtualKeyCode:27});
  await cdp('Input.dispatchKeyEvent',{type:'keyUp',key:'Escape',code:'Escape',windowsVirtualKeyCode:27});
  await wait("!document.querySelector('[role=dialog]')");await click('Add Product Manually');
  await fill('[aria-label="Product name"]','SIMULATED UI notebook');await fill('[aria-label="Khmer product name"]','សៀវភៅសាកល្បង');
  await fill('[aria-label="Retail price USD"]','4.25');await fill('[aria-label="Available stock"]','2');await fill('[aria-label="Product SKU"]','B9-UI-301');
  await viewport(390,844);assert.equal(await evaluate('document.documentElement.scrollWidth>innerWidth'),false);await screenshot('actual-mobile-reviewed-catalog');
  await click('Add to Catalog');await wait("!document.querySelector('[role=dialog]') && document.body.textContent.includes('B9-UI-301')");
  await evaluate("document.querySelector('button[aria-label=\"Add stock for SIMULATED UI notebook\"]').click()");await wait("document.body.textContent.includes('3 units remaining')");
  await viewport(1440,1000);
});

test('catalog transport failure is an error state and retry fetches real data', {timeout:60000},async()=>{
  blockCatalog=true;await navigate('/dashboard/knowledge-base');await wait("document.body.textContent.includes('Data unavailable') || document.body.textContent.includes('Unable') || document.body.textContent.includes('Retry')");
  assert.equal(await evaluate("document.body.textContent.includes('No Products') || document.body.textContent.includes('No products')"),false);
  blockCatalog=false;await click('Retry');await wait("document.body.textContent.includes('B9-UI-301')");
});

test('saved AI preferences persist and the real preview is explicitly model-free',{timeout:60000},async()=>{
  await navigate('/dashboard/settings');await wait("!!document.querySelector('[aria-label=\"Response language\"]')");
  await evaluate("(()=>{const e=document.querySelector('[aria-label=\"Response language\"]');e.value='en';e.dispatchEvent(new Event('change',{bubbles:true}));})()");
  await click('Save settings');await wait("document.body.textContent.includes('AI safeguards and tone saved.')");
  await navigate('/dashboard/settings');await wait("document.querySelector('[aria-label=\"Response language\"]')?.value==='en'");
  await navigate('/dashboard/ai-setup');await wait("document.body.textContent.includes('no live model')");
  await fill('[aria-label="Preview question"]','price B9-UI-301');await click('Send');await wait("document.body.textContent.includes('$4.25')");
});

for(const index of [0,1,2,3,4])test('real owner dashboard remains tenant-bound: merchant '+index,{timeout:90000},async()=>{
  const merchant=merchants[index],other=merchants[(index+1)%5];
  await logout();await login(merchant.email,merchant.password);
  await navigate('/dashboard/knowledge-base');await wait("!!document.querySelector('input[placeholder=\"Search SKU or name...\"]')");await fill('input[placeholder="Search SKU or name..."]',merchant.profile.product.sku);await wait(`document.body.textContent.includes(${JSON.stringify(merchant.profile.product.sku)})`);
  assert.equal(await evaluate(`document.body.textContent.includes(${JSON.stringify(other.profile.product.sku)})`),false);
  assert.equal(await evaluate("document.body.textContent.includes('(៛')"),false,'Catalog must not invent an FX conversion');
  await navigate('/dashboard/orders');await wait("document.body.textContent.includes('KHQR')");
  const orders=await evaluate(`fetch(${JSON.stringify(api.href.replace(/\/$/,'')+'/orders/?shop_id='+other.shop_id)},{credentials:'include'}).then(async r=>({status:r.status,body:await r.json()}))`);
  assert.equal(orders.status,200);assert.ok(orders.body.data.length>=4);assert.equal(JSON.stringify(orders.body).includes(other.profile.product.sku),false);
  await navigate('/dashboard/analytics');await wait(`document.body.textContent.includes(${JSON.stringify(Number(merchant.order.total).toFixed(2))})`);
  assert.ok(await evaluate("document.body.textContent.includes('owner attestations, not bank verification')"));
  await navigate('/dashboard/integrations');await wait(`document.body.textContent.includes(${JSON.stringify('SIMULATED '+merchant.id)}) && document.body.textContent.toLowerCase().includes('disabled')`);
  await navigate('/dashboard/settings');await wait("!!document.querySelector('[aria-label=\"Response language\"]')");
  assert.equal(await evaluate("document.querySelector('[aria-label=\"Response language\"]').value"),merchant.profile.preferred_language);
  await screenshot('actual-merchant-'+merchant.id);
});

test('real inbox saves a reply without claiming delivery and rejects foreign history',{timeout:90000},async()=>{
  await navigate('/dashboard/inbox');await wait("!!document.querySelector('input[placeholder^=\"Type\"]')");
  await fill('input[placeholder^="Type"]','SIMULATED UI owner handoff reply');await evaluate("document.querySelector('button[aria-label=\"Save reply\"]').click()");
  await wait("document.body.textContent.includes('SIMULATED UI owner handoff reply') && document.body.textContent.includes('Saved; awaiting submission') && document.body.textContent.includes('Live delivery disabled')");
  const denied=await evaluate(`fetch(${JSON.stringify(api.href.replace(/\/$/,'')+'/seller/inbox/'+merchants[0].conversation_id)},{credentials:'include'}).then(r=>r.status)`);assert.equal(denied,404);
  await screenshot('actual-inbox');
});

test('real staff login cannot view owner analytics/settings',{timeout:60000},async()=>{
  await logout();await login('staff-'+merchants[4].email,merchants[4].password,'/dashboard/inbox');
  await navigate('/dashboard/settings');await wait("document.body.textContent.includes('Access denied')");
  await navigate('/dashboard/analytics');await wait("document.body.textContent.includes('Access denied')");
  assert.deepEqual(faults,[]);
});

test('a cookie-less browser request cannot inherit another relay session',{timeout:60000},async()=>{
  await cdp('Network.clearBrowserCookies');
  const status=await evaluate(`fetch(${JSON.stringify(api.href.replace(/\/$/,'')+'/auth/session')},{credentials:'omit'}).then(r=>r.status)`);
  assert.equal(status,401);
  await navigate('/dashboard');await wait("location.pathname==='/login'");
});

if(process.env.TOKOAI_RELEASE_HELP==='1')test('owners and staff can find honest help and privacy guidance',{timeout:60000},async()=>{
  await login(merchants[0].email,merchants[0].password);
  await viewport(1280,900);await navigate('/dashboard/help');await wait("document.querySelector('h1')?.textContent==='Merchant help'");
  assert.equal(await evaluate("!!document.querySelector('nav[aria-label=\"Owner setup guides\"]')"),true);
  assert.equal(await evaluate("document.body.textContent.includes('External support contact details are not yet configured')"),true);
  assert.equal(await evaluate("document.querySelectorAll('main section').length"),4);
  await screenshot('release-help-desktop');
  await logout();await login('staff-'+merchants[0].email,merchants[0].password,'/dashboard/inbox');
  await viewport(390,844);await navigate('/dashboard/help');await wait("document.querySelector('h1')?.textContent==='Merchant help'");
  assert.equal(await evaluate("!!document.querySelector('nav[aria-label=\"Owner setup guides\"]')"),false);
  assert.equal(await evaluate("document.querySelector('main').scrollWidth<=document.querySelector('main').clientWidth"),true);
  assert.equal(await evaluate("!!document.querySelector('a[aria-label=\"Open merchant help\"]')"),true);
  assert.equal(await evaluate("Array.from(document.querySelectorAll('header button,header a[aria-label=\"Open merchant help\"]')).filter(e=>getComputedStyle(e).display!=='none').every(e=>{const r=e.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth})"),true,'Mobile topbar clips a visible control');
  await screenshot('release-help-mobile');assert.deepEqual(faults,[]);
});

if(process.env.TOKOAI_PILOT_FOCUS_MODAL==='1')test('mobile modal remains above navigation and accepts an actual pointer save',{timeout:60000},async()=>{
  assert.equal(process.env.TOKOAI_PILOT_FOCUS_MODAL,'1');
  await navigate('/dashboard/knowledge-base');await wait("document.body.textContent.includes('B9-UI-301')");
  await viewport(390,844);await click('Add Product Manually');await wait("!!document.querySelector('[role=dialog]')");
  await fill('[aria-label="Product name"]','SIMULATED Touchpoint item');await fill('[aria-label="Retail price USD"]','2.00');await fill('[aria-label="Available stock"]','1');await fill('[aria-label="Product SKU"]','B9-UI-MODAL-401');
  const point=await evaluate(`(()=>{const b=Array.from(document.querySelectorAll('button')).find(e=>e.textContent.trim()==='Add to Catalog');b.scrollIntoView({block:'center'});const r=b.getBoundingClientRect();return {x:r.x+r.width/2,y:r.y+r.height/2,hit:document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)?.closest('button')===b};})()`);
  assert.equal(point.hit,true,'Bottom navigation obscures the modal save action');assert.ok(point.y<844&&point.y>0);
  await screenshot('actual-mobile-modal-hit-test');
  await cdp('Input.dispatchMouseEvent',{type:'mousePressed',button:'left',clickCount:1,x:point.x,y:point.y});await cdp('Input.dispatchMouseEvent',{type:'mouseReleased',button:'left',clickCount:1,x:point.x,y:point.y});
  await wait("!document.querySelector('[role=dialog]') && document.body.textContent.includes('B9-UI-MODAL-401')");
});


if(process.env.TOKOAI_PRODUCT_BROWSER==='1') {
  test('product excellence: saved identity and multi-turn preview use actual catalog facts', {timeout:90000}, async()=>{
    await viewport(1440,1000);await login(merchants[0].email,merchants[0].password);
    await navigate('/dashboard/settings');await wait("!!document.querySelector('[aria-label=\"Assistant name\"]')");
    await fill('[aria-label="Assistant name"]','Sokha');await fill('[aria-label="Opening hours"]','Tuesday?Sunday, 08:00?17:00');
    await evaluate(`(()=>{const e=document.querySelector('[aria-label="Response language"]');e.value='en';e.dispatchEvent(new Event('change',{bubbles:true}));})()`);
    await click('Save settings');await wait("document.body.textContent.includes('AI safeguards and tone saved.')");
    await navigate('/dashboard/settings');await wait("document.querySelector('[aria-label=\"Assistant name\"]')?.value==='Sokha'");
    await navigate('/dashboard/ai-setup');await wait("!!document.querySelector('[aria-label=\"Preview question\"]')");
    const sku=merchants[0].profile.product.sku;
    await fill('[aria-label="Preview question"]',sku+' price');await click('Send');await wait("document.querySelectorAll('[role=log] .whitespace-pre-wrap').length===2");
    await fill('[aria-label="Preview question"]','price?');await click('Send');await wait("document.querySelectorAll('[role=log] .whitespace-pre-wrap').length===4");
    assert.ok(await evaluate(`document.querySelector('[role=log]').textContent.includes(${JSON.stringify(sku)}) && document.querySelector('[role=log]').textContent.includes('$24.00')`));
    await fill('[aria-label="Preview question"]','size M?');await click('Send');await wait("document.querySelectorAll('[role=log] .whitespace-pre-wrap').length===6");
    assert.equal(await evaluate("document.body.textContent.includes('local preview response')"),true);
    await viewport(360,1000);assert.equal(await evaluate("(()=>{const e=document.querySelector('[aria-label=\"Preview question\"]'),r=e.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth&&r.width>100})()"),true);
    await screenshot('product-preview-mobile');await viewport(1440,1000);await screenshot('product-preview-desktop');
    await evaluate("document.querySelector('[aria-label=\"Clear preview conversation\"]').click()");await wait("document.querySelectorAll('[role=log] .whitespace-pre-wrap').length===0");
    await navigate('/dashboard/settings');await wait("!!document.querySelector('[aria-label=\"Response language\"]')");
    await evaluate(`(()=>{const e=document.querySelector('[aria-label="Response language"]');e.value=${JSON.stringify(merchants[0].profile.preferred_language)};e.dispatchEvent(new Event('change',{bubbles:true}));})()`);
    await click('Save settings');await wait("document.body.textContent.includes('AI safeguards and tone saved.')");
  });
  test('product excellence: exact variant editing persists and restores reviewed stock', {timeout:90000}, async()=>{
    await viewport(1440,1000);await navigate('/dashboard/knowledge-base');await wait("!!document.querySelector('input[placeholder=\"Search SKU or name...\"]')");await fill('input[placeholder="Search SKU or name..."]',merchants[0].profile.product.sku);await wait("document.body.textContent.includes('B9-LOOM-101')");
    const label='Edit '+merchants[0].profile.product.name;
    await evaluate(`document.querySelector('button[aria-label='+JSON.stringify(${JSON.stringify(label)})+']').click()`);
    await wait("!!document.querySelector('dialog[open] input[aria-label=\"Stock for variant 1\"]')");
    const original=await evaluate("document.querySelector('[aria-label=\"Stock for variant 1\"]').value");
    await fill('[aria-label="Stock for variant 1"]',String(Number(original)+1));await click('Save product');await wait("!document.querySelector('dialog[open]')");
    await wait(`document.querySelector('button[aria-label='+JSON.stringify(${JSON.stringify(label)})+']')`);
    await evaluate(`document.querySelector('button[aria-label='+JSON.stringify(${JSON.stringify(label)})+']').click()`);await wait(`document.querySelector('[aria-label="Stock for variant 1"]')?.value===${JSON.stringify(String(Number(original)+1))}`);
    await viewport(390,1000);await screenshot('product-variant-editor-mobile');
    await fill('[aria-label="Stock for variant 1"]',original);await click('Save product');await wait("!document.querySelector('dialog[open]')");
  });
  test('product excellence: mobile More navigation exposes assistant and workspace pages', {timeout:60000}, async()=>{
    await viewport(360,1000);await navigate('/dashboard');await wait("!!document.querySelector('button[aria-haspopup=dialog]')");
    await evaluate("document.querySelector('button[aria-haspopup=dialog]').click()");await wait("!!document.querySelector('dialog[open]')");
    assert.equal(await evaluate("['/dashboard/ai-setup','/dashboard/settings','/dashboard/customers','/dashboard/analytics','/dashboard/integrations'].every(href=>!!document.querySelector('dialog[open] a[href=\"'+href+'\"]'))"),true);
    assert.equal(await evaluate("!!document.activeElement.closest('dialog')"),true);await screenshot('product-mobile-navigation');
    await evaluate("document.querySelector('dialog[open] a[href=\"/dashboard/ai-setup\"]').click()");await wait("location.pathname==='/dashboard/ai-setup' && !document.querySelector('dialog[open]')");
    await viewport(1440,1000);
  });
  test('product excellence: actual orders load and a transport error never becomes empty sales', {timeout:60000}, async()=>{
    await navigate('/dashboard/orders');await wait("Array.from(document.querySelectorAll('button')).some(b=>b.textContent.trim()==='Manage fulfillment')");
    assert.ok(await evaluate("Array.from(document.querySelectorAll('button')).filter(b=>b.textContent.trim()==='Manage fulfillment').length>=4"));
    assert.equal(await evaluate("document.body.textContent.includes('KHR estimate')"),false);
    await screenshot('product-orders-loaded-desktop');
    blockOrders=true;await navigate('/dashboard/orders');await wait("document.body.textContent.includes('Orders could not be loaded')");
    assert.equal(await evaluate("document.body.textContent.includes('No Matching Orders Found')"),false);
    blockOrders=false;await click('Retry');await wait("Array.from(document.querySelectorAll('button')).some(b=>b.textContent.trim()==='Manage fulfillment')");
    await viewport(390,1000);await screenshot('product-orders-mobile');await viewport(1440,1000);
  });
}

if(process.env.TOKOAI_PRODUCT_V2_BROWSER==='1'){
  test('product v2: longer natural budget conversation never creates orders', {timeout:120000}, async()=>{
    const orderCount=()=>evaluate(`fetch(${JSON.stringify(api.href.replace(/\/$/,'')+'/orders/')},{credentials:'include'}).then(r=>r.json()).then(v=>v.data.length)`);
    const beforeCount=await orderCount();
    await navigate('/dashboard/ai-setup');await wait("!!document.querySelector('[aria-label=\"Preview question\"]')");
    let count=0;
    const ask=async text=>{await fill('[aria-label="Preview question"]',text);await click('Send');count+=2;await wait(`document.querySelectorAll('[role=log] .whitespace-pre-wrap').length===${count}`);return evaluate("[...document.querySelectorAll('[role=log] .whitespace-pre-wrap')].at(-1).textContent");};
    await ask('Do you have black shirts?');
    const budget=await ask('Something under $15');assert.ok(budget.includes('$12.00')&&!budget.includes('$18.00'));
    await ask('What about white?');await ask('Do you have size L?');await ask('I want two');
    const shipping=await ask('How much including delivery?');assert.equal(/\$\d/.test(shipping),false,'Unknown delivery must not become a quoted total');
    const price=await ask('price?');assert.ok(price.includes('$12.00')&&!price.includes('V2-COTTON-1')&&!price.includes('available:'));
    await viewport(390,1000);await screenshot('v2-natural-conversation-mobile');await viewport(1440,1000);await screenshot('v2-natural-conversation-desktop');
    assert.equal(await orderCount(),beforeCount,'Read-only preview must not create checkout effects');
  });
  test('product v2: mobile catalog search and pages keep rendering bounded', {timeout:90000}, async()=>{
    await viewport(390,1000);await navigate('/dashboard/knowledge-base');await wait("!!document.querySelector('input[placeholder=\"Search SKU or name...\"]')");
    assert.equal(await evaluate("(()=>{const r=document.querySelector('input[placeholder=\"Search SKU or name...\"]').getBoundingClientRect();return r.width>100&&r.left>=0&&r.right<=innerWidth})()"),true);
    await fill('input[placeholder="Search SKU or name..."]','V2-SCALE');await wait("document.body.textContent.includes('of 600 products')");
    assert.equal(await evaluate("document.querySelectorAll('button[aria-label^=\"Edit Scale pantry rice\"]').length"),24);
    await click('Next');await wait("document.body.textContent.includes('Showing 25')");await screenshot('v2-catalog-page-mobile');
    await fill('input[placeholder="Search SKU or name..."]','V2-COTTON-1');await wait("!!document.querySelector('button[aria-label=\"Edit Everyday cotton shirt\"]')");
    assert.equal(await evaluate("document.querySelectorAll('button[aria-label^=\"Edit Scale pantry rice\"]').length"),0);
    await viewport(1440,1000);
  });
}

after(async()=>{
  await fs.writeFile(path.join(artifacts,'interception-errors.json'),JSON.stringify(interceptionErrors,null,2));
  await fs.writeFile(path.join(artifacts,'actual-requests.json'),JSON.stringify(requests,null,2));
  await fs.writeFile(path.join(artifacts,'scope.json'),JSON.stringify({real_application_api:true,external_requests_denied:true,api_fixtures_used:false,catalog_transport_outage_injected:true,primary_merchants:5,additional_browser_only_support_owner:1},null,2));
  try{if(cdp)await Promise.race([cdp('Browser.close'),delay(3000)]);}catch{}
  if(ws)ws.close();if(child&&child.exitCode===null&&!child.killed)child.kill();
});
