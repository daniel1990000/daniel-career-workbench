import fs from 'node:fs';
import {originalRuntime} from './build-runtime.mjs';
import {identity} from '../career-ops/core.mjs';
import {createRequire} from 'node:module';
const require=createRequire(import.meta.url),W=require('../../dist/workbench-core.js');
const {window}=originalRuntime(),jobs=W.rows(window.CAREER_DATA,window.CAREER_SCOPE),owners=new Map();
for(const j of jobs)for(const url of [j.url,j.application_url,...(j.source_urls||[])].filter(u=>typeof u==='string'&&/^https:/.test(u))){const key=identity(url);if(!owners.has(key))owners.set(key,new Set());owners.get(key).add(j.uid);}
const hunt=JSON.parse(fs.readFileSync('authoring/search_october18/dashboard-data.json'));
const byKey={};for(const r of hunt.leads){const matches=owners.get(r.key);if(matches?.size===1)byKey[r.key]=[...matches][0];}
const rankings=JSON.parse(fs.readFileSync('authoring/workbench/rankings.json')).records;
const value={schema:1,byKey,rankings:Object.fromEntries(rankings.map(r=>[r.uid,r]))};
const text='window.CAREER_BROWSE_MATCHES = '+JSON.stringify(value)+';\n',out='dist/to-apply-matches.js';
if(process.argv.includes('--check')){if(fs.readFileSync(out,'utf8')!==text)throw Error('To apply identity/rank bindings are stale.');}else fs.writeFileSync(out,text);
console.log(JSON.stringify({matches:Object.keys(byKey).length,rankings:rankings.length}));
