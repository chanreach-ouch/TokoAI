const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const ts = require('typescript');
function compile(file, imports = {}, globals = {}) {
  const module = {exports:{}};
  const code = ts.transpileModule(fs.readFileSync(file,'utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2021,jsx:ts.JsxEmit.ReactJSX}}).outputText;
  vm.runInNewContext(code,{module,exports:module.exports,require:name=>imports[name],Intl,...globals});
  return module.exports;
}
test('CSV quotes merchant input and neutralizes spreadsheet formulas',()=>{
  const {csvText} = compile('src/lib/merchant-report.ts');
  assert.equal(csvText([['Name','Address'],['=HYPERLINK("bad")','line1\nline2'],[' @SUM(1)','អតិថិជន'],[0,null]]),
    '"Name","Address"\r\n"\'=HYPERLINK(""bad"")","line1\nline2"\r\n"\' @SUM(1)","អតិថិជន"\r\n"0",""');
});
test('export creates an actual file download and revokes its blob URL',async()=>{
  const events=[], anchor={click:()=>events.push('click'),remove:()=>events.push('remove')};let blob,cleanup;
  const {downloadCSV}=compile('src/lib/merchant-report.ts',{}, {Blob, URL:{createObjectURL:value=>{blob=value;return 'blob:fixture';},revokeObjectURL:value=>events.push(value)},
    setTimeout:fn=>{cleanup=fn;},document:{createElement:()=>anchor,body:{appendChild:()=>events.push('append')}}});
  downloadCSV('actual-records.csv',[['Funds USD'],[0]]);
  assert.equal(anchor.download,'actual-records.csv'); assert.equal(anchor.href,'blob:fixture');
  assert.equal(await blob.text(),'\ufeff"Funds USD"\r\n"0"'.replace(/^\ufeff/,''));
  assert.deepEqual(events,['append','click','remove']);cleanup();assert.equal(events.at(-1),'blob:fixture');
});
test('receipt labels keep owner attestation separate from bank verification',()=>{
  const {receiptLabel}=compile('src/lib/merchant-report.ts');
  assert.equal(receiptLabel('OWNER_ATTESTED_COD'),'COD funds attested by owner');
  assert.equal(receiptLabel('VERIFIED'),'Unverified evidence');
});
test('saved integration identifiers remain unverified in rendered merchant UI',()=>{
  const React=require('react');const {renderToStaticMarkup}=require('react-dom/server');
  const {IntegrationSettings}=compile('src/components/IntegrationSettings.tsx',{
    react:React,'react/jsx-runtime':require('react/jsx-runtime'),'next/link':{default:'a'},
    '@/components/ui/design-system':{Button:props=>React.createElement('button',props),Card:props=>React.createElement('div',props),Input:props=>React.createElement('input',props)},
    '@/lib/api':{},'@/lib/errors':{},'@/context/ToastContext':{useToast:()=>({})},
  });
  const html=renderToStaticMarkup(React.createElement(IntegrationSettings,{data:{shop_exists:true,tiktok_page_id:'saved-page',bakong_merchant_id:'saved-bank',tiktok:{configured:true},bakong:{configured:true}},refresh:()=>{}}));
  assert.ok(html.includes('connection unverified')&&html.includes('bank unverified')&&html.includes('Live delivery is disabled'));
  assert.ok(!html.includes('Bakong Verified')&&!html.includes('API connected'));
});
