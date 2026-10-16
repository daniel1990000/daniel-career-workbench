const assert=require('node:assert/strict'),fs=require('node:fs'),os=require('node:os'),path=require('node:path'),{execFileSync}=require('node:child_process');
const Z=require('../../dist/pair-zip.js');
const html=fs.readFileSync('dist/index.html','utf8');assert(html.includes('src="pair-zip.js"'));assert(html.indexOf('src="pair-zip.js"')<html.indexOf('src="app.js"'));
(async()=>{
 const rows=JSON.parse(fs.readFileSync('authoring/search_october16/ranked_records.json'));
 const job=rows.find(r=>r.route==='income'),requests=[];
 const result=await Z.pair(job,async url=>{requests.push(url);const data=fs.readFileSync(path.join('dist',url));return{ok:true,arrayBuffer:async()=>data};});
 assert.equal(requests.length,5);assert(requests.every(x=>x.startsWith(job.client_pair_folder+'/')));
 const temp=fs.mkdtempSync(path.join(os.tmpdir(),'career-pair-'));const output=path.join(temp,'pair.zip');fs.writeFileSync(output,result);
 execFileSync('python',['-c','import sys,zipfile,pathlib\nz=zipfile.ZipFile(sys.argv[1]);assert z.testzip() is None;assert len(z.namelist())==5\nfor name in z.namelist():assert z.read(name)==(pathlib.Path(sys.argv[2])/name).read_bytes()\n',output,path.join('dist',job.client_pair_folder)]);
 await assert.rejects(()=>Z.pair({client_pair_folder:'https://other.example/files'},async()=>{}));
 await assert.rejects(()=>Z.pair(job,async()=>({ok:false})));
 fs.rmSync(temp,{recursive:true});console.log('PASS: application-pair download builds a valid ZIP with five byte-identical source files; path and download failures are handled.');
})().catch(error=>{console.error(error);process.exit(1);});
