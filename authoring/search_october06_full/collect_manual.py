from pathlib import Path
import urllib.request,re,json,html,concurrent.futures
P=Path(__file__).resolve().parent;S=P/'sources'
entries=[
('michener','https://jobs.smartrecruiters.com/UniversityHealthNetwork/744000152207416'),
('treow','https://treowgroup.catsone.com/careers/94286-TreowGroup-Recruitment/jobs/16710186-Environmental-Coordinator/'),
('global-aero','https://www.global-aero.com/career/underwriting-assistant-markham-ontario/'),
('informa','https://jobs.smartrecruiters.com/InformaGroupPlc/744000152536599'),
('klick-social','https://jobs.smartrecruiters.com/Klick1/744000148319359-paid-social-coordinator'),
('hitachi','https://careers.hitachi.com/project-coordinator/job/R0146367'),
('clearspace','https://clearspace.applytojob.com/apply/q7ocm7JwFk/Project-Coordinator-Junior-Project-Coordinator'),
('tandt','https://ca.indeed.com/viewjob?jk=0dd334b412e1e9e0'),
('pcl','https://ca.indeed.com/viewjob?jk=8426514c43b44005'),
('murata','https://careers.murata-ps.com/job/Markham-Document-Control-Specialist-ON-L3R-0J3/1436230900/'),
('randstad','https://www.randstad.com/jobs/underwriting-assistant_markham_47467769/'),
('wildbrain','https://jobs.smartrecruiters.com/WildBrain/3743990015135807-sales-content-coordinator-'),
('assystem','https://ca.indeed.com/viewjob?jk=f922ec69c8843384'),
('ciro','https://ca.indeed.com/viewjob?jk=7d5bb34ae18b80be'),
('starcom','https://careers.publicisgroupe.com/jobs/155173?lang=en-us'),
('uhn-ra1','https://jobs.smartrecruiters.com/UniversityHealthNetwork/744000151477709-research-analyst-i'),
('uhn-ra2','https://jobs.smartrecruiters.com/UniversityHealthNetwork/744000151848370-research-analyst-ii-jay-sari-sonshine-centre'),
('canadavisa','https://jobs.ashbyhq.com/canadavisa/d17ee96c-ff1b-44fb-b35f-f4897dbd8167'),
('alan','https://jobs.ashbyhq.com/Alan/1dff3165-f073-4d57-bc02-f7cddfef2dd1')]
def clean(s):
 for _ in range(2):s=html.unescape(s)
 s=re.sub(r'<(script|style|svg)\b[^>]*>.*?</\1>','',s,flags=re.S|re.I);s=re.sub(r'</(?:p|li|div|h[1-6])>','\n',s);s=re.sub('<[^>]+>',' ',s);return re.sub(r'[^\S\n]+',' ',s).strip()
def get(e):
 k,u=e;f=S/(k+'.html')
 try:
  s=f.read_text()if f.exists()else urllib.request.urlopen(u,timeout=35).read().decode();f.write_text(s)
  jd=None
  for x in re.findall(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',s,re.S):
   try:
    j=json.loads(x)
    if isinstance(j,dict)and j.get('@type')=='JobPosting':jd=j
   except:pass
  t=clean(jd['description']if jd else s);(S/(k+'.txt')).write_text(t);return {'key':k,'url':u,'raw':jd,'text':t}
 except Exception as e:return {'key':k,'url':u,'error':str(e)}
r=list(concurrent.futures.ThreadPoolExecutor(4).map(get,entries));(P/'manual.json').write_text(json.dumps(r,indent=2));print([(x['key'],len(x.get('text','')),x.get('error'))for x in r])
