"""Read-only owner verification of deployed source and exact document bytes."""
import concurrent.futures,getpass,gzip,hashlib,json,time,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
ORIGIN='https://daniel-career-search-september-2026.ds69999.chatgpt.site'
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs):raise RuntimeError('Unexpected redirect; authorization was not forwarded')
token=getpass.getpass('Private Site service token: ')
manifest=json.loads((ROOT/'runtime/generated/assets.json').read_text())
selected=[path for path in manifest['entries'] if path.startswith('/search-october22/') and path.endswith(('.pdf','.zip'))]
selected+=['/Daniel_Spurr_22_October_2026_application_packs.zip','/search-october22.html','/index.html','/priority-scores-data.js','/browse-index.js']
def check(path):
 opener=urllib.request.build_opener(NoRedirect());request=urllib.request.Request(ORIGIN+path,headers={'OAI-Sites-Authorization':'Bearer '+token})
 with opener.open(request,timeout=45)as response:
  data=response.read();encoding=response.headers.get('Content-Encoding');source=response.headers.get('X-Career-Asset-Source');status=response.status
 if encoding=='gzip':data=gzip.decompress(data)
 digest=hashlib.sha256(data).hexdigest();expected=manifest['entries'][path]
 if status!=200 or digest!=expected['sha256']:raise RuntimeError('Published bytes differ: '+path)
 return {'path':path,'status':status,'sha256':digest,'bytes':len(data),'source':source,'passed':True}
with concurrent.futures.ThreadPoolExecutor(max_workers=6)as pool:results=list(pool.map(check,selected))
receipt={'verifiedAt':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'origin':ORIGIN,'paths':len(results),'pdfs':sum(x['path'].endswith('.pdf')for x in results),'zips':sum(x['path'].endswith('.zip')for x in results),'passed':True,'results':results}
(ROOT/'ops/search-20261022/OWNER-READBACK.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({k:v for k,v in receipt.items()if k!='results'}))
