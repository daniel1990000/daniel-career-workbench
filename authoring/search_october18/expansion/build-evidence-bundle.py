import datetime,hashlib,json,tarfile,io
from pathlib import Path
base=Path('authoring/search_october18/expansion');work=Path('work/search-oct18');members=[]
def add(name,path,meta):
 p=Path(path);data=p.read_bytes();meta.update(archivePath=name,sourceBytes=len(data),bundleMemberSha256=hashlib.sha256(data).hexdigest());members.append((name,data,meta))
# Parent-read CharityVillage adverts plus three newly read details.
cv=json.load(open(base/'charityvillage-full-ads.json'))
cvids={'352841','350978','343232','351748','349106','341069'}
for x in cv['rows']:
 jid=x.get('identity','').split(':')[-1]
 if jid in cvids and x.get('detailCapturePath'):
  add('charityvillage/'+Path(x['detailCapturePath']).name,x['detailCapturePath'],{'source':'CharityVillage complete detail HTML','url':x.get('url'),'identity':x.get('identity'),'title':x.get('title'),'employer':x.get('employer'),'checkedAt':x.get('captureCheckedAt'),'capturePath':x.get('detailCapturePath'),'sourceCaptureSha256':x.get('detailCaptureSha256')})
# Key U of T / public-sector GTA adverts including this pass.
gids={'4900','4901','4905','4924','4929','5039','5178','5189','5259'}
for x in json.load(open(base/'govjobsgta-full-ads.json'))['candidates']:
 m=__import__('re').search(r'/jobs/(\d+)/',x.get('url',''))
 if m and m.group(1) in gids:
  add('govjobsgta/'+Path(x['sourceHtmlPath']).name,x['sourceHtmlPath'],{'source':'GovJobs GTA complete detail HTML','url':x.get('url'),'title':x.get('title'),'employer':x.get('employer'),'checkedAt':x.get('readAt'),'capturePath':x.get('sourceHtmlPath'),'sourceCaptureSha256':x.get('sourceHtmlSha256')})
# Exact original-employer-source captures that were publicly reachable.
for row in json.load(open(base/'employer-original-captures.json')):
 if row.get('path') and Path(row['path']).exists():
  add('employer-originals/'+Path(row['path']).name,row['path'],{'source':'Original employer/file URL exposed in complete listing','url':row.get('url'),'identity':row.get('id'),'checkedAt':row.get('checkedAt'),'capturePath':row.get('path'),'sourceCaptureSha256':row.get('sha256'),'contentType':row.get('contentType')})
manifest={'createdAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'memberCount':len(members),'files':[meta for _,_,meta in members],'note':'Durable exact source HTML/PDF captures for selected public adverts, including parent-read CharityVillage adverts and the final extraction pass. Complete-body capture does not mean candidate fit is approved. Original U of T pages returned 403 via configured network; GovJobs source pages remain preserved.'}
mb=json.dumps(manifest,ensure_ascii=False,indent=2).encode();(base/'selected-evidence-manifest.json').write_bytes(mb)
out=base/'selected-evidence.tar.gz'
with tarfile.open(out,'w:gz',compresslevel=9) as t:
 for name,data,_ in members:
  info=tarfile.TarInfo(name);info.size=len(data);t.addfile(info,io.BytesIO(data))
 info=tarfile.TarInfo('manifest.json');info.size=len(mb);t.addfile(info,io.BytesIO(mb))
print(json.dumps({'archive':str(out),'members':len(members),'compressedBytes':out.stat().st_size},indent=2))
