import json,pathlib,re,html,sys
p=pathlib.Path(__file__).parent/'sources'
for i in map(int,sys.argv[1:]):
 f=p/f'candidate-{i}.json'
 if not f.exists():continue
 j=json.load(open(f));t=j.get('full_text',j.get('fetch_error',''));sec=j.get('detail',{}).get('jobAd',{}).get('sections',{}).get('qualifications',{}).get('text','')
 if sec:t=re.sub('<[^>]+>',' ',html.unescape(sec))
 else:
  m=re.search(r'(?im)^\s*(?:Qualifications|Requirements|What you bring|What you.ll bring|What you.ll need|You have|You are|You.ll have|Who you are|About you|What we.re looking for)[^\n]*',t)
  if m:t=t[m.start():]
 print('\n###',i,j['company'],j['title'],'\n',t[:2600])
