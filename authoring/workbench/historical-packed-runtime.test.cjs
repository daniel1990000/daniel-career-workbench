const {test}=require('node:test');
const assert=require('node:assert/strict');
const {spawnSync}=require('node:child_process');

test('historical packed replacement accepts only the canonical wrapper and exact legacy value',async()=>{
  const {packWindow}=await import('./packed-runtime.mjs');
  const {readLegacyWindowValue,verifyCanonicalPackedReplacement}=await import('./historical-packed-runtime.mjs');
  const legacy='window.OCTOBER16_BATCH = {"meta":{"status":"complete"},"rows":[{"id":"O16-001","url":"https://example.test/a","outcome":null}]};\n';
  const baseline=readLegacyWindowValue(legacy,'OCTOBER16_BATCH');
  const packed=packWindow({OCTOBER16_BATCH:baseline});
  assert.deepEqual(verifyCanonicalPackedReplacement(packed,legacy,'OCTOBER16_BATCH'),baseline);
  assert.throws(()=>verifyCanonicalPackedReplacement(packed.replace('const module=undefined','const module=null'),legacy,'OCTOBER16_BATCH'),/packed/i);
  assert.throws(()=>verifyCanonicalPackedReplacement(packWindow({OCTOBER16_BATCH:{...baseline,rows:[]}}),legacy,'OCTOBER16_BATCH'),/baseline/i);
  assert.throws(()=>verifyCanonicalPackedReplacement(packWindow({OCTOBER16_BATCH:baseline,EXTRA:true}),legacy,'OCTOBER16_BATCH'),/window keys/i);
  assert.throws(()=>readLegacyWindowValue(legacy+'throw Error(1);','OCTOBER16_BATCH'),/format/i);
});

test('pack-window CLI accepts structured JSON stdin and emits the canonical format',async()=>{
  const {packWindow}=await import('./packed-runtime.mjs');
  const values={OCTOBER16_BATCH:{rows:[{id:'O16-001',text:'Toronto • é'}]}};
  const run=spawnSync(process.execPath,['authoring/workbench/pack-window-cli.mjs'],{input:JSON.stringify(values),encoding:'utf8'});
  assert.equal(run.status,0,run.stderr);
  assert.equal(run.stdout,packWindow(values));
});
