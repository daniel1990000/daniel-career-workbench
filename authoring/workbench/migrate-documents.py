"""Populate exact retained documents, then verify the complete R2 object inventory.
Service token is read from a hidden prompt, never saved. No personal records endpoint.
"""
import argparse,concurrent.futures,getpass,hashlib,json,threading,time,urllib.request,urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
ORIGIN='https://daniel-career-search-september-2026.ds69999.chatgpt.site'
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*args,**kwargs):raise RuntimeError('Unexpected redirect; authorization was not forwarded.')
def run(out,verify_only=False):
 token=getpass.getpass('Private Site service token: ');manifest=json.loads((ROOT/'runtime/generated/assets.json').read_text());objects=manifest['objects'];opener=urllib.request.build_opener(NoRedirect());limit=16*1024*1024;condition=threading.Condition();active=[0];waiting=[]
 def call(path,data,method='POST',mime='application/json'):
  for attempt in range(5):
   try:
    request=urllib.request.Request(ORIGIN+path,data=data,method=method,headers={'OAI-Sites-Authorization':'Bearer '+token,'Content-Type':mime})
    with opener.open(request,timeout=90) as response:return json.loads(response.read())
   except urllib.error.HTTPError as error:
    if error.code not in [429,500,502,503,504]:raise RuntimeError('Site request failed with HTTP '+str(error.code)) from None
   except (OSError,TimeoutError):pass
   if attempt==4:raise RuntimeError('Site request did not complete after bounded retries.')
   time.sleep(min(2**attempt,8))
 def status():
  results=[]
  batches=[objects[i:i+32] for i in range(0,len(objects),32)]
  with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
   for result in pool.map(lambda batch:call('/api/career/assets/status',json.dumps({'keys':[o['sha256'] for o in batch]}).encode()),batches):results.extend(result['objects'])
  return {o['key']:o['present'] for o in results}
 present=status();missing=[o for o in objects if not present[o['sha256']]];print(json.dumps({'objects':len(objects),'alreadyVerified':len(objects)-len(missing),'toUpload':len(missing)}),flush=True)
 def upload(item):
  size=item['bytes']
  ticket=object()
  with condition:
   waiting.append(ticket);condition.wait_for(lambda:waiting[0] is ticket and (active[0]==0 or active[0]+size<=limit));waiting.pop(0);active[0]+=size;condition.notify_all()
  try:
   data=(ROOT/'dist'/item['path']).read_bytes()
   if len(data)!=size or hashlib.sha256(data).hexdigest()!=item['sha256']:raise RuntimeError('Retained document differs from manifest.')
   result=call('/api/career/assets/'+item['sha256'],data,'PUT','application/octet-stream')
   if result.get('sha256')!=item['sha256'] or not result.get('saved'):raise RuntimeError('Upload receipt differs from source.')
   return True
  finally:
   with condition:active[0]-=size;condition.notify_all()
 if missing and not verify_only:
  with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
   futures=[pool.submit(upload,item) for item in missing]
   for count,future in enumerate(concurrent.futures.as_completed(futures),1):
    future.result()
    if count%100==0 or count==len(missing):print(json.dumps({'uploaded':count,'totalMissing':len(missing)}),flush=True)
 verified=status();keys=sorted(o['sha256'] for o in objects);passed=len(verified)==len(objects) and all(verified.values())
 receipt={'schema':1,'siteProjectId':'appgprj_6aa4df2a84fc819195baef27de76738c','origin':ORIGIN,'verifiedAt':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'passed':passed,'objects':len(objects),'bytes':sum(o['bytes'] for o in objects),'manifestObjectSetSHA256':hashlib.sha256('\n'.join(keys).encode()).hexdigest(),'verifiedKeys':sorted(k for k,v in verified.items() if v),'verification':'Local SHA256 + exact upload digest + R2 checksum + full HEAD size/custom SHA256 inventory. Existing source URLs retained.'}
 out=Path(out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items() if k!='verifiedKeys'}),flush=True)
 if not passed:raise RuntimeError('Incomplete R2 inventory; retain compatible delivery.')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--verify-only',action='store_true');a=p.parse_args();run(a.out,a.verify_only)
