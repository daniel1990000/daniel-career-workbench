import fs from 'node:fs';
import vm from 'node:vm';
import { normalizeUrl, aggregatorPostingId } from './vendor/url-key.mjs';
import { buildTitleFilter } from './vendor/title-keywords.mjs';

export function readDashboard(dist) {
  const window = {};
  for (const name of ['data.js', 'pr-data.js', 'availability-data.js', 'search-october06-data.js', 'search-october06-overlay.js', 'search-october10-data.js', 'search-october10-overlay.js', 'search-october13-data.js', 'search-october13-overlay.js', 'search-october16-data.js', 'search-october16-overlay.js', 'search-october17-data.js', 'search-october17-overlay.js','career-scope-data.js','reviewed-leads-data.js','search-october18-overlay.js','search-october22-data.js','search-october24-data.js','linkedin-october30-data.js','search-october30-data.js']) {
    if(['reviewed-leads-data.js','career-scope-data.js','search-october22-data.js','search-october24-data.js','linkedin-october30-data.js','search-october30-data.js'].includes(name)&&!fs.existsSync(`${dist}/${name}`))continue;
    vm.runInNewContext(fs.readFileSync(`${dist}/${name}`, 'utf8'), { window }, { timeout: 3000 });
  }
  const names = ['jobs','history','held','completed','imports','additions','weekend','blue','expansion','september26','october05','october06','october10','october13','october16','october17','reviewed','october22'];
  const records = new Map();
  for (const name of names) for (const row of window.CAREER_DATA[name] || []) records.set(row.uid, { ...row, page: 'career' });
  for (const row of window.PR_DATA.jobs) {
    const uid = row.career_uid || row.uid || row.id;
    if (!records.has(uid)) records.set(uid, { ...row, uid, page: 'pr' });
  }
  return { rows: [...records.values()], audit: window.VACANCY_AUDIT };
}

export function identity(url) {
  try {
    const u = new URL(url);
    if (/\.myworkdayjobs\.com$/.test(u.hostname)) {
      const req = u.pathname.match(/_((?:[A-Z]+[-]?)[A-Z0-9-]+)(?:\/apply)?$/i);
      if (req) return `workday:${u.hostname.split('.')[0]}:${req[1].toLowerCase()}`;
    }
    if (u.hostname === 'jobs.smartrecruiters.com') {
      const p = u.pathname.match(/^\/([^/]+)\/(\d+)/);
      if (p) return `smartrecruiters:${p[1].toLowerCase()}:${p[2]}`;
    }
  } catch {}
  const id = aggregatorPostingId(url);
  return id ? `aggregator:${JSON.stringify(id)}` : normalizeUrl(url);
}

export function urls(row) {
  return [...new Set([row.url, row.application_url, ...(row.urls || []), ...(row.source_urls || [])].filter(x => typeof x === 'string' && /^https:\/\//.test(x)))];
}

export function duplicateGroups(rows) {
  const groups = new Map();
  // Supporting sources include shared NOC and policy pages. They are not
  // vacancy identities and must never create duplicate warnings.
  for (const row of rows) for (const url of [row.url, row.application_url].filter(Boolean)) {
    const key = identity(url);
    if (!key) continue;
    if (!groups.has(key)) groups.set(key, new Map());
    groups.get(key).set(row.uid, { uid: row.uid, id: row.id, employer: row.employer, title: row.title, url, page: row.page });
  }
  const seen = new Set();
  return [...groups.values()].filter(g => g.size > 1).map(g => [...g.values()]).filter(g => {
    const key = g.map(r => r.uid).sort().join('|');
    if (seen.has(key)) return false;
    seen.add(key); return true;
  });
}

export function locationDecision(location) {
  const s = String(location || '');
  // City names alone do not establish Canada: Toronto, OH and Markham, IL
  // are US locations. Retain multi-location adverts with an explicit ON site.
  const usLocation = /United States|\bUSA\b|\bME\b/i.test(s) || /,\s*(?:AL|AK|AZ|AR|CA|CO|CT|DE|DC|FL|GA|HI|ID|IL|IN|IA|KS|KY|LA|ME|MD|MA|MI|MN|MS|MO|MT|NE|NV|NH|NJ|NM|NY|NC|ND|OH|OK|OR|PA|RI|SC|SD|TN|TX|UT|VT|VA|WA|WV|WI|WY)\b/i.test(s);
  if (usLocation && !/Canada|Ontario|\bON\b/i.test(s)) return null;
  if (/Toronto|Markham|North York|Scarborough|Etobicoke/i.test(s)) return 'Toronto area listed';
  if (/Mississauga|Vaughan|Thornhill|Richmond Hill|Pickering|Ajax/i.test(s)) return 'GTA worksite listed; verify travel from Markham';
  if (/remote/i.test(s) && /Canada|Ontario/i.test(s) && !/Vancouver|Quebec|Montr[eé]al|Calgary|Alberta|British Columbia/i.test(s)) return 'Remote Canada listed; Ontario eligibility needs review';
  if (/^(Canada|Ontario)$/i.test(s.trim())) return 'Work location needs confirmation';
  return null;
}

export function annotateScreening(leads, reviews) {
  const byUrl = new Map(reviews.filter(r=>r.url).map(r=>[identity(r.url),r]));
  for (const lead of leads) {
    const review = byUrl.get(identity(lead.url));
    if (review) Object.assign(lead, {review_status:review.decision,review_reason:review.reason,review_checked:review.checked});
  }
  return leads;
}

export function discover(boards, rows, config) {
  const existing = new Map();
  for (const row of rows) for (const url of urls(row)) {
    const key = identity(url); if (key) existing.set(key, row.uid);
  }
  const titleMatch = buildTitleFilter(config.title_filter);
  const seen = new Set(), leads = [], decisions = [];
  for (const board of boards) for (const job of board.jobs) {
    const key = identity(job.url);
    const location = locationDecision(job.location);
    const reason = !key ? 'Invalid posting URL' : seen.has(key) ? 'Duplicate in scan' : existing.has(key) ? 'Already in dashboard' : !titleMatch(job.title) ? 'Outside title filters' : !location ? 'Outside location filter or location missing' : null;
    decisions.push({ company: job.company, title: job.title, location: job.location, url: job.url, decision: reason || 'Needs full advert review', existing_uid: existing.get(key) || null });
    if (reason) continue;
    // Overlapping catalogs may contain an incomplete or out-of-scope occurrence
    // before a usable one. Only an accepted lead consumes its vacancy identity.
    seen.add(key);
    leads.push({ ...job, key, provider: board.provider, location_note: location, status: 'Needs full advert review', description_note: 'Scanner excerpt only; review the complete employer advert, including essential requirements.', description: String(job.description || '').slice(0, 4000) });
  }
  return { leads, decisions };
}

export function reconcile(previous, result, stamp, url) {
  if (!result || result.result === 'uncertain') return null;
  const state = result.result === 'active' ? 'advert_live' : 'expired';
  if (state === 'advert_live' && previous?.state === 'expired') return {
    state: 'unverified', reason: 'The API now returns this posting, but the earlier audit recorded it closed. Confirm whether it reopened before applying.', checked_at: stamp, checked_date: stamp.slice(0,10), evidence_url: url, method: 'career_ops_conflict', previous
  };
  return { state, reason: result.reason + (state === 'advert_live' ? '. The final submission form has not been tested.' : '.'), checked_at: stamp, checked_date: stamp.slice(0,10), evidence_url: url, method: 'career_ops_api', previous };
}
