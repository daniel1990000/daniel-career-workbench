import test from 'node:test';
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
import {mkdtemp,mkdir,writeFile,rm,readFile,realpath} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import path from 'node:path';
import {spawnSync} from 'node:child_process';

const require=createRequire(import.meta.url);
const braces=require('../vendor/braces');
const utils=require('../vendor/braces/lib/utils');
const controlled=error=>error instanceof SyntaxError&&error.message==='Brace pattern nesting exceeds maximum depth (128)';
const nested=(open,close,depth=4500)=>open.repeat(depth)+'a'+close.repeat(depth);
function deepAst(){
 const root={type:'root',nodes:[]};let parent=root;
 for(let i=0;i<4500;i++){
  const node={type:'brace',open:true,close:true,commas:0,ranges:0,nodes:[],parent};
  parent.nodes.push(node);parent=node;
 }
 parent.nodes.push({type:'text',value:'a'});return root;
}

for(const method of ['compile','expand','stringify']){
 test(`${method} rejects deep braces and parentheses before stack exhaustion`,()=>{
  for(const [open,close] of [['{','}'],['(',')']])assert.throws(()=>braces[method](nested(open,close)),controlled);
 });
 test(`${method} cannot bypass the fixed guard with options or direct AST input`,()=>{
  assert.throws(()=>braces[method](nested('{','}'),{maxDepth:Infinity,maxLength:Infinity,rangeLimit:false}),controlled);
  assert.throws(()=>braces[method](deepAst()),controlled);
 });
 test(`${method} bounds cyclic AST child lists`,()=>{
  const root={type:'root',nodes:[]};root.nodes.push(root);
  assert.throws(()=>braces[method](root),controlled);
 });
 test(`${method} preserves boundary nesting and escaped, quoted and class literals`,()=>{
  for(const [input,expected] of [
   [nested('{','}',128),nested('{','}',128)],
   [nested('(',')',128),nested('(',')',128)],
   ['\\{'.repeat(1000),'{'.repeat(1000)],
   ['"'+'{'.repeat(1000)+'"','{'.repeat(1000)],
   ['['+'('.repeat(1000)+']','['+'('.repeat(1000)+']'],
  ])assert.deepEqual(braces[method](input),method==='expand'?[expected]:expected);
 });
}

test('array helpers reject cyclic arrays with a controlled error',()=>{
 const value=[];value.push(value);assert.throws(()=>utils.flatten(value),controlled);
});
test('default, array, create and parse APIs enforce the same maximum',()=>{
 const input=nested('{','}',129);
 for(const call of [()=>braces(input),()=>braces([input]),()=>braces.create(input),()=>braces.parse(input)])assert.throws(call,controlled);
});
test('expand bounds self-referencing and two-node ancestor cycles',()=>{
 for(const twoNodes of [false,true]){
  const first={type:'paren',nodes:[]},second={type:'paren',nodes:[],parent:first};first.parent=twoNodes?second:first;
  assert.throws(()=>braces.expand({type:'root',nodes:[first]}),controlled);
 }
});
test('security limits work in an isolated process with a smaller V8 stack',()=>{
 const script=`const assert=require('node:assert/strict'),b=require(${JSON.stringify(require.resolve('../vendor/braces'))});for(const method of ['compile','expand','stringify'])assert.throws(()=>b[method]('{'.repeat(4500)+'a'+'}'.repeat(4500)),e=>e instanceof SyntaxError&&/maximum depth/.test(e.message));`;
 const result=spawnSync(process.execPath,['--stack-size=256','-e',script],{encoding:'utf8',timeout:5000});
 assert.equal(result.error,undefined);assert.equal(result.signal,null);assert.equal(result.status,0,result.stderr);
});
test('installed vinext glob consumer use the patched source and preserve matches',async t=>{
 const root=await mkdtemp(path.join(tmpdir(),'braces-consumer-'));t.after(()=>rm(root,{recursive:true,force:true}));
 await mkdir(path.join(root,'src','app'),{recursive:true});
 for(const name of ['app/page.tsx','helpers.ts','other.js','component.jsx','.hidden.ts','skip.test.ts'])await writeFile(path.join(root,'src',name),'');
 for(const consumer of ['vite-plugin-dynamic-import']){
  const fromConsumer=createRequire(require.resolve(consumer)),globPath=fromConsumer.resolve('fast-glob');
  const fromGlob=createRequire(globPath),fromMatcher=createRequire(fromGlob.resolve('micromatch'));
  const installed=fromMatcher('braces'),metadata=fromMatcher('braces/package.json');
  assert.equal(metadata.name,'@daniel-workbench/braces');assert.equal(metadata.version,'3.0.3-daniel.1');
  const installedRoot=path.dirname(await realpath(fromMatcher.resolve('braces')));
  for(const name of ['index.js','lib/depth.js','lib/parse.js','lib/compile.js','lib/expand.js','lib/stringify.js','lib/utils.js']){
   assert.deepEqual(await readFile(path.join(installedRoot,name)),await readFile(new URL('../vendor/braces/'+name,import.meta.url)));
  }
  assert.throws(()=>installed.compile(nested('{','}')),controlled);
  const glob=fromConsumer('fast-glob');
  assert.deepEqual(glob.sync('src/**/*.{js,ts,tsx}',{cwd:root,ignore:['**/*.test.*']}).sort(),['src/app/page.tsx','src/helpers.ts','src/other.js']);
  assert.throws(()=>glob.generateTasks('src/'+nested('{','}').replace('a','a,b')+'/*.js'),controlled);
 }
});
