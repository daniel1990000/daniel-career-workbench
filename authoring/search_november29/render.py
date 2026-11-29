"""Render individually authored, parent-reviewed content with the retained v15 design."""
from pathlib import Path
import json, re, hashlib, subprocess, sys
import fitz
from reportlab import rl_config
rl_config.invariant=True

ROOT=Path(__file__).resolve().parents[2]
A=Path(__file__).parent
OUT=ROOT/'dist/search-november29'
QA=ROOT/'work/search-november29/pdf-pages'
OUT.mkdir(parents=True,exist_ok=True);QA.mkdir(parents=True,exist_ok=True)
content_source=Path(sys.argv[sys.argv.index('--source')+1])if '--source'in sys.argv else A/'content.json'
manifest_path=Path(sys.argv[sys.argv.index('--manifest')+1])if '--manifest'in sys.argv else A/'pdf-manifest.json'
content=json.loads(content_source.read_text())
template=ROOT/'authoring/search_october13/build_packets.py'
prefix=template.read_text().split('qa=[];manifest=[];new_index=0')[0]
prefix=prefix.replace("SOURCE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('/workspace/shared/ai_job_batch_2026_10_13/parent_content.json')",'SOURCE = Path('+repr(str(content_source))+')')
prefix=prefix.replace("OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path('/workspace/shared/ai_job_batch_2026_10_13/initial_packets')",'OUT = Path('+repr(str(OUT))+')')
prefix=prefix.replace("QA = Path('/workspace/shared/ai_job_batch_2026_10_13/pdf_qa')",'QA = Path('+repr(str(QA))+')').replace('13 October 2026','29 November 2026')
prefix=prefix.replace("paragraph(c,'Daniel Spurr',y-4","paragraph(c,role.get('signature','Daniel'),y-4")
ns={'__file__':str(A/'renderer.py')};exec(compile(prefix,str(template),'exec'),ns)

def resume(path,role):
    c=ns['new_canvas'](path,role,'Resume');ns['header'](c,role['subtitle']);y=676
    ns['section'](c,'Profile',y,False);y=ns['paragraph'](c,role['summary'],y,style='summary')-16
    for key in role.get('section_order',['projects','experience','education','skills']):
        label=role.get('projects_label','Selected Research') if key=='projects' else key.title()
        ns['section'](c,label,y)
        if key in ('experience','projects'):
            for i,item in enumerate(role[key]):
                y=ns['entry'](c,item,y)-(5 if i<len(role[key])-1 else 0)
        elif key=='education':
            for i,d in enumerate(role['education']):
                top=y;reserve=ns['pdfmetrics'].stringWidth(d['date'],'Libre',8.5)+12
                y=ns['paragraph'](c,d['org'],y,width=ns['WIDTH']-reserve,style='head')
                ns['text'](c,ns['RIGHT'],top-10,d['date'],'Libre',8.5,ns['MUTED'],right=True)
                y=ns['paragraph'](c,d['degree']+' | '+d['grade'],y-1,style='role')
                if d.get('detail'):y=ns['paragraph'](c,d['detail'],y-2,style='detail')
                y-=4 if i==0 else 0
        elif key=='skills':
            for label,value in role['skills']:
                y=ns['paragraph'](c,'<b>'+ns['esc'](label)+':</b> '+ns['esc'](value),y,style='skills',markup=True)-3
        else:raise ValueError('Unknown section '+key)
        y-=15
    if y+15<40:raise ValueError(f"Resume overflow {role['id']}: {y+15:.1f}")
    c.showPage();c.save()
    return y+15

only=sys.argv[sys.argv.index('--only')+1] if '--only' in sys.argv else None
manifest=json.loads(manifest_path.read_text()) if only and manifest_path.exists() else []
if only:manifest=[r for r in manifest if r['id']!=only]
exclude=r'\b(Tesco|KFC|Cineplex|XOYO|Wetherspoons|Superdrug|Tim Hortons|Wendy.s|Brands Hatch|retail experience|customer.service background|stock replenishment|till handling)\b'
for role in content['roles']:
    if only and role['id']!=only:continue
    folder=OUT/role['id'];folder.mkdir(exist_ok=True)
    prose=json.dumps({k:role[k] for k in ['summary','experience','projects','education','skills','cover_paragraphs']},ensure_ascii=False)
    # A target brand in the exact vacancy title is not past employment evidence.
    assert not re.search(exclude,prose.replace(role['title'],''),re.I),role['id']
    assert '\u2014' not in prose,role['id']
    bottom=resume(folder/'Daniel_Spurr_resume.pdf',role)
    if not role.get('no_cover'):ns['cover'](folder/'Daniel_Spurr_cover_letter.pdf',role)
    editable={k:role[k] for k in role if k not in ['private_notes','requirements_map']}
    editable['contact']=content['contact']
    (folder/'editable_content.json').write_text(json.dumps(editable,ensure_ascii=False,indent=2)+'\n')
    if not role.get('no_cover'):(folder/'cover_letter.txt').write_text('\n\n'.join([role['greeting'],*role['cover_paragraphs'],role['closing'],role.get('signature','Daniel')])+'\n')
    notes=role.get('private_notes','')
    if isinstance(notes,list):notes='\n'.join(notes)
    (folder/'preparation_notes.txt').write_text(notes+'\n\nThis new document version has not been submitted. Preserve any existing application and do not repeat it. Resolve the recorded requirements and current employer form before a new application.\n')
    for kind in (['resume'] if role.get('no_cover') else ['resume','cover_letter']):
        p=folder/f'Daniel_Spurr_{kind}.pdf'
        with fitz.open(p) as d:
            original='\n'.join(page.get_text() for page in d);d.subset_fonts();tmp=QA/(role['id']+'-'+p.name)
            d.save(tmp,garbage=4,deflate=True,use_objstms=1,no_new_id=True)
        tmp.replace(p)
        with fitz.open(p) as d:
            text='\n'.join(page.get_text() for page in d)
            assert len(d)==1 and text==original,(role['id'],kind,len(d))
            assert 'Toronto, ON' in text and content['contact']['email'] in text
            checked_text=re.sub(r'\s+',' ',text).replace(role['title'],'')
            assert not re.search(exclude,checked_text,re.I) and '\ufffd' not in text
            for page in d:
                for b in page.get_text('blocks'):assert b[0]>=40 and b[2]<=573 and b[3]<760,(role['id'],kind,b)
            png=QA/f"{role['id']}-{kind}-page-1.png"
            d[0].get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(png)
            (QA/f"{role['id']}-{kind}.txt").write_text(text)
            manifest.append({'id':role['id'],'uid':role['uid'],'requisition':role.get('requisition'),'employer':role['employer'],'title':role['title'],'kind':kind,'path':str(p.relative_to(ROOT)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'pageCount':len(d),'render':str(png.relative_to(ROOT)),'author':role.get('author','/root'),'parentEditor':'/root','independentReview':'pending','bottom':bottom})
for role in content['roles']:
    if only and role['id']!=only:continue
    if role['id']!='O22-CKO':continue
    folder=OUT/role['id'];p=folder/'Daniel_Spurr_cover_letter_and_resume.pdf'
    with fitz.open() as combined:
        for kind in ['cover_letter','resume']:
            with fitz.open(folder/f'Daniel_Spurr_{kind}.pdf') as d:combined.insert_pdf(d)
        combined.set_metadata({'title':'Daniel Spurr | College of Kinesiologists of Ontario | Practice Coordinator','author':'Daniel Spurr'})
        combined.save(p,garbage=4,deflate=True,no_new_id=True)
    renders=[]
    with fitz.open(p) as d:
        for i,page in enumerate(d,1):
            png=QA/f"{role['id']}-combined-page-{i}.png";page.get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(png);renders.append(str(png.relative_to(ROOT)))
    manifest.append({'id':role['id'],'uid':role['uid'],'employer':role['employer'],'title':role['title'],'kind':'combined','path':str(p.relative_to(ROOT)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size,'pageCount':2,'renders':renders,'author':role['author'],'parentEditor':'/root','independentReview':'pending'})
manifest_path.write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps({'pairs':len(content['roles']),'pdfs':len(manifest),'bytes':sum(x['bytes'] for x in manifest)}))
