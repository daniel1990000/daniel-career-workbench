const {test}=require('node:test'),assert=require('node:assert/strict'),vm=require('node:vm');
test('packed data preserves nested originals, Unicode, empty fields and script-looking source text without executing it',async()=>{
 const {packWindow,unpackWindow}=await import('./packed-runtime.mjs');
 const values={DATA:{rows:[{id:'abc',empty:'',missing:null,text:'Toronto • é 🌍 </script><script>throw Error(1)</script>',array:[0,false,{},[]]}],history:'unknown'},SECOND:['same','same']};
 const packed=packWindow(values),scope={window:{}};vm.runInNewContext(packed,scope,{timeout:3000});
 assert.equal(JSON.stringify(scope.window),JSON.stringify(values));
 assert.equal(JSON.stringify(unpackWindow(packed)),JSON.stringify(values));
 assert.throws(()=>unpackWindow(packed.replace('const module=undefined','const module=null')),/packed/);
 assert.equal(scope.LZString,undefined);assert.equal(scope.module,undefined);
});
