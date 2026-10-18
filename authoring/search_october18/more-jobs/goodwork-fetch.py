import importlib.util,json,re,urllib.parse,concurrent.futures
from pathlib import Path
A=Path(__file__).parent
sp=importlib.util.spec_from_file_location('targeted',A/'targeted-fetch.py');m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
pages=[m.fetch({'id':f'goodwork-index-{n}','url':'https://www.goodwork.ca/jobs'+(f'/{n}'if n>1 else'')})for n in [1,2,3]]
index=[]
for n,r in enumerate(pages,1):
 rawPath=Path(r.get('rawPath',''))
 if not rawPath.is_file():continue
 import gzip
 raw=gzip.decompress(rawPath.read_bytes()).decode('utf-8','replace')
 for row in re.split(r'<div id="\d+" class="listingthumb row"',raw)[1:]:
  row=row.split('<div class="two columns',1)[0];txt=m.clean(row);match=re.search(r'href="(/jobs/[^\"]+)"',row)
  if not match or not re.search(r'full.time',txt,re.I):continue
  if not(re.search(r'Toronto|GTA|Markham|Mississauga|Brampton|Oakville|Burlington|Whitby|Oshawa|Vaughan|Richmond Hill|Newmarket',txt,re.I)or re.search(r'remote',txt,re.I)and re.search(r'Canada|Ontario',txt,re.I)):continue
  if re.search(r'Finance Manager|Commercial Manager|Sales Coordinator|canvass|PST time zone',txt,re.I):continue
  title=re.search(r'<a[^>]*>(.*?)</a>',row,re.S);title=m.clean(title.group(1))if title else txt.split(',')[0]
  url='https://www.goodwork.ca'+match.group(1);ident='goodwork-'+url.rsplit('-',1)[-1];index.append({'id':ident,'url':url,'title':title,'listingContext':txt,'listingPage':r['url']})
with concurrent.futures.ThreadPoolExecutor(max_workers=3)as pool:rows=list(pool.map(m.fetch,index))
(A/'goodwork-index.json').write_text(json.dumps(index,indent=2)+'\n');print(json.dumps({'indexed':len(index),'fullPageCaptured':sum(x.get('httpStatus')==200 for x in rows),'titles':[x['title']for x in index]},indent=2))
