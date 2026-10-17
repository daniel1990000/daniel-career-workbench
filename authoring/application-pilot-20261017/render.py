"""One exact pilot, using only the retained drawing functions and checked content."""
from pathlib import Path
import hashlib, json, re, sys
import fitz

ROOT = Path(__file__).resolve().parents[2]
A = Path(__file__).parent
OUT = ROOT / 'dist/application-pilot-20261017/Dentsu_R1131685'
QA = ROOT / 'work/application-pilot-20261017/pdf-pages'
OUT.mkdir(parents=True, exist_ok=True)
QA.mkdir(parents=True, exist_ok=True)
source = ROOT / 'authoring/search_october13/build_packets.py'
prefix = source.read_text().split('qa=[];manifest=[];new_index=0')[0]
prefix = prefix.replace("SOURCE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('/workspace/shared/ai_job_batch_2026_10_13/parent_content.json')", 'SOURCE = Path(' + repr(str(A / 'content.json')) + ')')
prefix = prefix.replace("OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path('/workspace/shared/ai_job_batch_2026_10_13/initial_packets')", 'OUT = Path(' + repr(str(OUT)) + ')')
prefix = prefix.replace("QA = Path('/workspace/shared/ai_job_batch_2026_10_13/pdf_qa')", 'QA = Path(' + repr(str(QA)) + ')')
prefix = prefix.replace('13 October 2026', '17 October 2026')
ns = {'__file__': str(A / 'renderer.py')}
exec(compile(prefix, str(source), 'exec'), ns)
content = json.loads((A / 'content.json').read_text())
role = content['roles'][0]
excluded = ns['validate'](role)
bottom = ns['resume'](OUT / 'Daniel_Spurr_resume.pdf', role)
if '--resume-only' not in sys.argv:
    ns['cover'](OUT / 'Daniel_Spurr_cover_letter.pdf', role)
manifest = []
for kind in ['resume', 'cover_letter']:
    p = OUT / f'Daniel_Spurr_{kind}.pdf'
    if '--resume-only' in sys.argv and kind == 'cover_letter':
        continue
    with fitz.open(p) as d:
        before = '\n'.join(page.get_text() for page in d)
        d.subset_fonts()
        compact = QA / p.name
        d.save(compact, garbage=4, deflate=True, use_objstms=1)
    compact.replace(p)
    with fitz.open(p) as d:
        assert len(d) == 1
        text = d[0].get_text()
        assert text == before and not re.search(excluded, text, re.I)
        assert 'Toronto, ON' in text and content['contact']['email'] in text
        assert '\ufffd' not in text
        d[0].get_pixmap(matrix=fitz.Matrix(2, 2)).save(QA / f'{kind}-page-1.png')
        (QA / f'{kind}.txt').write_text(text)
        manifest.append({'kind':kind,'path':str(p.relative_to(ROOT)), 'sha256':hashlib.sha256(p.read_bytes()).hexdigest(), 'bytes':p.stat().st_size,'pageCount':len(d),'fonts':sorted(set(x[3] for x in d[0].get_fonts()))})
editable = {'uid':role['uid'],'requisition':role['requisition'],'instruction_version':content['instruction_version'],'contact':content['contact'],'resume':{'subtitle':role['subtitle'],'summary':role['summary'],'experience':content['employment'],'projects':[content['projects'][k] for k in role['project_keys']],'education':[content['education'][0 if k == 'msc' else 1] for k in role['education_order']],'skills':role['skills']},'letter':{'greeting':role['greeting'],'paragraphs':role['cover_paragraphs'],'closing':role['closing']}}
(OUT / 'editable_content.json').write_text(json.dumps(editable, indent=2, ensure_ascii=False) + '\n')
(OUT / 'cover_letter.txt').write_text('\n\n'.join([role['greeting'],*role['cover_paragraphs'],role['closing'],'Daniel Spurr']) + '\n')
result = {'uid':role['uid'],'files':manifest,'resumeBottomPt':bottom,'coverBodyWords':len(' '.join(role['cover_paragraphs']).split()),'author':'/root','independentReview':'pending'}
(A / 'automated-render.json').write_text(json.dumps(result, indent=2) + '\n')
print(json.dumps(result, indent=2))
