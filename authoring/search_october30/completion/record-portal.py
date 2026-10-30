"""Record a parent-observed confirmation; never infers submission from an upload/OTP."""
from pathlib import Path
import json,sys,datetime,hashlib
A=Path(__file__).resolve().parent.parent;C=A/'completion';B=Path('/workspace/career-batch-20261030/completion');ROOT=A.parents[1]
prefix=sys.argv[1];result=json.loads((B/(prefix+'-application-result.json')).read_text());assert result['submitted'] is True
role=next(r for r in (json.loads((A/'selected.json').read_text())+json.loads((C/'followups.json').read_text()))if r['id']==result['pairId']);docs=result.get('documents')
if docs is None:docs=json.loads((B/(prefix+'-submit-attempt.json')).read_text())['documents']
assert docs
for d in docs:assert hashlib.sha256((ROOT/d['path']).read_bytes()).hexdigest()==d['sha256']
(C/(prefix+'-application-result.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
stamp=result.get('checkedAt')or datetime.datetime.now(datetime.timezone.utc).isoformat();receipt={'pairId':role['id'],'employer':role['employer'],'title':role['title'],'receivedAt':stamp,'confirmationURL':result['url'],'onScreenConfirmation':result['afterText'],'documents':docs,'deliveryMethods':result.get('deliveryMethods',{}),'confirmedSubmitted':True,'doNotRepeat':True,'existingTrackingUID':role['uid']}
(C/(prefix+'-confirmation-receipt.json')).write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
p=ROOT/'authoring/workbench/application-activity.json';data=json.loads(p.read_text());record={'uid':role['uid'],'employer':role['employer'],'title':role['title'],'state':'portal_submitted_receipt_confirmed','label':'Submitted; employer receipt confirmed','detail':'Employer portal confirms the application was received. Reviewed materials supplied: '+', '.join(d['kind']for d in docs)+'. Do not repeat.','confirmedSubmitted':True,'doNotRepeat':True,'source':str((C/(prefix+'-confirmation-receipt.json')).relative_to(ROOT)),'url':role['applicationUrl'],'sentAt':stamp}
if not any(r['uid']==record['uid']for r in data['records']):data['records'].append(record)
data['checkedAt']=stamp;p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'recorded':role['id'],'uid':role['uid'],'documents':len(docs)}))
