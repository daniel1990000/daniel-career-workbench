"""Create reproducible application pairs after the exact PDF reviews pass."""
import csv, hashlib, io, json, zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
A=Path(__file__).parent
content=json.loads((A/'content.json').read_text())
manifest=json.loads((A/'pdf-manifest.json').read_text())
review=json.loads((A/'independent-review.json').read_text())
receipts=review.get('findings',review.get('receipts',[])) if isinstance(review,dict) else review
for doc in manifest:
 assert hashlib.sha256((ROOT/doc['path']).read_bytes()).hexdigest()==doc['sha256']
 q=next((q for q in receipts if q['sha256']==doc['sha256'] and q['uid']==doc['uid']),None)
 assert q and q['factualStatus']=='passed' and q['visualStatus']=='passed',doc['id']
 assert q['author']!=q['reviewer'] and q['pdfPagesInspected']==[1],doc['id']
 if doc['kind']=='resume':assert q.get('substantiveResumeStatus',q.get('substantiveStatus'))=='passed'
out=ROOT/'dist/search-november29'
def archive(path,files):
 with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
  for source,name in sorted(files,key=lambda x:x[1]):
   info=zipfile.ZipInfo(name,(2026,11,29,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o644<<16
   z.writestr(info,source.read_bytes())
allfiles=[]
for role in content['roles']:
 folder=out/role['id']
 files=[(f,f.name) for f in folder.iterdir() if f.is_file() and f.suffix!='.zip']
 archive(folder/'Daniel_Spurr_application_pair.zip',files)
 allfiles.extend((p,role['id']+'/'+name) for p,name in files)
fields=['id','uid','employer','title','new','conditional','reference_only','location','pay','employment','url','check']
s=io.StringIO();w=csv.DictWriter(s,fields);w.writeheader()
for r in content['roles']:
 x=r['selection'];w.writerow({'id':r['id'],'uid':r['uid'],'employer':r['employer'],'title':r['title'],'new':x['new'],'conditional':x['conditional'],'reference_only':not x['new'],'location':x['location'],'pay':x['pay'],'employment':x['employment'],'url':r['url'],'check':r['private_notes'][0] if x.get('priorSubmissionConfirmed') else r['requirements_map']['material_gap']})
(out/'role-index.csv').write_text(s.getvalue())
(out/'document-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
allfiles.extend([(out/'role-index.csv','role-index.csv'),(out/'document-manifest.json','document-manifest.json')])
archive(out/'Daniel_Spurr_29_November_2026_documents.zip',allfiles)
print(json.dumps({'roles':len(content['roles']),'pdfs':len(manifest),'new':sum(r['selection']['new'] for r in content['roles'])}))
