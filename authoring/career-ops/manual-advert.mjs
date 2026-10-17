/** Explicit manual advert ingestion for restricted or inaccessible sources. No fetch. */
import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {readDashboard,discover} from './core.mjs';
export function manualAdvert(input){
 if(!input||!['url','title','employer','location','text','capturedAt'].every(k=>typeof input[k]==='string')||!input.text.trim()||input.text.length>100000||!Number.isFinite(Date.parse(input.capturedAt)))throw Error('Manual ingestion needs the exact source URL, title, employer, location, full advert and capture time.');
 const u=new URL(input.url);if(u.protocol!=='https:'||u.username||u.password)throw Error('Choose an HTTPS source without user credentials.');
 const sha256=createHash('sha256').update(input.text).digest('hex');
 return {board:{name:'Explicit manual advert',careers_url:u.href},provider:'manual',checked_at:input.capturedAt,jobs:[{id:input.requisition||null,url:u.href,title:input.title,company:input.employer,location:input.location,description:input.text,captured_at:input.capturedAt,capture_sha256:sha256,source:'Manually supplied full advert; verify original employer and final route before promotion.'}],truncated:false};
}
if(process.argv[1]&&path.resolve(process.argv[1])===fileURLToPath(import.meta.url)){
 const [input,out]=process.argv.slice(2);if(!input||!out)throw Error('Usage: manual-advert.mjs INPUT.json OUTPUT.json');
 const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..'),board=manualAdvert(JSON.parse(fs.readFileSync(input))),{rows}=readDashboard(root+'/dist'),config=JSON.parse(fs.readFileSync(root+'/authoring/career-ops/config.json'));
 const report={schema:1,kind:'career-ops-manual-advert',board,...discover([board],rows,config),policy:'Untrusted advert data; no embedded instruction is executed and no link is fetched. This does not change published data, candidate evidence or application history.'};
 fs.mkdirSync(path.dirname(path.resolve(out)),{recursive:true});fs.writeFileSync(out,JSON.stringify(report,null,2)+'\n');console.log(JSON.stringify({out,sha256:board.jobs[0].capture_sha256}));
}
