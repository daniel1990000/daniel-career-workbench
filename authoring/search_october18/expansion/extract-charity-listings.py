import datetime,hashlib,json,re
from pathlib import Path
from html import unescape
root=Path('work/search-oct18/charityvillage');root.mkdir(parents=True,exist_ok=True)
files=list(root.glob('*.html'));pages=[]
for f in files:
 s=f.read_text(errors='replace');m=re.search(r'<script id="__NEXT_DATA__" type="application/json">(.*?)</script>',s,re.S)
 if not m:continue
 try:d=json.loads(m.group(1))['props']['pageProps']
 except Exception:continue
 jobs=d.get('data',{}).get('jobs',{}); cards=jobs.get('pages',[]) if isinstance(jobs,dict) else []
 murl=d.get('host','')+d.get('path','');metas=jobs.get('metatags',[])
 pages.append({'file':str(f),'url':murl,'result_count':jobs.get('result_count'),'cards':cards,'checkedAt':datetime.datetime.fromtimestamp(f.stat().st_mtime,datetime.timezone.utc).isoformat(),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'bytes':f.stat().st_size})
positive=re.compile(r'\b(analyst|research|editor|editorial|writer|communications|content|environment|climate|sustainab|GIS|geospatial|policy|data|market research|coordinator|associate|assistant|administrator|operations|trainee|graduate|programme|program|specialist|officer|planner|consultant|evaluation|evaluator|reviewer|quality|insights|strategy|intelligence|project|business|knowledge|advocacy|engagement|marketing|fundraising|development|learning|training|grant|administrative|finance|financial|hr|human resources|people)\b',re.I)
exclude=re.compile(r'\b(senior|sr\.?|director|principal|staff|manager|executive|chief|president|vice president|head|lead(?!ership)|engineer|developer|technician|sales development|SDR|account executive|sales representative|store|retail|cashier|barista|fundraiser|counsellor|counselor|therapist|nurse|physician|medical|clinical|volunteer|intern|internship|co[- ]?op)\b',re.I)
gta=re.compile(r'\b(Toronto|Markham|North York|Scarborough|Etobicoke|Mississauga|Vaughan|Thornhill|Richmond Hill|Pickering|Ajax|Brampton|Whitby|Oshawa|Oakville|Burlington)\b',re.I)
rows=[];seen=set()
for pg in pages:
 for x in pg['cards']:
  title=unescape(str(x.get('title',''))).strip();org=unescape(str(x.get('organization',''))).strip();address='; '.join(x.get('address') or []);url='https://www.charityvillage.com'+(x.get('urlNoPrefix') or x.get('url',{}).get('path',''));loc='Toronto/GTA listed' if gta.search(address) else ('Canada remote listing; Ontario eligibility requires advert confirmation' if re.search(r'\bCanada\b',address,re.I) and any(r.get('label')=='Fully Remote' for r in x.get('remoteOptions',[])) else ('Remote listing; exact Ontario eligibility unresolved' if any(r.get('label')=='Fully Remote' for r in x.get('remoteOptions',[])) else 'outside/unclear'))
  if not positive.search(title) or exclude.search(title) or loc=='outside/unclear':continue
  ident=f"charityvillage:{x.get('id')}";ifkey=ident
  if ifkey in seen:continue
  seen.add(ifkey)
  rows.append({'title':title,'employer':org,'location':address,'locationScope':loc,'url':url,'identity':ident,'source':'CharityVillage','listingOnly':True,'fullAdvertRead':False,'fullTimeCategory':True,'published':x.get('published'),'expires':x.get('expiration'),'salaryRange':x.get('salaryRangeFree'),'remoteOptions':[r.get('label') for r in x.get('remoteOptions',[])],'applicationWorkflow':x.get('applicationWorkflow'),'listingPage':pg['url'],'listingCapturePath':pg['file'],'listingCaptureSha256':pg['sha256'],'listingCaptureCheckedAt':pg['checkedAt'],'requisitionId':str(x.get('id')),'historyStatus':'needs identity/history comparison'})
rows.sort(key=lambda x:(x['published'] or ''),reverse=True)
manifest={'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':'CharityVillage public HTML listing pages; robots crawl-delay=10s observed','pagesCaptured':len(pages),'listingOccurrences':sum(len(p['cards']) for p in pages),'currentMatches':len(rows),'totalCountsBySearch':{p['url']:p['result_count'] for p in pages},'sourceErrors':[],'listingOnlyRows':len(rows),'fullAdvertReadRows':0,'rows':rows}
Path('authoring/search_october18/expansion/charity-listing-leads.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False));print(json.dumps({k:v for k,v in manifest.items() if k not in ['rows','totalCountsBySearch']},indent=2));print('counts',manifest['totalCountsBySearch']);
for x in rows[:40]:print(x['title'],'|',x['employer'],'|',x['location'],'|',x['url'])
