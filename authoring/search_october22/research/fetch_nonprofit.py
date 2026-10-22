import urllib.request,concurrent.futures,pathlib,re,html,json,sys
p=pathlib.Path('/workspace/career-search-2026-10-22/research/raw');p.mkdir(exist_ok=True)
def fetch(pair):
 name,u=pair
 try:
  r=urllib.request.urlopen(u,timeout=35);raw=r.read();(p/(name+'.raw')).write_bytes(raw)
  if u.endswith('.pdf'):return name,u,'PDF downloaded',str(p/(name+'.raw'))
  if u.endswith('.docx'):return name,u,'DOCX downloaded',str(p/(name+'.raw'))
  raw=raw.decode(errors='replace');clean=re.sub(r'<(script|style)[\s\S]*?</\1>','',raw);t=html.unescape(re.sub('<[^>]+>',' ',clean));t=re.sub(r'\s+',' ',t)
  links=[(re.sub(r'\s+',' ',html.unescape(re.sub('<[^>]+>',' ',label))).strip(),html.unescape(href)) for href,label in re.findall(r'<a[^>]*href=[\"\']([^\"\']+)[\"\'][^>]*>([\s\S]*?)</a>',raw)]
  (p/(name+'.txt')).write_text(t+'\nLINKS\n'+json.dumps(links))
  return name,u,r.status,t[:22000],links
 except Exception as e:return name,u,str(e)
if __name__=='__main__':
 for x in concurrent.futures.ThreadPoolExecutor(5).map(fetch,json.loads(sys.stdin.read())):print(json.dumps(x))
