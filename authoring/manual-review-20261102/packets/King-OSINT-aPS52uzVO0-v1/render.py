from pathlib import Path
import hashlib
import json
import fitz
from reportlab import rl_config

rl_config.invariant = True
HERE = Path(__file__).parent
ROOT = Path('/workspace/daniel-career-workbench')
source = ROOT / 'authoring/search_october13/build_packets.py'
prefix = source.read_text().split('qa=[];manifest=[];new_index=0')[0]
prefix = prefix.replace("SOURCE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('/workspace/shared/ai_job_batch_2026_10_13/parent_content.json')", 'SOURCE = Path(' + repr(str(HERE / 'editable_content.json')) + ')')
prefix = prefix.replace("OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path('/workspace/shared/ai_job_batch_2026_10_13/initial_packets')", 'OUT = Path(' + repr(str(HERE)) + ')')
prefix = prefix.replace("QA = Path('/workspace/shared/ai_job_batch_2026_10_13/pdf_qa')", 'QA = Path(' + repr(str(HERE / 'qa')) + ')')
ns = {'__file__': str(source)}
exec(compile(prefix, str(source), 'exec'), ns)
role = ns['CONTENT']['roles'][0]
c = ns['new_canvas'](HERE / 'Daniel_Spurr_resume.pdf', role, 'Resume')
ns['header'](c, role['subtitle'])
y = 676
ns['section'](c, 'Profile', y, False)
y = ns['paragraph'](c, role['summary'], y, style='summary') - 16
for key in role['section_order']:
    ns['section'](c, role['projects_label'] if key == 'projects' else key.title(), y)
    if key in ['projects', 'experience']:
        for i, item in enumerate(role[key]):
            y = ns['entry'](c, item, y) - (5 if i < len(role[key]) - 1 else 0)
    elif key == 'education':
        for i, item in enumerate(role[key]):
            top = y
            reserve = ns['pdfmetrics'].stringWidth(item['date'], 'Libre', 8.5) + 12
            y = ns['paragraph'](c, item['org'], y, width=ns['WIDTH'] - reserve, style='head')
            ns['text'](c, ns['RIGHT'], top - 10, item['date'], 'Libre', 8.5, ns['MUTED'], right=True)
            y = ns['paragraph'](c, item['degree'] + ' | ' + item['grade'], y - 1, style='role')
            y -= 4 if i == 0 else 0
    elif key == 'skills':
        for label, value in role[key]:
            y = ns['paragraph'](c, '<b>' + ns['esc'](label) + ':</b> ' + ns['esc'](value), y, style='skills', markup=True) - 3
    y -= 15
assert y + 15 > 40, y
c.showPage()
c.save()
c = ns['new_canvas'](HERE / 'Daniel_Spurr_cover_letter.pdf', role, 'Cover letter')
ns['header'](c, role['subtitle'])
ns['text'](c, ns['RIGHT'], 669, '2 November 2026', 'Libre', 9, ns['MUTED'], right=True)
ns['section'](c, 'Application', 646, False)
y = ns['paragraph'](c, role['title'], 646, style='subject')
y = ns['paragraph'](c, role['employer'], y - 5, style='detail') - 24
for paragraph in (HERE / 'cover_letter.txt').read_text().strip().split('\n\n'):
    for line in paragraph.split('\n'):
        y = ns['paragraph'](c, line, y, style='cover')
    y -= 13
assert y > 43, y
c.showPage()
c.save()
manifest = []
for kind in ['resume', 'cover_letter']:
    path = HERE / f'Daniel_Spurr_{kind}.pdf'
    with fitz.open(path) as document:
        original = ''.join(page.get_text() for page in document)
        document.subset_fonts()
        tmp = HERE / 'qa' / path.name
        document.save(tmp, garbage=4, deflate=True, no_new_id=True)
    tmp.replace(path)
    with fitz.open(path) as document:
        assert len(document) == 1
        text = ''.join(page.get_text() for page in document)
        assert text == original
        (HERE / 'qa' / f'{kind}.txt').write_text(text)
        for n, page in enumerate(document, 1):
            page.get_pixmap(matrix=fitz.Matrix(1.5, 1.5)).save(HERE / 'qa' / f'{kind}-page-{n}.png')
        manifest.append({'kind': kind, 'path': str(path), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'pages': len(document), 'author': '/root', 'independentReview': 'pending'})
(HERE / 'pdf-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print(json.dumps(manifest, indent=2))
