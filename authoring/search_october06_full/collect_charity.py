from pathlib import Path
import urllib.request,re,json,html,concurrent.futures,time
ROOT=Path(__file__).resolve().parent;SRC=ROOT/'sources';SRC.mkdir(exist_ok=True)
def fetch(pair):
 name,url=pair;p=SRC/(name+'.html')
 try:
  s=p.read_text() if p.exists() else urllib.request.urlopen(url,timeout=45).read().decode()
  p.write_text(s);return name,url,s
 except Exception as e:return name,url,''
def text(s):
 s=re.sub(r'<(script|style|svg)\b[^>]*>.*?</\1>',' ',s,flags=re.S|re.I);s=re.sub(r'</(?:p|li|div|h[1-6])>','\n',s);return html.unescape(re.sub(r'<[^>]+>',' ',s))
urls={};pages=list(concurrent.futures.ThreadPoolExecutor(4).map(fetch,[(f'charity-page{i}','https://www.charityvillage.com/jobs/toronto'+('' if i==0 else f'?page={i+1}'))for i in range(20)]))
for name,url,s in pages:
 for u,t in re.findall(r'href="(/job/[^" ]+)"[^>]*>([^<]+)</a>',s):urls[u]=html.unescape(t)
(ROOT/'charity-list.json').write_text(json.dumps(urls,indent=2));print('Unique page listings',len(urls),flush=True)
selected=[(u.split('-')[-1],'https://www.charityvillage.com'+u)for u,t in urls.items() if re.search(r'coordinat|assistant|analyst|research|specialist|officer|administrat|communicat|marketing|program|editor|content|associate|resource|technician|support',t,re.I) and not re.search(r'director|senior|manager|volunteer|board member|counsellor|psychotherap|nurse|social worker',t,re.I)]
rows=[]
for name,url,s in concurrent.futures.ThreadPoolExecutor(4).map(fetch,selected):
 if not s:continue
 jd=None
 for x in re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',s,re.S):
  try:
   data=json.loads(x)
   items=data if isinstance(data,list)else[data]
   for v in items:
    if v.get('@type')=='JobPosting':jd=v
  except:pass
 title=urls.get(url.replace('https://www.charityvillage.com',''),'')
 body=text(jd.get('description','')) if jd else text(s)
 row={'url':url,'title':title,'jsonld':jd,'text':body};rows.append(row);(SRC/('charity-'+name+'.txt')).write_text(body)
 print(title,flush=True)
(ROOT/'charity-details.json').write_text(json.dumps(rows,indent=2));print('Details',len(rows),flush=True)
