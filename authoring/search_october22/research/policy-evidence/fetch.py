import urllib.request,json,pathlib,concurrent.futures,re,html,sys
p=pathlib.Path('/workspace/career-search-2026-10-22/research/policy-evidence')
def get(u):
 try:
  r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=35);raw=r.read().decode('utf-8',errors='replace')
  v=re.sub(r'<(script|style)\b[^>]*>.*?</\1>','',raw,flags=re.S|re.I);t=html.unescape(re.sub('<[^>]+>','\n',v));t=re.sub(r'\n\s*\n','\n',t)
  links=[{'text':html.unescape(re.sub('<[^>]+>',' ',b)).strip(),'url':html.unescape(a)} for a,b in re.findall(r'<a\b[^>]*href=[\"\x27]([^\"\x27]+)[\"\x27][^>]*>(.*?)</a>',raw,re.S|re.I)]
  return {'url':u,'status':r.status,'final_url':r.url,'text':t,'links':links}
 except Exception as e:return {'url':u,'error':str(e)}
if __name__=='__main__':
 urls=json.load(sys.stdin)
 for i,d in enumerate(concurrent.futures.ThreadPoolExecutor(max_workers=4).map(get,urls)):
  (p/f'{sys.argv[1]}-{i}.json').write_text(json.dumps(d,indent=2));print(json.dumps({'i':i,'url':d['url'],'status':d.get('status'),'error':d.get('error'),'chars':len(d.get('text',''))}))
