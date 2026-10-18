from pathlib import Path
import json,hashlib,fitz,subprocess
ROOT=Path(__file__).resolve().parents[3];A=Path(__file__).parent
OUT=ROOT/'dist/application-batch-20261018/Sterling_Implementation_Analyst';OUT.mkdir(parents=True,exist_ok=True)
source=ROOT/'authoring/search_october13/build_packets.py'
prefix=source.read_text().split('qa=[];manifest=[];new_index=0')[0]
prefix=prefix.replace('ROOT = Path(__file__).resolve().parents[2]', 'ROOT = Path('+repr(str(ROOT))+')')
prefix=prefix.replace("SOURCE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('/workspace/shared/ai_job_batch_2026_10_13/parent_content.json')",'SOURCE = Path('+repr(str(A/'content.json'))+')')
prefix=prefix.replace("OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path('/workspace/shared/ai_job_batch_2026_10_13/initial_packets')",'OUT = Path('+repr(str(OUT))+')')
prefix=prefix.replace("QA = Path('/workspace/shared/ai_job_batch_2026_10_13/pdf_qa')",'QA = Path('+repr(str(A/'pages'))+')').replace('13 October 2026','18 October 2026')
ns={'__file__':str(A/'render.py')};exec(compile(prefix,str(source),'exec'),ns)
d=json.loads((A/'content.json').read_text());assert len(d['roles'])==1;r=d['roles'][0];ns['validate'](r)
ns['resume'](OUT/'Daniel_Spurr_resume.pdf',r);ns['cover'](OUT/'Daniel_Spurr_cover_letter.pdf',r)
manifest=[]
for kind in ['resume','cover_letter']:
 p=OUT/f'Daniel_Spurr_{kind}.pdf';temp=A/f'{kind}.compressed.pdf'
 if kind=='resume':
  with fitz.open(p) as doc:doc.subset_fonts();doc.save(temp,garbage=4,deflate=True,use_objstms=1)
  temp.replace(p)
 # Retain original ReportLab cover bytes. Inspect repeated template pages in separate image calls.
 with fitz.open(p) as doc:
  assert len(doc)==1
  text=doc[0].get_text();assert '4374321860' in text and 'Toronto, ON' in text
  for b in doc[0].get_text('blocks'):assert b[0]>=40 and b[2]<=573 and b[3]<760,(kind,b)
  image=A/'pages'/f'{kind}-page-1.png';doc[0].get_pixmap(matrix=fitz.Matrix(1.6,1.6)).save(image)
  (A/'pages'/f'{kind}.txt').write_text(text)
  manifest.append({'uid':r['uid'],'kind':kind,'path':str(p.relative_to(ROOT)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'pageCount':len(doc),'render':str(image.relative_to(ROOT)),'author':'/root','independentReview':'pending'})
editable={'uid':r['uid'],'requisition':r['requisition'],'contact':d['contact'],'resume':{'subtitle':r['subtitle'],'summary':r['summary'],'experience':d['employment'],'projects':[d['projects'][k]for k in r['project_keys']],'education':[d['education'][0 if k=='msc'else 1]for k in r['education_order']],'skills':r['skills']},'letter':{'greeting':r['greeting'],'paragraphs':r['cover_paragraphs'],'closing':r['closing']}}
(OUT/'editable_content.json').write_text(json.dumps(editable,ensure_ascii=False,indent=2)+'\n');(OUT/'cover_letter.txt').write_text('\n\n'.join([r['greeting'],*r['cover_paragraphs'],r['closing'],'Daniel Spurr'])+'\n');(A/'pdf-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps(manifest,indent=2))
