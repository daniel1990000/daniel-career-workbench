/** Optional capture adapter for Career Ops, adapted from pinned ai-job-search.
 * No network, availability assertion, candidate facts or second scanner.
 */
import {identity} from './core.mjs';
export function normalizeFreehire(response,{url,capturedAt,sha256}={}){
  if(!Array.isArray(response?.data)||response.data.length>25||!/^https:\/\/freehire\.me\/api\/v1\/agent\/jobs\/search\?/.test(url||'')||!Number.isFinite(Date.parse(capturedAt))||!/^[a-f0-9]{64}$/.test(sha256||''))throw Error('Invalid bounded FreeHire capture or provenance.');
  const jobs=response.data.map(row=>{
    const u=new URL(row.url);if(u.protocol!=='https:'||u.username||u.password)throw Error('Unsafe original vacancy URL.');
    u.searchParams.delete('utm_source');
    return {id:row.public_slug,title:String(row.title||''),company:String(row.company||''),location:String(row.location||''),url:u.href,description:String(row.description||''),source:'FreeHire aggregator; original employer check required',source_url:url,captured_at:capturedAt,capture_sha256:sha256,aggregator_country_tags:row.countries||[],original_posted_at:row.posted_at||null};
  });
  return {board:{name:'FreeHire bounded Canadian trial',careers_url:url},provider:'freehire-trial',checked_at:capturedAt,jobs,truncated:response.meta?.total>jobs.length,truncation_reason:'Bounded trial of at most 25 results; aggregator fields and AI enrichment are not employer evidence.',capture_sha256:sha256,identities:jobs.map(j=>identity(j.url))};
}
