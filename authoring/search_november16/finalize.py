"""Apply final readable role notes without altering independently reviewed PDF prose."""
from pathlib import Path
import json,shutil
R=Path(__file__).resolve().parents[2];A=Path(__file__).parent
replacements=json.loads((A/'display-cleanups.json').read_text())
def clean(text):
 for old,new in replacements.items():text=text.replace(old,new)
 return text
ss=json.loads((A/'selected.json').read_text());c=json.loads((A/'content.json').read_text())
for r in ss:
 for k in ['reason','gap','requirements','pay','location','docInstructions']:
  if isinstance(r.get(k),str):r[k]=clean(r[k])
 if r['id']=='N16-Q-057':
  route=json.loads((A/'sources/NCRA-route-confirmation.json').read_text());assert 'barry@ncra.ca'in route['text']
  r['gap']='The original employer PDF confirms barry@ncra.ca as the application route. Confirm accessible-content examples and occasional travel. Fixed eight-month contract with no current extended benefits; annualized base is not total term earnings.'
  r['docInstructions']='Email route verified in the original NCRA advert; subject: Learning and Development Coordinator – Daniel Spurr. Resume and cover letter prepared; no email sent.'
for r in c['roles']:
 r['private_notes']=[clean(s)for s in r.get('private_notes',[])]
 if r['id']=='N16-Q-057':r['private_notes']=[s.replace('The aggregator hides the employer application email. Recover the actual published NCRA contact/route before sending; do not guess an address.','The original NCRA employer PDF confirms barry@ncra.ca as the application email. No email was sent.')for s in r['private_notes']]
 folder=R/'dist/search-november16'/r['id'];folder.mkdir(exist_ok=True)
 (folder/'preparation_notes.txt').write_text('\n'.join(r['private_notes'])+'\n\nPrepared documents. No application submitted. Resolve the recorded requirements and current employer form before applying.\n')
for name,data in [('selected.json',ss),('content.json',c)]:(A/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
shutil.copyfile(R/'ops/improvements/WORKFLOW-IMPROVEMENTS.txt',R/'dist/workflow-improvements.txt')
