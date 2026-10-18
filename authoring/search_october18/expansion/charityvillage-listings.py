import datetime,hashlib,json,re,sys,time,urllib.request
from pathlib import Path
root=Path('work/search-oct18/charityvillage');root.mkdir(parents=True,exist_ok=True)
items=sys.argv[1:]
for n,slugpage in enumerate(items):
 slug,page=slugpage.split(':');url=f'https://www.charityvillage.com/jobs/{slug}?page={page}';req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (compatible; DanielCareerSearch/1.0)','Accept':'text/html,application/xhtml+xml'})
 out={'url':url,'checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 try:
  with urllib.request.urlopen(req,timeout=25) as r: body=r.read();out['httpStatus']=r.status;out['finalUrl']=r.geturl()
  p=root/f'{slug.replace("/","-")}-{int(page):02d}.html';p.write_bytes(body);out.update(path=str(p),bytes=len(body),sha256=hashlib.sha256(body).hexdigest())
 except Exception as e:out['error']=str(e)
 f=root/'listing-manifest.json';rows=json.load(open(f)) if f.exists() else [];rows=[r for r in rows if r.get('url')!=url];rows.append(out);json.dump(rows,open(f,'w'),indent=2)
 print(json.dumps(out))
 if n<len(items)-1:time.sleep(10)
