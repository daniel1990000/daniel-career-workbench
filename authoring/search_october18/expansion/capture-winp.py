import concurrent.futures,datetime,gzip,hashlib,json,re,time,urllib.request,urllib.error,xml.etree.ElementTree as ET
from pathlib import Path
from html import unescape
root=Path('authoring/search_october18/expansion');raw=Path('work/search-oct18/workinnonprofits');raw.mkdir(parents=True,exist_ok=True)
# Re-fetch and retain the exact public sitemap bytes and metadata.
sitemap_url='https://workinnonprofits.ca/static/winp_ca_sitemap.xml.gz';req=urllib.request.Request(sitemap_url,headers={'User-Agent':'Daniel career research evidence collector/1.0','Accept':'application/gzip,*/*'})
with urllib.request.urlopen(req,timeout=25) as resp: sb=resp.read(); status=resp.status; final=resp.geturl()
(raw/'sitemap.xml.gz').write_bytes(sb);xml=gzip.decompress(sb);(raw/'sitemap.xml').write_bytes(xml)
sitemap_hash=hashlib.sha256(sb).hexdigest();rootxml=ET.fromstring(xml);urls=[]
for node in rootxml:
 loc=node.find('{*}loc');last=node.find('{*}lastmod')
 u=loc.text.strip() if loc is not None and loc.text else ''
 if '/jobs/view/' in u and u not in [x['url'] for x in urls]:urls.append({'url':u,'lastmod':last.text.strip() if last is not None and last.text else None})
headers={'User-Agent':'Daniel career research evidence collector/1.0','Accept':'text/html,application/xhtml+xml'}
def cleanhtml(x):
 x=unescape(x or '');x=re.sub(r'<br\s*/?>','\n',x,flags=re.I);x=re.sub(r'</p\s*>','\n\n',x,flags=re.I);x=re.sub(r'<[^>]+>',' ',x);x=unescape(x);x=re.sub(r'\xa0',' ',x);x=re.sub(r'[ \t]+',' ',x);x=re.sub(r'\n\s*\n\s*\n+','\n\n',x);return x.strip()
def cap(info):
 u=info['url'];out={'url':u,'sitemap_lastmod':info['lastmod'],'capturedAt':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 try:
  request=urllib.request.Request(u,headers=headers)
  with urllib.request.urlopen(request,timeout=25) as resp: body=resp.read();out.update(httpStatus=resp.status,finalUrl=resp.geturl())
  sh=hashlib.sha256(body).hexdigest();out.update(rawSha256=sh,rawBytes=len(body));path=raw/(re.search(r'/view/(\d+)/(\w+)',u).group(1)+'-'+re.search(r'/view/(\d+)/(\w+)',u).group(2)+'.html');path.write_bytes(body);out['rawPath']=str(path)
  text=body.decode('utf8','replace'); schema={}
  for m in re.finditer(r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',text,re.S|re.I):
   try:
    d=json.loads(m.group(1));
    if isinstance(d,dict) and d.get('@type')=='JobPosting':schema=d;break
   except Exception:pass
  out['schema']=schema
  loc=schema.get('jobLocation') or [];loc=[loc] if isinstance(loc,dict) else loc;locations=[]
  for item in loc:
   addr=item.get('address',{}) if isinstance(item,dict) else {}; locations.append(', '.join(str(addr.get(k,'')) for k in ['addressLocality','addressRegion','addressCountry'] if addr.get(k)))
  desc=cleanhtml(schema.get('description',''));out.update(title=schema.get('title'),employer=(schema.get('hiringOrganization') or {}).get('name'),employmentType=schema.get('employmentType'),datePosted=schema.get('datePosted'),validThrough=schema.get('validThrough'),location='; '.join(x for x in locations if x),fullText=desc,fullTextChars=len(desc),fullTextSha256=hashlib.sha256(desc.encode()).hexdigest())
  visible=cleanhtml(re.search(r'<body\b[^>]*>(.*?)</body>',text,re.S|re.I).group(1) if re.search(r'<body\b[^>]*>(.*?)</body>',text,re.S|re.I) else text)
  out['visibleText']=visible
  out['complete_ad_captured']=len(desc)>500 or len(visible)>1000
 except Exception as e:out.update(error=str(e))
 return out
results=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
 for row in ex.map(cap,urls):results.append(row)
# exact capture evidence stays in workspace; compact metadata and extracted text are retained in authoring.
stamp=datetime.datetime.now(datetime.timezone.utc).isoformat();manifest={'checkedAt':stamp,'source':'WorkInNonProfits.ca public sitemap and public job adverts','sitemap':{'url':final,'requestedUrl':sitemap_url,'httpStatus':status,'rawBytes':len(sb),'sha256':sitemap_hash,'capturePath':str(raw/'sitemap.xml.gz'),'listingUrls':len(urls)},'maxConcurrentRequests':4,'adverts':len(results),'fullAdvertCaptures':sum(bool(x.get('complete_ad_captured')) for x in results),'errors':sum(bool(x.get('error')) for x in results),'results':[{k:v for k,v in r.items() if k not in ['schema','fullText','visibleText']} for r in results]}
(root/'winp-manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False));(root/'winp-extracted.json').write_text(json.dumps(results,indent=2,ensure_ascii=False));print(json.dumps({'sitemap_listed':len(urls),'advert_captures':len(results),'full_advert_captures':manifest['fullAdvertCaptures'],'errors':manifest['errors'],'latest_sitemap_dates':sum(bool(x['lastmod'] and x['lastmod']>='2026-10-14') for x in urls),'raw_dir':str(raw)},indent=2))
