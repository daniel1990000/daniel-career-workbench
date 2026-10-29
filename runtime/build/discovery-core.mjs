/** Discovery evidence is separate from application history. Shared by imports and collectors. */
import {normalizeUrl,aggregatorPostingId} from '../../authoring/career-ops/vendor/url-key.mjs';
import {htmlToText} from '../../authoring/career-ops/vendor/providers/_html-to-text.mjs';
import {gunzipSync} from 'node:zlib';

export const text = value => htmlToText(String(value || '').replace(/&(?:emsp|ensp|thinsp|zwnj|zwj);/gi,' ')).replace(/[\u200B-\u200D\uFEFF]/g,'').trim();
export function https(value) {
  try { const u = new URL(value); return u.protocol === 'https:' && !u.username && !u.password ? u.href : ''; } catch { return ''; }
}
export function identity(value) {
  if (!https(value)) return '';
  const u = new URL(value); let m;
  if (/\.myworkdayjobs\.com$/.test(u.hostname) && (m=u.pathname.match(/_((?:[A-Z]+[-]?)[A-Z0-9-]+)(?:\/apply)?$/i))) return `workday:${u.hostname.split('.')[0]}:${m[1].toLowerCase()}`;
  if (u.hostname==='jobs.smartrecruiters.com' && (m=u.pathname.match(/^\/([^/]+)\/(\d+)/))) return `smartrecruiters:${m[1].toLowerCase()}:${m[2]}`;
  const id = aggregatorPostingId(value); return id ? `aggregator:${JSON.stringify(id)}` : normalizeUrl(value);
}
export function unwrap(value) {
  let current=String(value || '').replace(/&amp;/g,'&');
  for (let i=0;i<4;i++) {
    if (!https(current)) return '';
    const u=new URL(current);
    if(u.hostname==='cts.indeed.com'){
      const encoded=u.pathname.match(/^\/v3\/([A-Za-z0-9_-]{1,20000})(?:\/[A-Za-z0-9_-]{1,200})?$/)?.[1];
      if(encoded)try{const payload=JSON.parse(gunzipSync(Buffer.from(encoded,'base64url'),{maxOutputLength:100000}).toString('utf8'));if(https(payload.u)){current=payload.u;continue;}}catch{/* Opaque or malformed tracking data stays unresolved. */}
    }
    // Only documented link-container parameters; never execute a redirect or fetch mail links.
    const nested=['url','dest','destination','redirect','redirectUrl'].map(k=>u.searchParams.get(k)).find(v=>https(v));
    if (!nested) break; current=nested;
  }
  if (!https(current)) return '';
  const u=new URL(current);
  if (/indeed\.(?:com|ca)$/.test(u.hostname) && u.searchParams.get('jk')) return `https://ca.indeed.com/viewjob?jk=${encodeURIComponent(u.searchParams.get('jk'))}`;
  if (/(^|\.)linkedin\.com$/.test(u.hostname)) {
    const id=u.pathname.match(/\/jobs\/view\/(?:[^/]*-)?(\d+)(?:\/|$)/)?.[1] || u.searchParams.get('currentJobId');
    if (id && /^\d+$/.test(id)) return `https://www.linkedin.com/jobs/view/${id}/`;
  }
  return current;
}
export const senderDomain=value=>String(value||'').match(/@([a-z0-9.-]+)>?\s*$/i)?.[1]?.toLowerCase()||'';
export function alertProvider(from) {
  const d=senderDomain(from);
  return [['linkedin.com','LinkedIn'],['indeed.com','Indeed'],['jobbank.gc.ca','Job Bank'],['goodwork.ca','GoodWork'],['charityvillage.com','CharityVillage'],['workinnonprofits.ca','WorkInNonProfits'],['eluta.ca','Eluta']].find(([host])=>d===host||d.endsWith('.'+host))?.[1]||null;
}
export function postingLink(value) {
  if (!https(value)) return false;
  const u=new URL(value),h=u.hostname;
  if (/(^|\.)linkedin\.com$/.test(h)) return /\/jobs\/view\/[^/]*\d+/.test(u.pathname);
  if (/(^|\.)indeed\.(com|ca)$/.test(h)) return !!u.searchParams.get('jk') || /^\/pagead\/clk(?:\/|$)/.test(u.pathname)&&!!u.searchParams.get('ad');
  if (/jobbank\.gc\.ca$/.test(h)) return /\/jobposting\/\d+/.test(u.pathname);
  return /\/(jobs?|careers?|positions?|postings?|opportunities)\/.+/i.test(u.pathname)||/job_id|jobId|gh_jid|requisition/i.test(u.search);
}
export function parseAlert(mail) {
  if (!mail || typeof mail.id!=='string' || mail.id.length>200 || typeof mail.body!=='string' || mail.body.length>500000 || !Number.isFinite(Date.parse(mail.receivedAt))) throw Error('Alert needs a message ID, body and receivedAt timestamp.');
  const provider=alertProvider(mail.from),subject=text(mail.subject);
  if (!provider || /^(?:Indeed Application:|(?:Your |Job )?Application\s+(?:received|confirmation|submitted|update|status)|Your application\b|You applied\b|Thank you for applying\b|Interview invitation\b|Assessment invitation\b|Receipt\b)|seasonal hiring|unsubscribe confirmation/i.test(subject)) return {provider,skipped:'Not a supported job alert',jobs:[]};
  const html=mail.body,anchors=[...html.matchAll(/<a\b[^>]*\bhref\s*=\s*["']([^"']+)["'][^>]*>([\s\S]*?)<\/a>/gi)];
  const candidates=anchors.map(m=>({url:unwrap(m[1]),title:text(m[2]),index:m.index,end:m.index+m[0].length}));
  for (const m of html.matchAll(/https:\/\/[^\s<>"']+/g)) candidates.push({url:unwrap(m[0]),title:'',index:m.index,end:m.index+m[0].length});
  const generic=t=>!t||/^(view|apply|see|save|learn|find|read|job details|more)/i.test(t);
  candidates.sort((a,b)=>Number(generic(a.title))-Number(generic(b.title)));
  const seen=new Set(),jobs=[];
  for (const a of candidates) {
    const key=identity(a.url);
    if (!postingLink(a.url)||!key||seen.has(key)) continue;
    const context=text(html.slice(Math.max(0,a.index-160),a.end+700));
    let title=a.title;
    if (generic(title)) {
      title=subject.replace(/\s+(?:at|@)\s+.+$/i,'').replace(/\s+and \d+ more.*$/i,'');
      if (!title || /jobs? (?:for|you|alert)|new jobs|recommended jobs/i.test(title)) title='Job from '+provider+' alert';
    }
    if (title.length<3 || /unsubscribe|privacy|sign in|manage alerts/i.test(title)) continue;
    seen.add(key);
    const suffix=text(html.slice(a.end,a.end+1800)),place=/(?:Greater Toronto Area|Toronto|Markham|Mississauga|North York|Scarborough|Etobicoke|Vaughan|Richmond Hill|Thornhill|Ajax|Pickering|Oakville|Guelph)(?:,?\s*(?:ON|Ontario|Canada))?|(?:Canada|Ontario)[ -]*Remote|Remote[ -]*(?:Canada|Ontario)/i;
    const location=(suffix.match(place)||context.match(place)||[])[0]||'Location needs checking';
    const org=location==='Location needs checking'?'':suffix.slice(0,suffix.indexOf(location)).trim().replace(/[·|]+$/,'').trim();
    const subjectEmployer=!/\band \d+ more\b/i.test(subject)?subject.match(/\s+(?:@|at)\s+(.+)$/i)?.[1]:null;
    jobs.push({url:a.url,title,employer:subjectEmployer||org&&org.length<160&&!/apply|view|https:|\$/.test(org)?subjectEmployer||org:'Employer needs checking',location,description:context,source:provider+' email alert',sourceId:'gmail:'+mail.id,receivedAt:mail.receivedAt,evidence:'alert_excerpt'});
  }
  return {provider,skipped:jobs.length?null:'No individual posting links found',jobs};
}
export function locationMatch(value) {
  const s=String(value||'');
  if (/United States|\bUSA\b|,\s*(?:IL|OH|NY|TX|CA|MA|ME)\b/.test(s)&&!/Canada|Ontario|\bON\b/i.test(s)) return false;
  return /Toronto|Markham|Mississauga|North York|Scarborough|Etobicoke|Vaughan|Thornhill|Richmond Hill|Pickering|Ajax/i.test(s) || /remote/i.test(s)&&/Canada|Ontario/i.test(s)&&!/Quebec|Vancouver|Alberta|British Columbia/i.test(s);
}
export function titleMatch(title,config) {
  const s=String(title||'').toLowerCase(),match=token=>{const [kind,word]=token.split(':');return kind==='stem'?s.includes(word):new RegExp('\\b'+word.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+'\\b','i').test(s);};
  return config.positive.some(match)&&!config.negative.some(match);
}
export function normalizeJob(job,now=new Date().toISOString()) {
  if (!job || !https(job.url)||typeof job.title!=='string'||!job.title.trim()) throw Error('A discovery requires an HTTPS posting URL and title.');
  if (job.employerUrl&&!https(job.employerUrl)) throw Error('Invalid employer URL.');
  const url=unwrap(job.url),employerUrl=job.employerUrl?unwrap(job.employerUrl):'',description=text(job.description).slice(0,16000);
  const capturedAt=job.capturedAt||now;
  if(!Number.isFinite(Date.parse(capturedAt))||Date.parse(capturedAt)>Date.parse(now)+300000)throw Error('Invalid capture timestamp.');
  return {key:identity(employerUrl||url),url,employerUrl,title:text(job.title).slice(0,250),employer:text(job.employer||'Employer needs checking').slice(0,200),location:text(job.location||'Location needs checking').slice(0,250),pay:text(job.pay).slice(0,200),description,source:text(job.source||'Public employer advert').slice(0,200),sourceId:String(job.sourceId||url).slice(0,500),capturedAt,receivedAt:job.receivedAt||null,evidence:['alert_excerpt','advert_body','listing_excerpt'].includes(job.evidence)?job.evidence:'listing_excerpt',requisition:text(job.requisition).slice(0,150),postedAt:job.postedAt||null};
}
export function boardFromURL(value,name='Discovered employer') {
  if(!https(value))return null;
  const u=new URL(value),parts=u.pathname.split('/').filter(Boolean);let provider,slug,url;
  if(['jobs.lever.co','jobs.eu.lever.co'].includes(u.hostname)){provider='lever';slug=parts[0];url=`https://${u.hostname}/${slug}`;}
  else if(['job-boards.greenhouse.io','boards.greenhouse.io'].includes(u.hostname)){provider='greenhouse';slug=parts[0]==='embed'?u.searchParams.get('for'):parts[0];url=`https://job-boards.greenhouse.io/${slug}`;}
  else if(u.hostname==='jobs.ashbyhq.com'){provider='ashby';slug=parts[0];url=`https://jobs.ashbyhq.com/${slug}`;}
  else if(u.hostname==='jobs.smartrecruiters.com'){provider='smartrecruiters';slug=parts[0];url=`https://jobs.smartrecruiters.com/${slug}`;}
  else if(/^[a-z0-9-]+\.bamboohr\.com$/.test(u.hostname)){provider='bamboohr';slug=u.hostname.split('.')[0];url=`https://${u.hostname}/careers`;}
  if(!provider||!slug||!/^[a-zA-Z0-9_-]{1,100}$/.test(slug))return null;
  return {id:provider+':'+slug.toLowerCase(),name,provider,careers_url:url};
}
