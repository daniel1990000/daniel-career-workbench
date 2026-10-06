import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createHash } from 'node:crypto';
import { readDashboard, urls, duplicateGroups, discover, reconcile } from './core.mjs';
import { resolveAtsApi, checkLivenessViaApi } from './vendor/liveness-api.mjs';
import greenhouse from './vendor/providers/greenhouse.mjs';
import lever from './vendor/providers/lever.mjs';

const here = path.dirname(fileURLToPath(import.meta.url)), root = path.resolve(here, '../..'), dist = path.join(root, 'dist');
const config = JSON.parse(fs.readFileSync(path.join(here, 'config.json')));
const { rows, audit } = readDashboard(dist);
const stamp = new Date().toISOString();
const runDir = path.join(here, 'runs', stamp.replace(/[:.]/g, '-'));
fs.mkdirSync(runDir, { recursive: true });
const cacheIndex = process.argv.indexOf('--scan-cache');
const cacheFile = cacheIndex >= 0 ? process.argv[cacheIndex + 1] : null;
const boards = [];
let requests = 0;
const ctx = { fetchJson: async (url, opts = {}) => {
  const parsed = new URL(url);
  if (parsed.protocol !== 'https:' || !['boards-api.greenhouse.io','boards.greenhouse.io','job-boards.greenhouse.io','job-boards.eu.greenhouse.io','api.lever.co','api.eu.lever.co'].includes(parsed.hostname)) throw Error('Unexpected provider host');
  requests++;
  const response = await fetch(url, { redirect: 'error', signal: AbortSignal.timeout(opts.timeoutMs || 15000) });
  if (!response.ok) throw Error(`HTTP ${response.status}`);
  const raw = await response.text();
  const name = createHash('sha256').update(url).digest('hex').slice(0,16);
  fs.writeFileSync(path.join(runDir, `${name}.json`), raw);
  return JSON.parse(raw);
}};
if (cacheFile) {
  const cached = JSON.parse(fs.readFileSync(cacheFile));
  for (const board of cached) {
    if (!config.boards.some(b => b.careers_url === board.board.careers_url)) throw Error('Cache includes an unconfigured board');
    boards.push(board);
  }
} else {
  for (const entry of config.boards) {
    const provider = [greenhouse, lever].find(p => p.detect(entry));
    if (!provider) { boards.push({ board: entry, error: 'Unsupported board', jobs: [] }); continue; }
    try {
      const jobs = await provider.fetch(entry, ctx);
      boards.push({ board: entry, provider: provider.id, checked_at: new Date().toISOString(), jobs });
      console.log(`${entry.name}: ${jobs.length} postings`);
    } catch (error) { boards.push({ board: entry, provider: provider.id, error: error.message, jobs: [] }); console.log(`${entry.name}: unresolved (${error.message})`); }
  }
}
fs.writeFileSync(path.join(runDir, 'boards.json'), JSON.stringify(boards, null, 2));
const tasks = new Map();
for (const row of rows) {
  const url = urls(row).find(u => { const p = resolveAtsApi(u); return p && p.ats !== 'linkedin'; });
  if (!url) continue;
  if (!tasks.has(url)) tasks.set(url, []);
  tasks.get(url).push(row);
}
const checks = [], overrides = {};
const queue = [...tasks];
// Bounded concurrency, read-only public APIs. No AI calls or browser fallbacks.
for (let i = 0; i < queue.length; i += 4) {
  const batch = await Promise.all(queue.slice(i,i+4).map(async ([url, matching]) => {
    const result = await checkLivenessViaApi(url);
    const checked_at = new Date().toISOString();
    return matching.map(row => {
      const previous = audit.records[row.uid] || null;
      const override = reconcile(previous, result, checked_at, url);
      if (override) overrides[row.uid] = override;
      return { uid: row.uid, id: row.id, employer: row.employer, title: row.title, page: row.page, url, checked_at, provider: resolveAtsApi(url).ats, previous_state: previous?.state || 'not_checked', result: result?.result || 'uncertain', reason: result?.reason || 'API check was inconclusive; earlier audit retained.', effective_state: override?.state || previous?.state || 'unverified' };
    });
  }));
  checks.push(...batch.flat());
  console.log(`API checks: ${Math.min(i+4,queue.length)}/${queue.length}`);
}
const { leads, decisions } = discover(boards, rows, config);
const duplicates = duplicateGroups(rows);
const output = {
  meta: { checked_at: new Date().toISOString(), code_version: '1.35.0', upstream_commit: JSON.parse(fs.readFileSync(path.join(here,'upstream.json'))).commit, records: rows.length, boards: boards.length, board_errors: boards.filter(b=>b.error).length, postings: boards.reduce((n,b)=>n+b.jobs.length,0), leads: leads.length, checked: checks.length, conclusive: checks.filter(c=>c.result!=='uncertain').length, uncertain: checks.filter(c=>c.result==='uncertain').length, duplicate_groups: duplicates.length, ai_calls: 0, mode: 'Manual refresh; no background schedule', scan_source: cacheFile ? 'Initial trial capture' : 'Fresh provider fetch', discovery_requests: requests },
  boards: boards.map(b=>({name:b.board.name,url:b.board.careers_url,provider:b.provider,count:b.jobs.length,error:b.error||null})), leads, checks, duplicates, overrides
};
fs.writeFileSync(path.join(runDir,'result.json'), JSON.stringify(output,null,2));
fs.writeFileSync(path.join(runDir,'screening-decisions.json'), JSON.stringify(decisions,null,2));
const serialized = JSON.stringify(output).replace(/</g,'\\u003c');
const out = path.join(dist,'career-ops-data.js');
fs.writeFileSync(out+'.tmp', 'window.CAREER_OPS_DATA='+serialized+';\n'); fs.renameSync(out+'.tmp',out);
fs.writeFileSync(path.join(dist,'career-ops-report.json'), JSON.stringify(output,null,2));
fs.writeFileSync(path.join(here,'latest-run.json'), JSON.stringify({run_directory:path.relative(root,runDir),...output.meta},null,2));
console.log(JSON.stringify(output.meta));
