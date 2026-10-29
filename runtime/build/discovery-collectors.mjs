/** Bounded hosted collection. Targets are derived from registered provider URLs, never arbitrary proxies. */
import greenhouse from '../../authoring/career-ops/vendor/providers/greenhouse.mjs';
import lever from '../../authoring/career-ops/vendor/providers/lever.mjs';
import bamboohr from '../../authoring/career-ops/vendor/providers/bamboohr.mjs';
import smartrecruiters from '../../authoring/career-ops/vendor/providers/smartrecruiters.mjs';
import successfactors from '../../authoring/career-ops/vendor/providers/successfactors.mjs';
import {https,text,boardFromURL,locationMatch,titleMatch} from './discovery-core.mjs';

export const nicheSources=[
  {id:'niche:goodwork',name:'GoodWork',provider:'niche',careers_url:'https://www.goodwork.ca/jobs'},
  {id:'niche:charityvillage',name:'CharityVillage',provider:'niche',careers_url:'https://www.charityvillage.com/jobs'},
  {id:'niche:workinnonprofits',name:'WorkInNonProfits',provider:'rss',careers_url:'https://workinnonprofits.ca/dynamic/job_feed_rss2.xml'},
  {id:'niche:eluta',name:'Eluta',provider:'niche',careers_url:'https://www.eluta.ca/search?q=coordinator&l=Toronto+ON'}
];
const providers={greenhouse,lever,bamboohr,smartrecruiters,successfactors};
export function sourceFor(board,index) {
  const derived=boardFromURL(board.careers_url,board.name),h=new URL(board.careers_url).hostname;
  let provider=board.provider||derived?.provider;
  if(!provider&&h.endsWith('.myworkdayjobs.com'))provider='workday';
  return {...board,provider:provider||'unsupported',id:derived?.id||`${provider||'source'}:${h}:${index}`};
}
async function fetchBounded(url,options,source,fetcher,budget) {
  const u=new URL(url),s=new URL(source.careers_url);
  const allowed=new Set([s.hostname,'boards-api.greenhouse.io','api.lever.co','api.eu.lever.co','api.ashbyhq.com','api.smartrecruiters.com']);
  if(!https(url)||!allowed.has(u.hostname)||u.port&&u.port!=='443')throw Error('Provider target is outside the registered source.');
  if(++budget.requests>8)throw Error('Request cap reached; source remains partial.');
  const response=await fetcher(url,{...options,redirect:'manual',signal:AbortSignal.timeout(12000),headers:{'User-Agent':'DanielCareerDiscovery/1.0 (personal job search)','Accept':'application/json,text/html',...(options?.headers||{})}});
  if([301,302,303,307,308].includes(response.status)&&response.headers.get('location')){const next=new URL(response.headers.get('location'),url).href;await response.body?.cancel();return fetchBounded(next,options,source,fetcher,budget);}
  if(!response.ok){await response.body?.cancel();throw Error(`HTTP ${response.status}${response.status===429?'; retry after '+(response.headers.get('retry-after')||'provider cooldown'):''}`);}
  const reader=response.body.getReader(),chunks=[];let length=0;
  for(;;){const {done,value}=await reader.read();if(done)break;length+=value.length;if(length>6*1024*1024){await reader.cancel();throw Error('Response size cap reached.');}chunks.push(value);}
  const bytes=new Uint8Array(length);let at=0;for(const chunk of chunks){bytes.set(chunk,at);at+=chunk.length;}
  return new TextDecoder().decode(bytes);
}
export async function collectSource(source,filters,fetcher=fetch) {
  const budget={requests:0},read=(url,opts)=>fetchBounded(url,opts,source,fetcher,budget),json=async(url,opts)=>JSON.parse(await read(url,opts));
  let jobs=[],partial=false;
  try {
    if(providers[source.provider]) {
      jobs=await providers[source.provider].fetch({...source,max_pages:3},{fetchJson:json,fetchText:read,maxPages:3});
      // List-only providers and bounded pages must not claim an exhaustive scan.
      partial=['smartrecruiters','successfactors','bamboohr'].includes(source.provider);
    } else if(source.provider==='ashby') {
      const slug=new URL(source.careers_url).pathname.split('/').filter(Boolean)[0];
      const data=await json('https://api.ashbyhq.com/posting-api/job-board/'+encodeURIComponent(slug));
      if(!Array.isArray(data.jobs))throw Error('Unexpected Ashby response.');
      jobs=data.jobs.map(j=>({title:j.title,url:j.jobUrl,company:source.name,location:[j.location,...(j.secondaryLocations||[]).map(l=>l.location||l)].filter(Boolean).join('; '),description:j.descriptionPlain||j.descriptionHtml||'',postedAt:j.publishedAt}));
    } else if(source.provider==='workday') {
      const u=new URL(source.careers_url),parts=u.pathname.split('/').filter(Boolean).filter(p=>!/^en[-_]/i.test(p)),site=parts[0],tenant=u.hostname.split('.')[0];
      if(!/^[\w-]+$/.test(site)||!/^[\w-]+$/.test(tenant))throw Error('Unrecognized Workday board.');
      const endpoint=`https://${u.hostname}/wday/cxs/${tenant}/${site}/jobs`;
      for(let offset=0;offset<60;offset+=20){const data=await json(endpoint,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({appliedFacets:{},limit:20,offset,searchText:''})});
        if(!Array.isArray(data.jobPostings))throw Error('Unexpected Workday response.');
        jobs.push(...data.jobPostings.map(j=>({title:j.title,url:`${u.origin}/${site}${j.externalPath}`,company:source.name,location:j.locationsText||'',description:'',postedAt:j.postedOn})));
        if(offset+20>=data.total)break;partial=true;
      }
    } else if(source.provider==='rss') {
      const xml=await read(source.careers_url),tag=(item,name)=>text(item.match(new RegExp('<'+name+'(?:\\s[^>]*)?>([\\s\\S]*?)<\\/'+name+'>','i'))?.[1]).replace(/^<!\[CDATA\[|\]\]>$/g,'');
      for(const m of xml.matchAll(/<item>([\s\S]*?)<\/item>/gi)){const item=m[1],description=tag(item,'description');jobs.push({title:tag(item,'title'),url:tag(item,'link'),company:description.match(/Employer:\s*(.*?)\s*Location:/i)?.[1]||'Employer needs checking',location:description.match(/Location:\s*(.*?)\s*Type:/i)?.[1]||'Location needs checking',description,postedAt:tag(item,'pubDate')});}
      if(!jobs.length)throw Error('Feed readable; no posting entries returned.');partial=true;
    } else if(source.provider==='niche') {
      const html=await read(source.careers_url);
      const patterns={'niche:goodwork':/\/jobs\/[^\s"'<>]+-\d+/i,'niche:charityvillage':/\/job\//i,'niche:workinnonprofits':/\/jobs\/view\/|\/job\//i,'niche:eluta':/\/jobs\/|\/s\//i};
      const anchors=[...html.matchAll(/<a\b[^>]*href=["']([^"']+)["'][^>]*>([\s\S]*?)<\/a>/gi)];
      if(source.id==='niche:eluta')for(const m of anchors){const observed=m[0].match(/data-url=["'](spl\/[^"']+)["']/)?.[1];if(observed)m[1]='/'+observed;}
      const postingAnchors=anchors.filter(m=>{try{return (source.id==='niche:eluta'?/^\/spl\//.test(m[1]):patterns[source.id]?.test(new URL(m[1],source.careers_url).pathname))&&text(m[2]).length>5;}catch{return false;}});
      for(let index=0;index<postingAnchors.length;index++){const m=postingAnchors[index];
        const url=new URL(m[1].replace(/&amp;/g,'&'),source.careers_url).href,title=text(m[2]);
        if(!/next|previous|sign in|all jobs|post a job/i.test(title)){
          let end=postingAnchors[index+1]?.index||Math.min(html.length,m.index+8000);
          if(source.id==='niche:goodwork'){const close=html.indexOf('</div>',m.index+m[0].length);if(close!==-1)end=close;}
          const segment=html.slice(m.index,end),description=text(segment),after=text(html.slice(m.index+m[0].length,end));
          let company='Employer needs checking',location=description;
          if(source.id==='niche:goodwork'){const parts=after.replace(/^\s*,\s*/,'').split(/,\s*/);company=parts[1]||company;location=parts.slice(2).join(', ');}
          if(source.id==='niche:charityvillage'){
            company=text(segment.match(/class=["'][^"']*jobTeaser_companyName[^"']*["'][^>]*>([\s\S]*?)<\/div>/)?.[1])||company;
            const place=description.match(/\blocation\s+(.*?)\s+remote\s+(.*?)\s+Published/i);location=place?place[1]+(/^(?:Remote|Fully remote)$/i.test(place[2])?'; remote':''):'Location needs checking';
          }
          if(source.id==='niche:eluta'){company=text(segment.match(/<a\b[^>]*class=["'][^"']*lk-employer[^"']*["'][^>]*>([\s\S]*?)<\/a>/)?.[1])||company;location=text(segment.match(/<span\b[^>]*class=["']location["'][^>]*>([\s\S]*?)<\/span>/)?.[1])||'Location needs checking';}
          jobs.push({url,title,company,location,description});
        }
      }
      if(!jobs.length)throw Error('Public page readable; individual listings unavailable. Use job-alert emails.');
      partial=true;
    } else return {sourceId:source.id,name:source.name,state:'unsupported',message:'Use the existing authoring scanner or job-alert emails for this provider.',jobs:[],requests:0};
    if(!Array.isArray(jobs))throw Error('Provider did not return a posting list.');
    const matching=jobs.filter(j=>https(j.url)&&locationMatch(j.location)&&titleMatch(j.title,filters));if(matching.length>100)partial=true;
    const selected=matching.slice(0,100).map(j=>({url:j.url,title:j.title,employer:j.company||source.name,location:j.location,description:j.description||'',source:source.name,sourceId:source.id,evidence:['niche','rss','smartrecruiters','successfactors'].includes(source.provider)?'listing_excerpt':j.description?'advert_body':'listing_excerpt',postedAt:j.postedAt||null}));
    return {sourceId:source.id,name:source.name,state:partial?'partial':jobs.length?'success':'empty',message:partial?'Bounded collection; additional pages or advert details may remain.':jobs.length?'Public listings collected.':'No listings returned; source availability remains unconfirmed.',occurrences:jobs.length,jobs:selected,requests:budget.requests};
  } catch(error) {return {sourceId:source.id,name:source.name,state:/HTTP (401|403|429)/.test(error.message)?'blocked':'failed',message:error.message.slice(0,250),jobs:[],requests:budget.requests};}
}
