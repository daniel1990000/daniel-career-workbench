from pathlib import Path
import json,hashlib,zipfile
import fitz
ROOT=Path(__file__).resolve().parents[2];A=Path(__file__).parent;OUT=ROOT/'dist/search-october22'
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(p,d):Path(p).write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
manifest=read(A/'pdf-manifest.json')
receipts=[r for name in ['review-environment','review-backlog'] for r in read(A/'drafts'/(name+'.json'))['receipts']]
assert len(manifest)==len(receipts)
by_path={r['path']:r for r in receipts};assert len(by_path)==len(manifest)
for item in manifest:
    r=by_path[item['path']];p=ROOT/item['path']
    assert item['sha256']==r['sha256']==sha(p),str(p)
    assert item['uid']==r['uid'] and r['reviewer'] not in [r['author'],r['parentEditor']]
    assert r['factualStatus']==r['visualStatus']=='passed' and r['independent']
    with fitz.open(p) as d:assert len(d)==r['pageCount']==item['pageCount']
    assert r['pdfPagesInspected']==list(range(1,r['pageCount']+1))
    evidence=r['candidateEvidence']+(r['vacancyEvidence'] if isinstance(r['vacancyEvidence'],list) else [r['vacancyEvidence']])
    for s in evidence:assert sha(ROOT/s['reference'])==s['sha256'],s['reference']
    if r.get('editableSourceSha256'):assert sha(ROOT/r['editableSourceRef'])==r['editableSourceSha256']
    for page in r['pageInspections']:
        ref=page.get('renderRef',page.get('render'));render=ROOT/ref
        if not render.exists():render=A/'pdf-pages'/Path(ref).name
        assert sha(render)==page['renderSha256'],ref
    item['independentReview']='passed';item['reviewer']=r['reviewer'];item['reviewReceipt']=r['receiptId']
pages=sum(r['pageCount'] for r in manifest)
write(A/'pdf-manifest.json',manifest);write(A/'independent-reviews.json',{'schema':1,'documents':len(manifest),'pages':pages,'receipts':receipts,'eligibilityCleared':False})
roles=read(A/'content.json')['roles']
for role in roles:
    folder=OUT/role['id']
    with zipfile.ZipFile(folder/'Daniel_Spurr_application_pair.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(folder.glob('*.pdf')):z.write(p,p.name)
readme=f'22 October 2026 application documents\n\n{len(roles)} tailored résumé and cover-letter pairs; independent factual and every-page visual review passed.\n\nRead each preparation_notes.txt before applying: qualification, employment, pay, location and form checks remain. No application was submitted.\n\nCOKO requests one combined file: use Daniel_Spurr_cover_letter_and_resume.pdf. Other individual PDFs remain available. Never upload private preparation notes or the bulk ZIP to an employer.\n'
(OUT/'README.txt').write_text(readme)
with zipfile.ZipFile(ROOT/'dist/Daniel_Spurr_22_October_2026_application_packs.zip','w',zipfile.ZIP_DEFLATED) as z:
    z.write(OUT/'README.txt','README.txt')
    for role in roles:
        for p in sorted((OUT/role['id']).iterdir()):
            if p.suffix in ['.pdf','.txt','.json']:z.write(p,str(p.relative_to(OUT)))
print(json.dumps({'reviewedPDFs':len(manifest),'inspectedPages':pages,'pairs':len(roles),'zipBytes':(ROOT/'dist/Daniel_Spurr_22_October_2026_application_packs.zip').stat().st_size}))
