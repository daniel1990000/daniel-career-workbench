import fs from 'node:fs';import path from 'node:path';import {createHash} from 'node:crypto';
import workday from '../../career-ops/vendor/providers/workday.mjs';import {makeHttpCtx} from '../../career-ops/vendor/providers/_http.mjs';
const dir='authoring/search_october18/expansion/workday';fs.mkdirSync(dir,{recursive:true});
const boards=[
{name:'Ontario Power Generation',careers_url:'https://opg.wd3.myworkdayjobs.com/OPG_Careers',max_pages:25},
{name:'Hydro One',careers_url:'https://hydroone.wd3.myworkdayjobs.com/External',max_pages:25},
{name:'Metrolinx',careers_url:'https://metrolinx.wd3.myworkdayjobs.com/Metrolinx',max_pages:25},
{name:'Ontario Health',careers_url:'https://ontariohealth.wd3.myworkdayjobs.com/External',max_pages:25},
{name:'Toronto Metropolitan University',careers_url:'https://torontomu.wd3.myworkdayjobs.com/External',max_pages:25},
{name:'York University',careers_url:'https://yorku.wd3.myworkdayjobs.com/Jobs',max_pages:25},
{name:'University of Waterloo',careers_url:'https://uwaterloo.wd3.myworkdayjobs.com/Jobs',max_pages:25},
{name:"Queen's University",careers_url:'https://queensu.wd3.myworkdayjobs.com/Jobs',max_pages:25},
{name:'McMaster University',careers_url:'https://mcmaster.wd3.myworkdayjobs.com/Jobs',max_pages:25},
{name:'Toronto Hydro',careers_url:'https://torontohydro.wd3.myworkdayjobs.com/External',max_pages:25},
{name:'Alectra Utilities',careers_url:'https://alectra.wd3.myworkdayjobs.com/External',max_pages:25},
{name:'Enbridge',careers_url:'https://enbridge.wd3.myworkdayjobs.com/External',max_pages:25},
{name:'Ontario Teachers Pension Plan',careers_url:'https://otpp.wd3.myworkdayjobs.com/External',max_pages:25},
{name:'Toronto Public Library',careers_url:'https://tpl.wd3.myworkdayjobs.com/External',max_pages:25}
];
const ctx=makeHttpCtx();let cursor=0;let out=[];
async function worker(){while(cursor<boards.length){const b=boards[cursor++];const r={board:b,provider:'workday',checked_at:new Date().toISOString(),jobs:[]};try{r.jobs=await workday.fetch(b,ctx);r.sha256=createHash('sha256').update(JSON.stringify(r.jobs)).digest('hex');}catch(e){r.error=String(e.message);r.status=e.status||null;r.error_body=e.body||null;}const file=path.join(dir,`${b.name.toLowerCase().replace(/[^a-z0-9]+/g,'-')}.json`);fs.writeFileSync(file,JSON.stringify(r));out.push({name:b.name,source:b.careers_url,file,jobs:r.jobs.length,hash:r.sha256,error:r.error,status:r.status});}}
await Promise.all(Array.from({length:4},worker));fs.writeFileSync(path.join(dir,'manifest.json'),JSON.stringify(out,null,2));console.log(JSON.stringify(out,null,2));
