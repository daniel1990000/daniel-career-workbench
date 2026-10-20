"""Compile explicit parent reviews, preserving original source and candidate bindings."""
import json,hashlib,pathlib,datetime
from bs4 import BeautifulSoup
import pymupdf
A=pathlib.Path('authoring/search_october20');ROOT=pathlib.Path.cwd();(A/'evidence').mkdir(exist_ok=True)
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
manifest=[]
for n in ['source-manifest.json','extra-source-manifest.json','more-source-manifest.json']:
 rows=read(A/n)
 for r in rows:
  if r.get('file'):r['file']=str(pathlib.Path(r['file']).relative_to(ROOT)) if pathlib.Path(r['file']).is_absolute()else r['file']
 manifest+=rows
manifest.append(read(A/'mdanalytics-manifest.json'));lookup={x['id']:x for x in manifest}
decisions=read(A/'decisions.json');reviews=[]
for id,d in decisions.items():
 m=lookup['advanis-current'if id=='advanis'else id];p=pathlib.Path(m['file']);assert m['status']==200 and sha(p)==m['sha256'],id
 if p.suffix=='.pdf':
  text='\n'.join(page.get_text()for page in pymupdf.open(p));title='Market and Social Research: Analyst';employer='Advanis';location='Ontario remote terms need confirmation';url=m['url'];req='';required='Marketing/business degree; prior analysis including coursework; strong data visualization proficiency; research methods.'
 elif id=='mdanalytics87-detail':
  data=read(p)['result'];j=data['jobOpening'];text=BeautifulSoup(j['description'],'html.parser').get_text(' ',strip=True);title=j['jobOpeningName'].strip();employer='MD Analytics';location='Toronto/GTA, remote';url=j['jobOpeningShareUrl'];req='87';required='University degree; strong PowerPoint, Excel and Word; research and statistical methods.'
 elif p.suffix=='.json':
  j=read(p);text='\n'.join(BeautifulSoup(v.get('text',''),'html.parser').get_text(' ',strip=True)for v in j['jobAd']['sections'].values());title=j['name'];employer=j['company']['name'];location=', '.join(str(j.get('location',{}).get(k,''))for k in ['city','region','country']);url=j['postingUrl'];req=str(j['id']);required=BeautifulSoup(j['jobAd']['sections'].get('qualifications',{}).get('text',''),'html.parser').get_text(' ',strip=True)
  if id=='UniversityHealthNetwork-744000145586588':employer='Traferox Technologies'
  if id=='UniversityHealthNetwork-744000154688959':employer='Princess Margaret Cancer Foundation'
 else:
  s=BeautifulSoup(p.read_text(),'html.parser');[n.decompose()for n in s(['script','style','nav','footer','header'])];text=s.get_text(' ',strip=True);title='Research Analyst'if id=='datasciences'else'Research Coordinator I';employer='Data Sciences'if id=='datasciences'else'Lunenfeld-Tanenbaum Research Institute';location='Montreal'if id=='datasciences'else'Toronto';url=m['url'];req=''if id=='datasciences'else'2193';required=d['gap']
 source=A/'evidence'/(id+'.json');original={'url':m['url'],'vacancyUrl':url,'checkedAt':m['checkedAt'],'httpStatus':200,'originalFile':str(p),'originalSha256':sha(p),'text':text,'textSha256':hashlib.sha256(text.encode()).hexdigest()};source.write_text(json.dumps(original,indent=2,ensure_ascii=False)+'\n')
 reviews.append({'id':id,'employer':employer,'title':title,'url':url,'requisition':req,'location':location,'source':str(source),'sourceSha256':sha(source),'checkedAt':m['checkedAt'],'reviewDepth':'full_advert','reviewer':'/root','decision':d['decision'],'lane':d['lane'],'reason':d['reason'],'biggestGap':d['gap'],'nextAction':d['next'],'pay':d.get('pay','Not advertised in captured source'),'terms':d.get('terms','See full advert; employment type does not resolve candidate gates.'),'deadlineDay':d.get('deadline'),'required':required,'duties':d['reason'],'form':'Public fields inspected; final submission unverified.'if id=='mdanalytics87-detail'else'Final application form unverified.','history':'Pending retained-record identity comparison; current owner outcomes unknown.'})
priority=['Klick1-744000155833978','mdanalytics87-detail','advanis','Klick1-744000149408370','UniversityHealthNetwork-744000145586588','UniversityHealthNetwork-744000155833486','WildBrain-3743990014546296','AECOM2-744000148319219','UniversityHealthNetwork-744000154462139','Klick1-744000155995530']
for r in reviews:r['rank']=priority.index(r['id'])+1 if r['id']in priority else 100
reviews.sort(key=lambda r:r['rank'])
refs=['PROJECT_INSTRUCTIONS_V15.md','authoring/candidate-profile/index.json','authoring/candidate-profile/versions/2026-10-19.1.json']
out={'schema':1,'checkedAt':max(r['checkedAt']for r in reviews),'candidateSources':{s:sha(pathlib.Path(s))for s in refs},'ranked':reviews,'limits':'Twenty complete-advert reviews; decisions are effort priorities, not verified hiring odds or twenty suitable vacancies. Browser outcomes remain unknown. No application or message sent.'}
(A/'review.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n');print('Compiled',len(reviews),'source-bound reviews')
