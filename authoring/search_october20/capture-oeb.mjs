import fs from 'node:fs';
import provider from '../career-ops/vendor/providers/successfactors.mjs';
import {fetchJson,fetchText} from '../career-ops/vendor/providers/_http.mjs';
const board={name:'Ontario Energy Board',careers_url:'https://careers.oeb.ca/',provider:'successfactors',source_url:'https://www.oeb.ca/about-us/careers'};
let requests=0;const ctx={fetchJson:async(...a)=>{requests++;return fetchJson(...a)},fetchText:async(...a)=>{requests++;return fetchText(...a)}};
try{const jobs=await provider.fetch(board,ctx);const result={board,provider:provider.id,checked_at:new Date().toISOString(),jobs,requests};fs.writeFileSync('authoring/search_october20/oeb-board.json',JSON.stringify(result,null,2)+'\n');console.log(JSON.stringify({count:jobs.length,requests}));}catch(error){fs.writeFileSync('authoring/search_october20/oeb-board.json',JSON.stringify({board,error:error.message,requests,jobs:[]},null,2)+'\n');console.log(error.message);}
