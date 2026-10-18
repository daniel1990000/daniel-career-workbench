const {test}=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path'),crypto=require('node:crypto');
const Pair=require('../../dist/pair-zip.js');
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
test('current packet downloads bind exact reviewed files while original URLs and tracking identities remain available',async()=>{
 const {originalRuntime}=await import('./build-runtime.mjs'),raw=originalRuntime(),registry=JSON.parse(fs.readFileSync('authoring/workbench/promoted-leads.json'));
 assert.equal(raw.promotedRecords,JSON.stringify(registry.records));
 const updates=JSON.parse(fs.readFileSync('authoring/search_october18/packet-updates.json')).updates;
 const jobs=Object.values(raw.window.CAREER_DATA).filter(Array.isArray).flat();
 for(const [uid,u]of Object.entries(updates)){
  const j=jobs.find(j=>j.uid===uid);assert(j);assert.equal(j.resume_path,u.resume_path);assert.equal(j.letter_path,u.letter_path);
  const manifest=JSON.parse(fs.readFileSync('dist/'+u.client_pair_folder+'/manifest.json'));
  for(const f of manifest.files)assert.equal(hash(fs.readFileSync('dist/'+u.client_pair_folder+'/'+f.name)),f.sha256);
  for(const p of Object.values(j.historical_document_paths||{}))if(p)assert(fs.existsSync('dist/'+p),'Historical download removed: '+p);
  const requested=[];const bytes=await Pair.pair(j,async file=>{requested.push(file);const b=fs.readFileSync('dist/'+file);return {ok:true,arrayBuffer:async()=>b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength)};});
  assert.equal(requested.length,8);assert.equal(bytes[0],0x50);assert.equal(bytes[1],0x4b);
  require('node:child_process').execFileSync('python',['-c','import sys,io,zipfile,pathlib;z=zipfile.ZipFile(io.BytesIO(sys.stdin.buffer.read()));p=pathlib.Path(sys.argv[1]);assert z.testzip() is None;assert len(z.namelist())==8;assert all(z.read(n)==(p/n).read_bytes() for n in z.namelist())','dist/'+u.client_pair_folder],{input:bytes});
  await assert.rejects(()=>Pair.pair({...j,current_pair_files:[...u.current_pair_files.slice(0,7),'search-october18/O18-999/manifest.json']},()=>{}),/exact packet/);
  assert.equal(j.uid,uid);assert(!j.applied_at&&!j.submitted_date); // Source overlays never invent browser outcomes.
 }
});
