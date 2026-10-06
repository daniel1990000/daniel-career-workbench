from pathlib import Path
import json,re,html
P=Path(__file__).resolve().parent;R=P.parent/'career-ops/runs/2026-10-06T15-45-15-205Z'; cache={}
for f in R.glob('*.json'):
 if f.name in ['boards.json','result.json','screening-decisions.json']:continue
 try:d=json.load(open(f))
 except:continue
 a=d.get('jobs',[])if isinstance(d,dict)else d if isinstance(d,list)else []
 for x in a:
  if 'content'in x or 'lists'in x:cache[str(x.get('id',''))]=x
for f in (P/'sources').glob('candidate-*.json'):
 j=json.load(open(f))
 if j['provider']not in ['greenhouse','lever']:continue
 u=j['url'];m=re.search(r'(?:jobs/|gh_jid=)(\d+)',u);key=m[1]if m else u.rstrip('/').split('/')[-1];x=cache.get(key)
 if not x:continue
 if 'content'in x:t=x['content']
 else:t=x.get('description','')+'\n'+'\n'.join(v.get('text','')+'\n'+v.get('content','')for v in x.get('lists',[]))+'\n'+x.get('additional','')
 for _ in range(2):t=html.unescape(t)
 t=re.sub(r'</(?:p|li|div|h[1-6])>','\n',t);t=re.sub('<[^>]+>',' ',t)
 j['full_text']=re.sub(r'[^\S\n]+',' ',t);j['detail']=x;j.pop('fetch_error',None);f.write_text(json.dumps(j,indent=2))
print('cached full records',len(cache))
