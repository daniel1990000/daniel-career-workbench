"""Render current parent-approved content in the retained Newsreader/Libre Franklin design.

This module never imports a historical application's candidate text. All content
comes from the supplied corrected parent_content.json. It does not submit jobs.
"""
from pathlib import Path
import csv, hashlib, html, json, re, sys, zipfile
import fitz
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph

ROOT = Path(__file__).resolve().parents[2]
DIST = ROOT / 'dist'
SOURCE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('/workspace/shared/ai_job_batch_2026_10_13/parent_content.json')
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path('/workspace/shared/ai_job_batch_2026_10_13/initial_packets')
QA = Path('/workspace/shared/ai_job_batch_2026_10_13/pdf_qa')
OUT.mkdir(parents=True, exist_ok=True)
QA.mkdir(parents=True, exist_ok=True)
CONTENT = json.loads(SOURCE.read_text())
CONTACT = CONTENT['contact']
M, RIGHT, MAIN = 43.2, 568.8, 132
WIDTH = RIGHT - MAIN
INK, MUTED, TEAL, RULE = '#1a1a18', '#56544e', '#24505c', '#dcd9d1'
for name, filename in [('Libre','LibreFranklin.ttf'),('LibreBold','LibreFranklin-Bold.ttf'),('News','Newsreader.ttf'),('NewsItalic','Newsreader-Italic.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(DIST/'assets/fonts'/filename)))
pdfmetrics.registerFontFamily('Libre',normal='Libre',bold='LibreBold',italic='Libre',boldItalic='LibreBold')
STYLE = {
    'body': ParagraphStyle('body',fontName='Libre',fontSize=10.5,leading=13.7,textColor=INK),
    'summary': ParagraphStyle('summary',fontName='News',fontSize=11.9,leading=15.0,textColor=INK),
    'role': ParagraphStyle('role',fontName='NewsItalic',fontSize=11,leading=13.6,textColor=MUTED),
    'head': ParagraphStyle('head',fontName='LibreBold',fontSize=10.6,leading=13.6,textColor=INK),
    'detail': ParagraphStyle('detail',fontName='Libre',fontSize=10.5,leading=13.6,textColor=MUTED),
    'skills': ParagraphStyle('skills',fontName='Libre',fontSize=10.5,leading=13.7,textColor=INK),
    'cover': ParagraphStyle('cover',fontName='Libre',fontSize=11,leading=16.2,textColor=INK),
    'subject': ParagraphStyle('subject',fontName='News',fontSize=15,leading=18,textColor=INK),
}
def esc(s): return html.escape(str(s),quote=False)
def text(c,x,y,value,font,size,colour=INK,right=False):
    c.setFillColor(colour)
    if right: x -= pdfmetrics.stringWidth(str(value),font,size)
    t=c.beginText(x,y);t.setFont(font,size);t.setCharSpace(0);t.textLine(str(value));c.drawText(t)
def paragraph(c,value,y,x=MAIN,width=WIDTH,style='body',markup=False):
    content=value if markup else esc(value)
    for url in ['sciencedaniel.ca/play','sahelfutures.org']:
        content=content.replace(url,'<link href="https://'+url+'" color="'+TEAL+'">'+url+'</link>')
    p=Paragraph(content,STYLE[style]);_,h=p.wrap(width,1000);p.drawOn(c,x,y-h);return y-h
def section(c,label,y,ruled=True):
    if ruled:c.setStrokeColor(RULE);c.setLineWidth(.5);c.line(M,y+7,RIGHT,y+7)
    t=c.beginText(M,y-9);t.setFont('LibreBold',7.8);t.setCharSpace(.65);t.setFillColor(TEAL);t.textLine(label.upper());t.setCharSpace(0);c.drawText(t)
def header(c,subtitle):
    text(c,M,734,CONTACT['name'],'News',33)
    t=c.beginText(M,712);t.setFont('LibreBold',7.4);t.setCharSpace(.5);t.setFillColor(TEAL);t.textLine(subtitle.upper());t.setCharSpace(0);c.drawText(t)
    for i,v in enumerate([CONTACT['website'],CONTACT['email'],CONTACT['phone'],CONTACT['location']]):text(c,RIGHT,749-i*12.5,v,'Libre',9.1,MUTED,right=True)
    c.linkURL('https://'+CONTACT['website'],(RIGHT-115,745,RIGHT,758),relative=0)
    c.linkURL('mailto:'+CONTACT['email'],(RIGHT-150,732.5,RIGHT,745),relative=0)
    c.setStrokeColor(INK);c.setLineWidth(1.8);c.line(M,693,RIGHT,693)
def entry(c,item,y):
    date=item.get('date','');reserve=pdfmetrics.stringWidth(date,'Libre',8.5)+12 if date else 0;top=y
    y=paragraph(c,item['org'],y,width=WIDTH-reserve,style='head')
    if date:text(c,RIGHT,top-10,date,'Libre',8.5,MUTED,right=True)
    if item.get('role'):y=paragraph(c,item['role'],y-1,style='role')
    y-=3
    for b in item.get('bullets',[]):
        text(c,MAIN,y-10,'•','Libre',9,TEAL);y=paragraph(c,b,y,x=MAIN+11,width=WIDTH-11)-2.5
    return y
def new_canvas(path,role,kind):
    c=canvas.Canvas(str(path),pagesize=(612,792),pageCompression=1);c.setTitle(f"Daniel Spurr | {role['employer']} | {role['title']} | {kind}");c.setAuthor('Daniel Spurr');c.setSubject(role['title']);return c
def resume(path,role):
    c=new_canvas(path,role,'Resume');header(c,role['subtitle']);y=676;section(c,'Summary',y,False);y=paragraph(c,role['summary'],y,style='summary')-16
    section(c,'Experience',y)
    for i,item in enumerate(CONTENT['employment']):y=entry(c,item,y)-(5 if i<len(CONTENT['employment'])-1 else 0)
    y-=15;section(c,'Projects',y)
    for i,key in enumerate(role['project_keys']):y=entry(c,CONTENT['projects'][key],y)-(5 if i<len(role['project_keys'])-1 else 0)
    if role.get('research_entries'):
        y-=15;section(c,'Research',y)
        for item in role['research_entries']:y=entry(c,item,y)-4
    y-=15;section(c,'Education',y)
    ed={'msc':CONTENT['education'][0],'ba':CONTENT['education'][1]}
    for i,key in enumerate(role['education_order']):
        d=ed[key];top=y;reserve=pdfmetrics.stringWidth(d['date'],'Libre',8.5)+12;y=paragraph(c,d['org'],y,width=WIDTH-reserve,style='head');text(c,RIGHT,top-10,d['date'],'Libre',8.5,MUTED,right=True)
        y=paragraph(c,d['degree']+' | '+d['grade'],y-1,style='role')
        if d.get('detail'):y=paragraph(c,d['detail'],y-2,style='detail')
        y-=4 if i==0 else 0
    y-=16;section(c,'Skills',y)
    for label,v in role['skills']:y=paragraph(c,'<b>'+esc(label)+':</b> '+esc(v),y,style='skills',markup=True)-3
    if y<40:raise ValueError(f"Resume overflow: {role['employer']}, bottom {y:.1f}")
    c.showPage();c.save();return y
def cover(path,role):
    c=new_canvas(path,role,'Cover letter');header(c,role['subtitle']);text(c,RIGHT,669,'13 October 2026','Libre',9,MUTED,right=True);section(c,'Application',646,False)
    y=paragraph(c,role['title'],646,style='subject');y=paragraph(c,role['employer'],y-5,style='detail')-24
    y=paragraph(c,role['greeting'],y,style='cover')-13
    for p in role['cover_paragraphs']:y=paragraph(c,p,y,style='cover')-13
    y=paragraph(c,role['closing'],y-2,style='cover');y=paragraph(c,'Daniel Spurr',y-4,style='cover')
    if y<43:raise ValueError('Cover overflow')
    c.showPage();c.save();return y
def validate(role):
    prose=json.dumps({k:v for k,v in role.items() if k!='private_notes'},ensure_ascii=False)+json.dumps(CONTENT['employment'])+json.dumps([CONTENT['projects'][k] for k in role['project_keys']])
    excluded=r'\b(Tesco|KFC|Cineplex|XOYO|Wetherspoons|Superdrug|Tim Hortons|Wendy.s|Brands Hatch|retail experience|customer.service background|stock replenishment|till handling)\b'
    assert not re.search(excluded,prose,re.I)
    assert '\u2014' not in prose
    assert CONTENT['employment'][0]['org']=='DataAnnotation' and CONTENT['employment'][0]['date']=='March 2026 - present'
    assert CONTENT['employment'][1]['org']=='Outlier.AI' and CONTENT['employment'][1]['date']=='November 2024 - September 2026'
    return excluded
qa=[];manifest=[];new_index=0
for i,role in enumerate(CONTENT['roles'],1):
    # Explicit parent-authorized packet refresh preserves Mappedin's identity.
    existing=role['employer']=='Mappedin' and role['requisition']=='54692'
    if not existing:new_index+=1
    rid='O05-001' if existing else role.get('id',f'O13-{new_index:03}')
    folder=OUT/rid;folder.mkdir(exist_ok=True);excluded=validate(role)
    bottom=resume(folder/'Daniel_Spurr_resume.pdf',role);cover(folder/'Daniel_Spurr_cover_letter.pdf',role)
    editable={'id':rid,'employer':role['employer'],'title':role['title'],'instruction_version':CONTENT['instruction_version'],'resume':{'subtitle':role['subtitle'],'summary':role['summary'],'experience':CONTENT['employment'],'projects':[CONTENT['projects'][k]for k in role['project_keys']],'education':[CONTENT['education'][0 if k=='msc'else 1]for k in role['education_order']],'skills':role['skills']},'letter':{'greeting':role['greeting'],'paragraphs':role['cover_paragraphs'],'closing':role['closing']}}
    (folder/'editable_content.json').write_text(json.dumps(editable,indent=2,ensure_ascii=False))
    (folder/'cover_letter.txt').write_text('\n\n'.join([role['greeting'],*role['cover_paragraphs'],role['closing'],'Daniel Spurr'])+'\n')
    for kind in ['resume','cover_letter']:
        f=folder/f'Daniel_Spurr_{kind}.pdf';doc=fitz.open(f);assert len(doc)==1,(rid,kind,len(doc));txt=doc[0].get_text();assert 'Toronto, ON' in txt and CONTACT['email'] in txt;assert not re.search(excluded,txt,re.I);assert '\ufffd'not in txt
        if kind=='resume':assert 'DataAnnotation'in txt and 'March 2026 - present'in txt and 'November 2024 - September 2026'in txt
        for url in ['sciencedaniel.ca/play','sahelfutures.org']:
            if url in txt:assert any(a.get('uri')=='https://'+url for a in doc[0].get_links()),'Project URL annotation missing: '+url
        for b in doc[0].get_text('blocks'):assert b[0]>=40 and b[2]<=573 and b[3]<760,(rid,kind,b)
        doc[0].get_pixmap(matrix=fitz.Matrix(1.6,1.6)).save(QA/f'{rid}_{kind}.png')
        (QA/f'{rid}_{kind}.txt').write_text(txt)
        qa.append({'id':rid,'kind':kind,'pages':len(doc),'path':str(f),'font_names':sorted(set(font[3]for font in doc[0].get_fonts())),'sha256':hashlib.sha256(f.read_bytes()).hexdigest()})
    with zipfile.ZipFile(folder/'Daniel_Spurr_application_pair.zip','w',zipfile.ZIP_DEFLATED)as z:
        for f in sorted(folder.glob('*.pdf')):z.write(f,f.name)
    manifest.append({'id':rid,'existing_uid':'16d1fde24fae1ec03dd6'if existing else None,'employer':role['employer'],'title':role['title'],'requisition':role['requisition'],'resume_path':str(folder/'Daniel_Spurr_resume.pdf'),'letter_path':str(folder/'Daniel_Spurr_cover_letter.pdf'),'resume_bottom':round(bottom,1),'cover_words':len(' '.join(role['cover_paragraphs']).split()),'private_notes':role['private_notes']})
(OUT/'packet_manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False))
(QA/'report.json').write_text(json.dumps(qa,indent=2,ensure_ascii=False))
print(json.dumps({'pairs':len(manifest),'output':str(OUT),'qa':str(QA),'manifest':manifest},indent=2))
