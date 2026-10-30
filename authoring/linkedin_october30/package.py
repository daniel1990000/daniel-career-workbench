from pathlib import Path
import json,html,zipfile,hashlib
A=Path(__file__).parent;root=A.parents[1];out=root/'dist/linkedin-october30';review=json.loads((A/'review.json').read_text());manifest=json.loads((A/'pdf-manifest.json').read_text())
for d in manifest:
 r=json.loads((A/'receipts'/f"{d['id']}-{d['kind']}.json").read_text())
 assert r['sha256']==hashlib.sha256((root/d['path']).read_bytes()).hexdigest() and r['visualStatus']==r['factualStatus']=='passed'
for r in review['records']:
 folder=out/r['id']
 with zipfile.ZipFile(folder/'Daniel_Spurr_application_pair.zip','w',zipfile.ZIP_DEFLATED) as z:
  for p in sorted(folder.iterdir()):
   if p.suffix!='.zip':z.write(p,p.name)
with zipfile.ZipFile(out/'Daniel_Spurr_30_October_application_packs.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted(out.glob('O30-*/*')):
  if p.suffix!='.zip':z.write(p,str(p.relative_to(out)))
e=lambda x:html.escape(str(x),quote=True)
cards=[]
for r in review['records']:
 base=r['id']+'/'
 cards.append(f'''<article id="{e(r['id'])}"><p class="eyebrow">{'Conditional support-role target' if r['id']=='O30-SAMUEL' else 'Suitable application target · checks remain'}</p><h2>{e(r['employer'])}</h2><h3>{e(r['title'])}</h3><p>{e(r['location'])} · {e(r['pay'])}</p><p>{e(r['reason'])}</p><p><strong>Check:</strong> {e(r['biggestGap'])}</p>{'<p><strong>Deadline: 10 November 2026; rolling review.</strong></p>' if r['deadlineDay'] else ''}<div class="links"><a href="{e(r['url'])}" target="_blank" rel="noopener">Application URL ↗</a><a href="{base}Daniel_Spurr_resume.pdf" target="_blank">Resume PDF</a><a href="{base}Daniel_Spurr_cover_letter.pdf" target="_blank">Cover letter PDF</a><a href="{base}Daniel_Spurr_application_pair.zip" download>Download pair</a><a href="{base}preparation_notes.txt">Preparation notes</a></div><p class="note">{e(r['history'])}</p></article>''')
holds=''.join('<li><strong>'+e(r['employer'])+' · '+e(r['title'])+':</strong> '+e(r['reason'])+'</li>' for r in review['held'])
page='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>30 October application packs · Daniel Spurr</title><style>*{box-sizing:border-box}body{margin:0;background:#f6f4ee;color:#202925;font:16px/1.6 system-ui,sans-serif}main{max-width:1050px;margin:auto;padding:32px 24px}h1{font-family:Georgia,serif;font-size:clamp(2rem,6vw,3.2rem);line-height:1.1}h2{margin:0;font-size:1.45rem}h3{font-size:1.1rem;margin:.3rem 0}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,390px),1fr));gap:20px}article{background:white;border:1px solid #d6ddd5;border-radius:12px;padding:24px}.eyebrow{font-size:.8rem;font-weight:700;color:#34594b}.links{display:flex;gap:10px;flex-wrap:wrap}.links a,.back{color:#164d3e;font-weight:650}.links a{padding:8px 12px;border:1px solid #acc3b7;border-radius:6px}.note{font-size:.85rem;color:#526359}li{margin-bottom:15px}a:focus-visible{outline:3px solid #db9e29;outline-offset:3px}</style></head><body><main><a class="back" href="../index.html">← Career dashboard</a><p class="eyebrow">Checked 30 October 2026</p><h1>New application packs</h1><p>Three credible application targets and one conditional support role, each with a tailored resume, cover letter and application link. Eight PDFs passed independent factual and page-by-page visual review.</p><p>TreowGroup is a refreshed existing role. Earlier documents and application states are preserved. Check your current history and the final employer questions before applying.</p><p><a class="back" href="Daniel_Spurr_30_October_application_packs.zip" download>Download all four packs</a></p><div class="grid">'''+''.join(cards)+'''</div><h2 style="margin-top:40px">Held after qualification review</h2><p>These five remain research leads. No new documents were created for them in this batch.</p><ul>'''+holds+'''</ul><p class="note">No applications were submitted. Preparation is not employer acceptance or a NOC/CEC assessment.</p></main></body></html>'''
(out/'index.html').write_text(page)
