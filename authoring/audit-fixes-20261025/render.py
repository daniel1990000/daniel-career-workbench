"""Render individually authored, parent-reviewed content with the retained v15 design."""
from pathlib import Path
import json, re, hashlib, subprocess, sys
import fitz
from reportlab import rl_config
rl_config.invariant=True

ROOT=Path(__file__).resolve().parents[2]
A=Path(__file__).parent
OUT=ROOT/'dist/audit-fixes-october25'
QA=ROOT/'work/audit-fixes-20261025/pdf-pages'
OUT.mkdir(parents=True,exist_ok=True);QA.mkdir(parents=True,exist_ok=True)
content=json.loads((A/'public-resume-content.json').read_text())
template=ROOT/'authoring/search_october13/build_packets.py'
prefix=template.read_text().split('qa=[];manifest=[];new_index=0')[0]
prefix=prefix.replace("SOURCE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('/workspace/shared/ai_job_batch_2026_10_13/parent_content.json')",'SOURCE = Path('+repr(str(A/'public-resume-content.json'))+')')
prefix=prefix.replace("OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path('/workspace/shared/ai_job_batch_2026_10_13/initial_packets')",'OUT = Path('+repr(str(OUT))+')')
prefix=prefix.replace("QA = Path('/workspace/shared/ai_job_batch_2026_10_13/pdf_qa')",'QA = Path('+repr(str(QA))+')').replace('13 October 2026','24 October 2026')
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


role=content['roles'][0]
p=OUT/'Daniel_Spurr_resume.pdf'
bottom=resume(p,role)
with fitz.open(p) as doc:
 text='\n'.join(x.get_text() for x in doc)
 assert len(doc)==1
 doc[0].get_pixmap(matrix=fitz.Matrix(1.5,1.5)).save(QA/'public-resume.png')
 (QA/'public-resume.txt').write_text(text)
manifest={'path':str(p.relative_to(ROOT)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'pages':1,'bottom':bottom,'review':'pending','candidateProfile':'2026-10-19.1'}
(A/'public-resume-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps(manifest))
