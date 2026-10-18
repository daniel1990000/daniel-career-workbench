import json,re,html,datetime
from pathlib import Path
out=Path('authoring/search_october18/all-review');rows=[json.loads(x) for x in open(out/'corpus.ndjson')]
def lines(text):
 text=html.unescape(re.sub(r'<[^>]+>','\n',text or ''))
 return [re.sub(r'\s+',' ',x).strip() for x in re.split(r'\n+',text) if re.sub(r'\s+',' ',x).strip()]
HEAD=re.compile(r'^(essential qualifications?|minimum qualifications?|required qualifications?|qualifications?|requirements?|what you bring|what you.ll bring|experience and qualifications?|skills and experience|education and experience|preferred qualifications?|preferred skills?|assets?|nice to have|desired qualifications?|what we.re looking for|your profile)\s*:?',re.I)
STOP=re.compile(r'^(benefits?|what we offer|equal opportunity|how to apply|to apply|application instructions|application process|company overview|about (the|our|this) company|closing date|deadline|our commitment)\b',re.I)
DUTY=re.compile(r'^(responsibilities|what you.ll do|what you will do|key responsibilities|your role|role responsibilities|duties|job duties|about the role)\s*:?',re.I)
TERMS=re.compile(r'\b(salary|pay range|compensation|annual salary|hour[s]? per week|work hours|schedule|employment type|full[- ]time|part[- ]time|contract duration|term position|closing date|deadline|applications close|posted on|location address)\b',re.I)
def cards(r):
 ls=lines(r['fullText']); qualifications=[];duties=[];terms=[]
 for i,l in enumerate(ls):
  if TERMS.search(l) and len(terms)<20:terms.append(l)
  if DUTY.match(l):
   for q in ls[i+1:i+4]:
    if not HEAD.match(q) and not DUTY.match(q):duties.append(q)
  if HEAD.match(l):
   block=[l];
   for q in ls[len([]):]:pass
   # bounded by next recognized section heading; preserve every qualification line
   start=ls.index(l)
   for q in ls[start+1:]:
    if HEAD.match(q) or DUTY.match(q) or STOP.match(q):break
    block.append(q)
   qualifications.append('\n'.join(block))
 # unique duty lines, preserve source wording
 duties=list(dict.fromkeys(duties))[:3]
 qcount=sum(len(x.splitlines()) for x in qualifications);decisive=[]
 for sec in qualifications:
  for ln in sec.splitlines():
   if len(ln)>18 and not HEAD.match(ln):decisive.append(ln)
 requirementExcerpt=decisive[:8]
 return {'index':r['index'],'identity':r['identity'],'title':r['title'],'employer':r['employer'],'location':r['location'],'url':r['url'],'sourceHash':r['sha256'],'bodyChars':r['bodyChars'],'captureDepth':r['captureDepth'],'sourceRef':r['sourceRef'],'termsLines':terms,'dutyLines':duties,'qualificationSections':qualifications,'decisiveRequirementLines':requirementExcerpt,'qualificationLineCount':qcount,'qualificationsHaveMoreThanExcerpt':qcount>8}
main=[c for c in rows if str(c.get('dashboardSource','')).startswith('Configured') and c.get('retrievalStatus')=='recovered']
# Cards keyed by exact dashboard page indices; 25-40 per file where enough source exists.
for start in range(0,len(main),30):
 batch=main[start:start+30];p=out/f'main-source-cards-batch-{start//30+1:02d}-indices-{batch[0]["index"]:04d}-{batch[-1]["index"]:04d}.jsonl';p.write_text(''.join(json.dumps(cards(r),ensure_ascii=False)+'\n' for r in batch))
# Expanded evidence cards for every row; no fabricated candidate fit. Suggestions await manual review.
expanded=[c for c in rows if not str(c.get('dashboardSource','')).startswith('Configured')]
decision_file=out/'expanded-review-decisions.json'
decision_rows={x['index']:x for x in json.loads(decision_file.read_text())} if decision_file.exists() else {}
with open(out/'expanded-review.ndjson','w') as f:
 for r in expanded:
  if r['retrievalStatus']=='recovered' or r['index'] in decision_rows:
   c=cards(r);quals=c['qualificationSections'];quote=next((x for x in quals if x.strip()),'')
   result={'index':r['index'],'identity':r['identity'],'decision':'Verify first','reason':'Source body captured; candidate-specific preliminary fit review not yet completed.','biggestGap':None,'evidenceMatch':'not reviewed','candidateEvidenceIds':[],'sourceQuotes':[],'reviewDepth':'full_advert_body_available_review_pending','nextAction':'Read complete source qualification and duties; assess against current_preferences/v15.','reviewedAt':None,'sourceSha256':r['sha256'],'sourceRef':r['sourceRef']}
   if r['index'] in decision_rows:
    result.update(decision_rows[r['index']]);result['identity']=r['identity'];result['sourceSha256']=r['sha256'];result['sourceRef']=r['sourceRef']
   f.write(json.dumps(result,ensure_ascii=False)+'\n')
  else:
   f.write(json.dumps({'index':r['index'],'identity':r['identity'],'decision':'Verify first','reason':'No full advert body captured yet; source retrieval pending.','biggestGap':None,'evidenceMatch':'not reviewed','candidateEvidenceIds':[],'sourceQuotes':[],'reviewDepth':'limited_source','nextAction':'Retrieve the public employer advert or record precise access failure; then review.','reviewedAt':None,'sourceSha256':None,'sourceRef':r['sourceRef'],'retrievalStatus':r['retrievalStatus'],'retrievalError':r['retrievalError']},ensure_ascii=False)+'\n')
print(json.dumps({'mainReadyCards':len(main),'expandedRows':len(expanded),'mainCardFiles':[p.name for p in sorted(out.glob('main-source-cards-*.jsonl'))]},indent=2))
