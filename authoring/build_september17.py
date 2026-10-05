"""Render the supplied Newsreader / Libre Franklin resume design, then update data.

Existing tracking identities and archived PDFs are preserved. The batch contains
eight document pairs: five additions and three refreshed vacancy records.
"""
import copy
import csv
import hashlib
import html
import io
import json
from pathlib import Path
import re
import zipfile
from application_guard import validate_application

import fitz
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph

from september17_content import CONTACT, EDUCATION, JOBS, COMMON_NOTES

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
BATCH = DIST / 'batch_2026-09-17'
QA = ROOT / 'authoring' / 'qa_september17'
DATE = '2026-09-17'
ZIP_NAME = 'Daniel_Spurr_Applications_2026-09-17.zip'
M, RIGHT, MAIN = 43.2, 568.8, 138
WIDTH = RIGHT - MAIN
INK, MUTED, TEAL, RULE = '#22251f', '#62665e', '#24505c', '#d9dcd4'

for name, filename in [('Libre', 'LibreFranklin.ttf'), ('LibreBold', 'LibreFranklin-Bold.ttf'),
                       ('News', 'Newsreader.ttf'), ('NewsItalic', 'Newsreader-Italic.ttf')]:
    pdfmetrics.registerFont(TTFont(name, str(DIST / 'assets/fonts' / filename)))
pdfmetrics.registerFontFamily('Libre', normal='Libre', bold='LibreBold', italic='Libre', boldItalic='LibreBold')
pdfmetrics.registerFontFamily('News', normal='News', bold='News', italic='NewsItalic', boldItalic='NewsItalic')
STYLE = {
    'body': ParagraphStyle('body', fontName='Libre', fontSize=10.5, leading=14.1, textColor=INK),
    'summary': ParagraphStyle('summary', fontName='News', fontSize=12.1, leading=15.4, textColor=INK),
    'role': ParagraphStyle('role', fontName='NewsItalic', fontSize=11.25, leading=13.9, textColor=MUTED),
    'head': ParagraphStyle('head', fontName='LibreBold', fontSize=10.6, leading=13.8, textColor=INK),
    'detail': ParagraphStyle('detail', fontName='Libre', fontSize=9.5, leading=12.5, textColor=MUTED),
    'skills': ParagraphStyle('skills', fontName='Libre', fontSize=10.25, leading=13.6, textColor=INK),
    'cover': ParagraphStyle('cover', fontName='Libre', fontSize=11, leading=16.2, textColor=INK),
    'subject': ParagraphStyle('subject', fontName='News', fontSize=15, leading=18, textColor=INK),
}

def esc(s):
    return html.escape(str(s), quote=False)

def text(c, x, y, value, font, size, colour=INK, right=False):
    value = str(value)
    c.setFillColor(colour)
    if right:
        x -= pdfmetrics.stringWidth(value, font, size)
    t = c.beginText(x, y)
    t.setFont(font, size)
    t.setCharSpace(0)
    t.textLine(value)
    c.drawText(t)

def paragraph(c, value, y, x=MAIN, width=WIDTH, style='body', markup=False):
    p = Paragraph(value if markup else esc(value), STYLE[style])
    _, h = p.wrap(width, 1000)
    p.drawOn(c, x, y-h)
    return y-h

def section(c, label, y, ruled=True):
    if ruled:
        c.setStrokeColor(RULE)
        c.setLineWidth(.5)
        c.line(M, y+8, RIGHT, y+8)
    t = c.beginText(M, y-9)
    t.setFont('LibreBold', 7.8)
    t.setCharSpace(.65)
    t.setFillColor(TEAL)
    t.textLine(label.upper())
    t.setCharSpace(0)
    c.drawText(t)

def header(c, subtitle):
    text(c, M, 734, CONTACT['name'], 'News', 33)
    t = c.beginText(M, 712)
    t.setFont('LibreBold', 7.5)
    t.setCharSpace(.55)
    t.setFillColor(TEAL)
    t.textLine(subtitle.upper())
    t.setCharSpace(0)
    c.drawText(t)
    for i, value in enumerate([CONTACT['website'], CONTACT['email'], CONTACT['phone'], CONTACT['location']]):
        text(c, RIGHT, 749-i*12.5, value, 'Libre', 9.1, MUTED, right=True)
    c.linkURL('https://' + CONTACT['website'], (RIGHT-115, 745, RIGHT, 758), relative=0)
    c.linkURL('mailto:' + CONTACT['email'], (RIGHT-150, 732.5, RIGHT, 745), relative=0)
    c.setStrokeColor(INK)
    c.setLineWidth(1.8)
    c.line(M, 693, RIGHT, 693)

def draw_entry(c, item, y):
    date = item.get('date', '')
    date_space = pdfmetrics.stringWidth(date, 'Libre', 8.5) + 14 if date else 0
    top = y
    y = paragraph(c, item['org'], y, width=WIDTH-date_space, style='head')
    if date:
        text(c, RIGHT, top-10, date, 'Libre', 8.5, MUTED, right=True)
    if item.get('role'):
        y = paragraph(c, item['role'], y-1, style='role')
    y -= 3
    for bullet in item.get('bullets', []):
        text(c, MAIN, y-10, '•', 'Libre', 9, TEAL)
        y = paragraph(c, bullet, y, x=MAIN+11, width=WIDTH-11) - 3
    return y

def new_canvas(path, job, kind):
    c = canvas.Canvas(str(path), pagesize=(612, 792), pageCompression=1)
    c.setTitle(f"Daniel Spurr | {job['employer']} | {job['title']} | {kind}")
    c.setAuthor('Daniel Spurr')
    c.setSubject(job['title'])
    return c

def resume(path, job):
    validate_application(job, 'resume')
    r = job['resume']
    c = new_canvas(path, job, 'Resume')
    header(c, r['label'])
    y = 675
    section(c, 'Summary', y, False)
    y = paragraph(c, r['summary'], y, style='summary') - 20
    section(c, 'Experience', y)
    for i, item in enumerate(r['experience']):
        y = draw_entry(c, item, y) - (6 if i < len(r['experience'])-1 else 0)
    y -= 17
    section(c, 'Projects', y)
    for i, item in enumerate(r['projects']):
        y = draw_entry(c, item, y) - (6 if i < len(r['projects'])-1 else 0)
    y -= 17
    section(c, 'Education', y)
    for i, key in enumerate(r['education']):
        item = EDUCATION[key]
        top = y
        date_space = pdfmetrics.stringWidth(item['date'], 'Libre', 8.5) + 14
        y = paragraph(c, item['org'], y, width=WIDTH-date_space, style='head')
        text(c, RIGHT, top-10, item['date'], 'Libre', 8.5, MUTED, right=True)
        y = paragraph(c, item['role'], y-1, style='role')
        y = paragraph(c, item['detail'], y-1, style='detail')
        y -= 6 if i == 0 else 0
    y -= 20
    section(c, 'Skills', y)
    for label, value in r['skills']:
        y = paragraph(c, '<b>'+esc(label)+':</b> '+esc(value), y, style='skills', markup=True) - 3
    if y < 43:
        raise ValueError(f"Resume overflow: {job['id']} bottom={y:.1f}")
    c.showPage()
    c.save()
    return y

def cover_letter(path, job):
    validate_application(job, 'cover_letter')
    c = new_canvas(path, job, 'Cover letter')
    header(c, job['resume']['label'])
    text(c, RIGHT, 669, '17 September 2026', 'Libre', 9, MUTED, right=True)
    section(c, 'Application', 645, False)
    y = paragraph(c, job['title'], 645, style='subject')
    y = paragraph(c, job['employer'], y-5, style='role') - 24
    y = paragraph(c, job['letter']['greeting'], y, style='cover') - 14
    for p in job['letter']['paragraphs']:
        y = paragraph(c, p, y, style='cover') - 14
    y = paragraph(c, job['letter']['closing'], y-2, style='cover') - 6
    y = paragraph(c, CONTACT['name'], y, style='subject')
    if y < 43:
        raise ValueError(f"Letter overflow: {job['id']} bottom={y:.1f}")
    c.showPage()
    c.save()
    return y

def load_data():
    raw = (DIST / 'data.js').read_text()
    return json.loads(raw.split('=', 1)[1].rstrip(';\n'))

def update_record(data, job):
    groups = ['jobs', 'history', 'held', 'completed', 'imports', 'additions']
    prior = None
    for group in groups:
        for row in data.get(group, []):
            if (job.get('existing_uid') and row['uid'] == job['existing_uid']) or row.get('key') == job['key']:
                prior = row
                break
        if prior is not None:
            break
    if prior is None:
        uid = hashlib.sha256((job['employer']+'|'+(job.get('requisition') or job['url'])).encode()).hexdigest()[:20]
        prior = {'uid': uid, 'kind': 'addition', 'cohort': '17 September additions', 'initial_stage': 'Prepared'}
        data.setdefault('additions', []).append(prior)
    elif job.get('existing_uid') and prior['uid'] != job['existing_uid']:
        raise ValueError('Tracking identity mismatch')
    if prior.get('document_version') and prior.get('document_version') != DATE+' | '+job['id']:
        previous = {k: prior.get(k) for k in ['document_version', 'resume_path', 'letter_path', 'notes_path']}
        old = prior.setdefault('previous_documents', [])
        if previous not in old:
            old.append(previous)
    for key in ['key', 'id', 'employer', 'title', 'folder', 'url', 'requisition', 'linkedin_id',
                'location', 'mode', 'pay', 'route', 'lane', 'priority', 'duties', 'requirements',
                'assets', 'gap', 'source_status', 'form_note', 'application_note', 'evidence', 'teer_note']:
        if key in job:
            prior[key] = job[key]
    prior.update({
        'packet': True, 'batch_number': int(job['id']), 'checked': DATE,
        'application_url': job['url'], 'decision': job['priority'], 'deadline': None,
        'employment': 'Regular full-time' if job['employer']=='Co-operators' else 'Full-time; confirm contract terms',
        'source_type': 'Recruiter advert' if job['employer']=='Pareto' else 'Employer careers page or employer-posted advert',
        'resume_path': f"batch_{DATE}/{job['folder']}/Daniel_Spurr_resume.pdf",
        'letter_path': f"batch_{DATE}/{job['folder']}/Daniel_Spurr_cover_letter.pdf",
        'notes_path': f"batch_{DATE}/{job['folder']}/PRIVATE_PREPARATION_NOTES.md",
        'packet_zip_path': f"batch_{DATE}/{job['folder']}/Daniel_Spurr_application_pair.zip",
        'document_version': DATE+' | '+job['id'],
        'next_action': job['application_note'],
    })
    prior.setdefault('batch_tags', [])
    if DATE not in prior['batch_tags']:
        prior['batch_tags'].append(DATE)
    return prior

def notes(job):
    pieces = [f"# {job['employer']} | {job['title']}",
              '\nPRIVATE PREPARATION NOTES - do not upload this file to the employer.',
              f"\nChecked: {DATE}\nPosting: {job['url']}\nReference: {job.get('requisition') or job.get('linkedin_id') or 'Not stated'}",
              '\n## Before applying\n'+job['application_note'],
              '\n## Fit and conditions\n'+job['gap'],
              '\n## Pay and location\n'+job['pay']+'\n'+job['location']+' | '+job['mode'],
              '\n## TEER assessment\n'+job['teer_note'],
              '\n## Application route\n'+job['source_status']+'\n'+job['form_note'],
              '\n## Evidence to prepare for interview\n'+job['evidence'],
              '\n## Terminology used\n'+', '.join(job['keywords']),
              '\n## Factual limits\n'+'\n'.join('- '+note for note in COMMON_NOTES)]
    return '\n'.join(pieces)+'\n'

def main():
    BATCH.mkdir(exist_ok=True)
    QA.mkdir(exist_ok=True)
    data = load_data()
    initial_records = {j['uid']: copy.deepcopy({k:j.get(k) for k in ['initial_stage','initial_record']})
                       for group in ['jobs','history','held','completed','imports'] for j in data.get(group,[])}
    rows, report = [], []
    banned = ['attention to detail', 'strong communicator', 'transferable skills', 'I would welcome the opportunity',
              'passion for', 'thrive in', 'uniquely positioned', 'proven track record', 'fast-paced environment',
              'what drew me to', 'what excites me about', 'leverage my skills', 'I am confident that', '—']
    for order, job in enumerate(JOBS, 1):
        folder = BATCH / job['folder']
        folder.mkdir(exist_ok=True)
        for chunk in [job['resume'], job['letter']]:
            copy_text = json.dumps(chunk, ensure_ascii=False).lower()
            found = [p for p in banned if p.lower() in copy_text]
            if found:
                raise ValueError((job['id'], 'Banned phrasing', found))
        bottoms = {'resume': resume(folder/'Daniel_Spurr_resume.pdf', job),
                   'cover_letter': cover_letter(folder/'Daniel_Spurr_cover_letter.pdf', job)}
        (folder/'PRIVATE_PREPARATION_NOTES.md').write_text(notes(job))
        (folder/'editable_content.json').write_text(json.dumps({'contact':CONTACT, 'education':EDUCATION,
            'resume':job['resume'], 'cover_letter':job['letter']}, ensure_ascii=False, indent=2)+'\n')
        with zipfile.ZipFile(folder/'Daniel_Spurr_application_pair.zip', 'w', zipfile.ZIP_DEFLATED) as z:
            for name in ['Daniel_Spurr_resume.pdf','Daniel_Spurr_cover_letter.pdf']:
                z.write(folder/name, name)
        combined_text = ''
        for kind, filename in [('resume','Daniel_Spurr_resume.pdf'),('cover_letter','Daniel_Spurr_cover_letter.pdf')]:
            doc = fitz.open(folder/filename)
            if len(doc) != 1:
                raise ValueError((job['id'], kind, 'Not one page'))
            extracted = doc[0].get_text(sort=False)
            if CONTACT['name'] not in extracted or CONTACT['email'] not in extracted or CONTACT['phone'] not in extracted:
                raise ValueError((job['id'], kind, 'Missing contact information'))
            if '\ufffd' in extracted:
                raise ValueError((job['id'], kind, 'Unreadable glyph'))
            if kind=='resume':
                headings = ['SUMMARY','EXPERIENCE','PROJECTS','EDUCATION','SKILLS']
                offsets = [extracted.find(h) for h in headings]
                if min(offsets)<0 or offsets!=sorted(offsets):
                    raise ValueError((job['id'], 'Reading order'))
            for block in doc[0].get_text('dict')['blocks']:
                for line in block.get('lines',[]):
                    for span in line['spans']:
                        x0,y0,x1,y1=span['bbox']
                        if x0<35 or x1>577 or y0<27 or y1>760:
                            raise ValueError((job['id'],kind,'Page bounds',span['text'],span['bbox']))
            (QA/f"{job['id']}_{kind}.txt").write_text(extracted)
            doc[0].get_pixmap(matrix=fitz.Matrix(1.6,1.6)).save(QA/f"{job['id']}_{kind}.png")
            combined_text += extracted+'\n'
            doc.close()
        words = len(' '.join(job['letter']['paragraphs']).split())
        normalized_text = ' '.join(combined_text.lower().split())
        missing_keywords = [word for word in job['keywords'] if word.lower() not in normalized_text]
        if words > 200 or words < 100 or missing_keywords:
            raise ValueError((job['id'], 'Copy check', words, missing_keywords))
        row = update_record(data, job)
        row['latest_batch_order'] = order
        rows.append(row)
        report.append({'id':job['id'],'employer':job['employer'],'cover_words':words,
                       'bottoms':bottoms,'pdf_pages':2,'keyword_checks':'passed'})
    current = [j for group in ['jobs','history','held','completed','imports','additions'] for j in data.get(group,[])]
    if len({j['uid'] for j in current}) != len(current):
        raise ValueError('Duplicate tracking identities')
    by_uid = {j['uid']:j for j in current}
    for uid, original in initial_records.items():
        if {k:by_uid[uid].get(k) for k in original} != original:
            raise ValueError('Changed existing application status: '+uid)
    data['meta'].update({'last_updated':DATE,'latest_batch_uids':[j['uid'] for j in rows],
                         'latest_batch_count':8,'latest_batch_new':5,'latest_batch_refreshed':3,
                         'pair_count':len([j for j in current if j.get('batch_number') and j.get('packet')])})
    (DIST/'data.js').write_text('window.CAREER_DATA='+json.dumps(data,ensure_ascii=False,separators=(',',':'))+';\n')
    (ROOT/'authoring/september17_jobs.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
    fields=['id','employer','title','location','mode','pay','url','requisition','source_status','checked','teer_note','resume_path','letter_path']
    output=io.StringIO();writer=csv.DictWriter(output,fieldnames=fields,extrasaction='ignore');writer.writeheader();writer.writerows(rows)
    (BATCH/'MANIFEST.csv').write_text('\ufeff'+output.getvalue())
    manifest=['# Applications prepared 17 September 2026','',
      'Eight tailored resume and cover-letter pairs: five added roles and three refreshed records.',
      'All PDFs are one page. The resume design uses the supplied Newsreader and Libre Franklin template fonts.',
      'Folders retain the dashboard numbers. Owner 041, Shirley Parsons 042 and Okta 125 already existed; their tracking records were preserved.',
      '', '| Folder | Employer | Role | Change |', '|---|---|---|---|']
    for j in JOBS:
        manifest.append(f"| {j['id']} | {j['employer']} | {j['title']} | {'Refreshed' if j.get('existing_uid') else 'Added'} |")
    manifest += ['', 'Upload only the resume and cover-letter PDFs to the employer. Private preparation notes explain pay, degree, work-authorisation and TEER questions.',
      'Three adverts start at $60,000 or more in base pay; the other roles need salary confirmation. No FIFO role met the previous search checks.',
      'Existing job checks retain their earlier dates. These eight were checked on 17 September. Nothing has been submitted.',
      'The dashboard stores application ticks in the current browser. Use its backup controls to move tracking records between devices.',
      '', 'Contact details follow the supplied template. Check that danielspurr60@gmail.com is monitored before submitting.']
    (BATCH/'README.md').write_text('\n'.join(manifest)+'\n')
    with zipfile.ZipFile(DIST/ZIP_NAME,'w',zipfile.ZIP_DEFLATED) as z:
        for p in sorted(BATCH.rglob('*')):
            if p.is_file():
                z.write(p, p.relative_to(BATCH))
    (ROOT/'authoring/september17_qa.json').write_text(json.dumps({'documents':report,
        'pairs':8,'new_records':5,'refreshed_records':3,'all_numbered_pairs':data['meta']['pair_count'],
        'old_tracking_records_preserved':len(initial_records)},indent=2)+'\n')
    print(json.dumps({'pairs':8,'new_records':5,'refreshed_records':3,'all_numbered_pairs':data['meta']['pair_count'],
                      'zip':str(DIST/ZIP_NAME),'documents':report},indent=2))

if __name__ == '__main__':
    main()
