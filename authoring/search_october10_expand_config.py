from pathlib import Path
import json,re,urllib.parse
root=Path(__file__).resolve().parents[1]; research=root.parent/'research'
cfg=json.load(open(root/'authoring/career-ops/config.json')); known={b['careers_url'].lower().rstrip('/') for b in cfg['boards']}; out=[];seen=set()
for file in sorted(research.glob('*.json')):
 if file.name=='prior_jobs.json':continue
 for url in re.findall(r'https://[^\s\)\"<>]+',file.read_text()):
  url=url.replace('\\n','');u=urllib.parse.urlparse(url); p=u.path.strip('/').split('/');host=u.hostname or '';board=None
  if host in ['jobs.lever.co','jobs.ashbyhq.com','job-boards.greenhouse.io','boards.greenhouse.io'] and p and p[0]:board='https://'+host+'/'+p[0]
  elif host.endswith('.myworkdayjobs.com') and p:
   if re.match(r'^[a-z]{2}-[A-Z]{2}$',p[0]):p=p[1:]
   if p:board='https://'+host+'/'+p[0]
  elif host=='jobs.smartrecruiters.com' and p and p[0]:board='https://'+host+'/'+p[0]
  elif host.endswith('.bamboohr.com'):board='https://'+host+'/careers'
  if not board or board.lower().rstrip('/') in known or board.lower() in seen:continue
  seen.add(board.lower());out.append(dict(name=p[0] if 'myworkday' not in host else host.split('.')[0],careers_url=board,source_url=url,max_pages=25))
cfg['boards']=out;target=root/'authoring/career-ops/october10-expansion-config.json';target.write_text(json.dumps(cfg,indent=2));print(len(out),'additional evidenced ATS boards');print([b['careers_url'] for b in out])
