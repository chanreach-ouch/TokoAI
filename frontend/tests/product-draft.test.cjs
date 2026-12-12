const test = require('node:test');
const assert = require('node:assert/strict');
const ts = require('typescript');
const fs = require('node:fs');
const vm = require('node:vm');
const moduleObject = {exports:{}};
vm.runInNewContext(ts.transpileModule(fs.readFileSync('src/lib/product-draft.ts','utf8'),{compilerOptions:{module:ts.ModuleKind.CommonJS}}).outputText,{module:moduleObject,exports:moduleObject.exports});
const {reviewedProductDraft:valid} = moduleObject.exports;
const {manualCatalogDraft:manual,stockAdjustment:adjust}=moduleObject.exports;
test('image drafts require merchant price and integral stock without fallback prices',()=>{
  assert.equal(valid({name:'Tee',price:10.25,stock:0}),true);
  for(const price of [undefined,null,NaN,Infinity,0,-1,1.001,'18'])assert.equal(valid({name:'Tee',price,stock:0}),false);
  for(const stock of [undefined,null,NaN,-1,1.5,'30'])assert.equal(valid({name:'Tee',price:10,stock}),false);
  assert.equal(valid({name:' ',price:10,stock:3}),false);
});

test('manual catalog values never invent stock, variants, cost or claims',()=>{
  const fields={name:'Pilot lentils',price:'3.25',stock:'0',floor:'',cost:'',variants:''};
  const result=manual(fields);
  assert.equal(result.cost_price_usd,undefined);assert.equal(result.stock,0);assert.equal(result.variants.length,0);assert.equal(result.min_negotiation_price,3.25);
  assert.equal(manual({...fields,cost:'0'}).cost_price_usd,0);
  for(const change of [{price:''},{stock:''},{stock:'1.5'},{floor:'4'},{cost:'-1'},{variants:'M: 2'},{variants:'M: 0, m: 0'},{variants:'M: -1'}])assert.throws(()=>manual({...fields,...change}));
  assert.equal(manual({...fields,stock:'2',variants:'M: 2'}).variants[0].stock,2);
});

test('stock adjustments bind to the exact displayed stock snapshot',()=>{
  assert.deepEqual({...adjust({stock:4},1)},{stock:5,expected_stock:4});
  assert.deepEqual({...adjust({stock:0},-1)},{stock:0,expected_stock:0});
});
