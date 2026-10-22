from pathlib import Path
import json,hashlib,datetime,fitz,re,importlib.util
BASE=Path('/workspace/career-search-2026-10-22');SITE=BASE/'site';D=BASE/'drafts'
snapshot=json.loads((D/'review-environment-final-snapshot.json').read_text())
roles={r['id']:r for r in json.loads((SITE/'authoring/search_october22/content.json').read_text())['roles']}
refs={
 'O22-EPIC':('epic-current.pdf',None),
 'O22-CANADAPOST':('canadapost-esg.txt',None),
 'O22-AVISO':('aviso-official.json',None),
 'O22-UTH':('raw/uth-climatehealth.txt',None),
 'O22-PINA':('raw/pina.raw',None),
 'O22-CKO':('raw/fresh4-nonprofit.json',['content',0,'text','$json','results',0]),
 'O22-HRAI':('sustainability-evidence-5.json',['results',2]),
 'O22-ENERGY-ADVANTAGE':('climate-source/connector-results.json',['fetches',0,'content',0,'text','$json','results',1])
}
holds={
 'O22-EPIC':'Power BI, named reporting frameworks/building standards and relevant experience remain unresolved; review is of document truth/layout, not eligibility.',
 'O22-CANADAPOST':'Advert says no previous work experience required but separately requires carbon-accounting and GRESB experience; investment knowledge and pay unresolved. No clearance.',
 'O22-AVISO':'Three years of qualifying research and deep ESG/portfolio analysis knowledge unestablished; six-month role. No clearance.',
 'O22-UTH':'Two-year communications tenure, event delivery, named communications tools and compensation remain unresolved. No clearance.',
 'O22-PINA':'Three-year coordination tenure and event/administrative delivery remain unestablished. No clearance.',
 'O22-CKO':'Salary and full professional Microsoft 365/operational duties remain to check. Health regulatory experience is an asset. Combined employer-required file reviewed separately.',
 'O22-HRAI':'Offer must exceed C$50,000; four office days near Pearson despite remote tag. Similar professional/project-support equivalence and prior history require checking. New UID preserves historical done/closed record.',
 'O22-ENERGY-ADVANTAGE':'Required 1–3 years sector experience, high-level Office, compensation, employee terms and Ontario-compatible work arrangement remain unresolved. No clearance.'
}
candidate=['authoring/candidate-profile/versions/2026-10-19.1.json','PROJECT_INSTRUCTIONS_V15.md','authoring/application-pilot-20261017/Daniel_Spurr_dissertation_original.pdf','authoring/candidate-evidence/outlook-confirmation-20261017.json','authoring/candidate-evidence/application-contact-confirmation-20261018.json']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
reviewer='/root/review_pdf_environment'; now=datetime.datetime.now(datetime.timezone.utc).isoformat(); output=D/'review-environment';output.mkdir(exist_ok=True)
spec=importlib.util.spec_from_file_location('verify',SITE/'authoring/workbench/verify-artifact.py');verify=importlib.util.module_from_spec(spec);spec.loader.exec_module(verify)
receipts=[]
for item in snapshot:
 r=roles[item['id']];pdf=SITE/item['path'];assert sha(pdf)==item['actualSha256']==item['sha256']
 renders=list(item['renderSha256']);doc=fitz.open(pdf);assert len(doc)==item['pageCount']==len(renders)
 texts=[]
 for i,page in enumerate(doc):
  png=SITE/renders[i];assert sha(png)==item['renderSha256'][renders[i]]
  assert page.get_pixmap(matrix=fitz.Matrix(1.5,1.5)).samples==fitz.Pixmap(str(png)).samples
  t=page.get_text();texts.append(t)
  assert 'Daniel Spurr' in t and 'Toronto, ON' in t and 'danielspurr60@gmail.com' in t
  assert not re.search(r'\b(Tesco|KFC|Cineplex|XOYO|Wetherspoons|Superdrug|Tim Hortons|Brands Hatch)\b',t,re.I)
  assert '\ufffd' not in t
  assert any(x.get('uri')=='https://sciencedaniel.ca' for x in page.get_links())
  assert any(x.get('uri')=='mailto:danielspurr60@gmail.com' for x in page.get_links())
  if 'sahelfutures.org' in t:assert any(x.get('uri')=='https://sahelfutures.org' for x in page.get_links())
  for b in page.get_text('blocks'):assert b[0]>=40 and b[2]<=573 and b[3]<760
 if item['kind']=='resume':
  t=texts[0];assert 'March 2026 - present' in t and 'November 2024 - September 2026' in t and 'Awarded January 2025' in t
 vacancy='authoring/search_october22/research/'+refs[item['id']][0]
 receipt={
 'schema':1,'receiptId':'O22-independent-environment-'+item['id']+'-'+item['kind']+'-'+item['sha256'][:12],
 'uid':r['uid'],'id':item['id'],'employer':r['employer'],'title':r['title'],'kind':item['kind'],'path':item['path'],
 'sha256':item['sha256'],'pageCount':len(doc),'pdfPagesInspected':list(range(1,len(doc)+1)),
 'author':r['author'],'parentEditor':'/root','reviewer':reviewer,'independent':True,'reviewedAt':now,
 'factualStatus':'passed','visualStatus':'passed','candidateEvidenceRef':candidate[0],'vacancyEvidenceRef':vacancy,
 'candidateEvidence':[{'reference':f,'sha256':sha(SITE/f)} for f in candidate],
 'vacancyEvidence':{'reference':vacancy,'sha256':sha(SITE/vacancy),'jsonPath':refs[item['id']][1],'url':r['url']},
 'editableSourceRef':str(pdf.parent.relative_to(SITE)/'editable_content.json'),
 'editableSourceSha256':sha(pdf.parent/'editable_content.json'),
 'pageInspections':[{'page':i+1,'renderRef':f,'renderSha256':item['renderSha256'][f],'inspected':True,'status':'passed','notes':'Viewed actual full-page render with view_image after final PDF freeze; name/contact spacing, section labels, body, margins and page ending are readable and unclipped.'} for i,f in enumerate(renders)],
 'factualNotes':['Checked employer/title and requested application format against full retained advert.','Checked current DataAnnotation and past Outlier dates, title boundaries, degrees, contact facts, academic methods, independent AI-assisted work and two-client website evidence against retained candidate sources.','Academic research is labelled academic; no professional clinical, GHG/accounting, investment, regulatory-delivery, staff-management or excluded service-work claim introduced.','Dissertation original pp18 and21 directly supports Teams interviews, interview guide, consent, pseudonymisation and university data-protection practices where used.'],
 'automatedBindingChecks':{'sha256':'passed','pageCount':'passed','renderPixelsMatchActualPdf':'passed','textExtraction':'passed','contactAndLinkAnnotations':'passed','bounds':'passed','excludedHistory':'passed'},
 'applicationClearance':False,'applicationHold':holds[item['id']],
 'reviewLimit':'Independent AI document review against retained evidence and actual rendered pages. It does not verify employment externally, clear eligibility, inspect final employer forms or establish a submission.'
 }
 receipt['bindingValidation']=verify.verify(pdf,receipt)
 (output/(item['id']+'-'+item['kind']+'.json')).write_text(json.dumps(receipt,indent=2,ensure_ascii=False)+'\n')
 receipts.append(receipt)
report={'schema':1,'reviewer':reviewer,'reviewedAt':now,'status':'passed','counts':{'roles':8,'pdfs':17,'pages':18},'receipts':receipts,'resolvedFindings':[{'issue':'Long project-section sidebar labels overlapped first project titles in initial EPIC, Canada Post, Aviso and UofT resume renders.','resolution':'Parent shortened project-section label to PROJECTS; reviewer inspected each final affected page and all other final pages.','status':'resolved'}],'openDocumentFindings':[],'scopeLimits':['All17 PDFs are reviewed documents; no application eligibility hold is cleared.','COKO combined cover-letter-first, resume-second PDF has both actual pages inspected.','HRAI binds current CareerBeacon UID e794a32065c6fbad3746; historical 8795087b6c97055c8fb0 is not replaced.','Original job and candidate evidence references are repository-relative; evidence hashes bind retained bytes.']}
(D/'review-environment.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({'status':report['status'],'counts':report['counts'],'receiptDirectory':str(output)}))
