import fs from 'node:fs';import{createHash}from'node:crypto';import{createRequire}from'node:module';const {key:identity}=createRequire(import.meta.url)('../../dist/priority-score-core.js');
const p='authoring/search_october20/priority-scores.json',s=JSON.parse(fs.readFileSync(p));
if(createHash('sha256').update(fs.readFileSync(s.source.reference)).digest('hex')!==s.source.sha256)throw Error('Score review binding changed');
const byKey={},byUID={};for(const r of s.records){const c=Object.values(r.components);if(c.length!==3||!c.every(Number.isFinite)||c.some((v,i)=>v<0||v>[60,25,15][i])||r.total!==(r.decision==='Archive'?0:c.reduce((a,b)=>a+b,0)))throw Error('Invalid score '+r.id);byKey[identity(r.url)]=r;for(const uid of r.uids){if(byUID[uid])throw Error('Duplicate score UID');byUID[uid]=r;}}
const text='window.CAREER_PRIORITY_SCORES = '+JSON.stringify({schema:1,method:s.method,byKey,byUID}).replace(/</g,'\\u003c')+';\n',out='dist/priority-scores-data.js';
if(process.argv.includes('--check')){if(fs.readFileSync(out,'utf8')!==text)throw Error('Priority scores are stale');}else fs.writeFileSync(out,text);
