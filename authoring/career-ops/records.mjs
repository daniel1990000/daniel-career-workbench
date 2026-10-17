/** Bounded structured record inspection. Never dumps monolithic dashboard JS. */
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {readDashboard,identity} from './core.mjs';
import {historyIndex,historyDecision} from './review.mjs';
const args=process.argv.slice(2),get=(key,fallback)=>{const i=args.indexOf(key);return i<0?fallback:args[i+1];};
if(args.some(x=>x.startsWith('--')&&!['--query','--uid','--key','--limit','--excerpt','--history'].includes(x)))throw Error('Unknown option. Use --query TEXT, --uid UID, --key URL, --limit 1..50, --excerpt 0..1000, --history.');
const limit=Number(get('--limit',20)),excerpt=Number(get('--excerpt',300));
if(!Number.isInteger(limit)||limit<1||limit>50||!Number.isInteger(excerpt)||excerpt<0||excerpt>1000)throw Error('Limit must be 1..50; excerpt must be 0..1000.');
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..'),{rows}=readDashboard(root+'/dist');
const query=get('--query','').toLowerCase(),uid=get('--uid',null),url=get('--key',null);
if(!query&&!uid&&!url)throw Error('Choose --query, --uid or --key to keep output bounded.');
const matches=rows.filter(r=>(!uid||r.uid===uid)&&(!url||[r.url,r.application_url].filter(Boolean).some(u=>identity(u)===identity(url)))&&(!query||[r.employer,r.title,r.id,r.uid,r.url,r.requisition].join(' ').toLowerCase().includes(query)));
const index=args.includes('--history')?historyIndex(root,new Date().toISOString()):null;
const bounded=v=>typeof v==='string'?v.slice(0,excerpt):JSON.stringify(v??'').slice(0,excerpt);
console.log(JSON.stringify({total:matches.length,returned:Math.min(limit,matches.length),truncated:matches.length>limit,browser_history:'Unknown; source records do not establish submission status.',...(url&&index?{history_lookup:historyDecision({url},index)}:{}),records:matches.slice(0,limit).map(r=>({uid:r.uid,id:r.id,employer:r.employer,title:r.title,url:r.url,application_url:r.application_url,requisition:r.requisition,source_status:r.status,gaps:Object.fromEntries(Object.entries(r).filter(([k])=>/gap|requirement|hold|risk|warning/.test(k)).map(([k,v])=>[k,bounded(v)])),...(index?{history:historyDecision(r,index)}:{})}))},null,2));
