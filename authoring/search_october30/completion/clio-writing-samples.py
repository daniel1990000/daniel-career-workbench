from pathlib import Path
import json,hashlib,html
import fitz
from bs4 import BeautifulSoup
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor
ROOT=Path(__file__).resolve().parents[3];C=ROOT/'authoring/search_october30/completion';Q=ROOT/'work/search-october30/clio-writing-sample-pages';Q.mkdir(parents=True,exist_ok=True)
for name,file in [('Libre','LibreFranklin.ttf'),('LibreBold','LibreFranklin-Bold.ttf')]:pdfmetrics.registerFont(TTFont(name,str(ROOT/'dist/assets/fonts'/file)))
body=ParagraphStyle('body',fontName='Libre',fontSize=10,leading=15,spaceAfter=10,textColor=HexColor('#21313b'));head=ParagraphStyle('head',parent=body,fontName='LibreBold',fontSize=15,leading=20,spaceBefore=14,spaceAfter=10);small=ParagraphStyle('small',parent=body,fontSize=8.5,leading=13);title=ParagraphStyle('title',parent=head,fontSize=23,leading=29)
esc=html.escape
link=lambda url:f'<link href="{esc(url,quote=True)}" color="#246273">{esc(url)}</link>'
def make(path,story):SimpleDocTemplate(str(path),pagesize=(612,792),leftMargin=54,rightMargin=54,topMargin=50,bottomMargin=50,title='Daniel Spurr | Three writing samples',author='Daniel Spurr').build(story)
old=ROOT/'dist/search-october30/O30-MOVABLE/Daniel_Spurr_two_writing_samples.pdf';oldhash=hashlib.sha256(old.read_bytes()).hexdigest();assert oldhash=='46a17d71e1aa3b6e9a0ad65d42354db045362959c5df0243b0620e279ab59f1d'
front=[Paragraph('Daniel Spurr',title),Paragraph('Three writing styles',head),Paragraph('Writing portfolio | Content Specialist, Enterprise | Clio',body),Paragraph(link('https://sciencedaniel.ca'),small),Spacer(1,8)]
items=[('1. Academic research | Pages 2–4','Marine Conservation Governance in St Helena as a UK Overseas Territory. Abstract and introduction excerpts from my MSc dissertation at King’s College London. Original text, citations and pagination are retained; the complete bibliography is outside this excerpt.','https://sciencedaniel.ca/wp-content/uploads/2025/04/PGTDissertation_CC_DanielSpurr.pdf'),('2. Public methods writing | Pages 5–6','What a seizure map cannot prove. A public method note from Sahel Futures, my independent, AI-assisted research project. The source labels its calculation hypothetical and retains the published correction and AI disclosure.','https://sahelfutures.org/research/what-a-seizure-map-cannot-prove/'),('3. Editorial policy and website copy | Page 7','Evidence, sources and corrections. An excerpt from Sahel Futures’ editorial standards: short instructions for checking claims, followed by its AI-use policy. These are required practices, not a certification that all past material has been verified.','https://sahelfutures.org/standards/')]
for h,t,u in items:front.extend([Paragraph(esc(h),head),Paragraph(esc(t),body),Paragraph(link(u),small)])
front.append(Paragraph('The Sahel Futures material is AI-assisted. These excerpts reproduce existing work; the export layout has changed. Academic work remains distinct from the independent project.',small));make(Q/'front.pdf',front)
raw=C/'clio-standards-source.html';soup=BeautifulSoup(raw.read_text(),'html.parser');story=[Paragraph('Sample 3 | AI-assisted independent project',small),Paragraph('Editorial policy and website copy',title),Paragraph('Sahel Futures | Evidence, sources and corrections | Version 1.3, 11 September 2026',small),Paragraph(link('https://sahelfutures.org/standards/'),small)]
quote=[]
def quoted(text,style=body):quote.append(text);story.append(Paragraph(esc(text),style))
quoted(soup.select_one('.page-masthead > p:last-child').get_text(' ',strip=True))
for i,li in enumerate(soup.select('.standards-list ol > li'),1):quoted(str(i)+'. '+li.find('h3').get_text(' ',strip=True),head);quoted(li.find('p').get_text(' ',strip=True))
quoted(soup.select_one('#ai-method h2').get_text(' ',strip=True),head)
for p in soup.select('#ai-method p'):
 if 'section-label'in(p.get('class')or[]):continue
 quoted(p.get_text(' ',strip=True))
make(Q/'policy.pdf',story)
out=ROOT/'dist/search-october30/O30C-M079-1/Daniel_Spurr_three_writing_samples.pdf'
with fitz.open()as d:
 with fitz.open(Q/'front.pdf')as src:assert len(src)==1;d.insert_pdf(src)
 with fitz.open(old)as src:d.insert_pdf(src,from_page=1,to_page=5)
 with fitz.open(Q/'policy.pdf')as src:assert len(src)==1;d.insert_pdf(src)
 d.set_metadata({'title':'Daniel Spurr | Three writing samples | Clio','author':'Daniel Spurr'});d.save(out,garbage=4,deflate=True,no_new_id=True)
with fitz.open(out)as d:
 assert len(d)==7;extract='\n'.join(p.get_text()for p in d);assert '\ufffd'not in extract
 for i,p in enumerate(d,1):p.get_pixmap(matrix=fitz.Matrix(1.4,1.4)).save(Q/f'page-{i}.png')
 (Q/'extracted.txt').write_text(extract)
manifest={'pairId':'O30C-M079-1','kind':'writing_samples','path':str(out.relative_to(ROOT)),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pageCount':7,'author':'/root','sourceBindings':[{'reference':str(old.relative_to(ROOT)),'sha256':oldhash,'originalPages':[2,3,4,5,6]},{'reference':str(raw.relative_to(ROOT)),'sha256':hashlib.sha256(raw.read_bytes()).hexdigest(),'url':'https://sahelfutures.org/standards/','AIassisted':True}],'exportRule':'Existing academic and AI-assisted public-method/policy writing, verbatim excerpts with source and limitation notes. No invented B2B newsletter or executive presentation.','renders':[str((Q/f'page-{i}.png').relative_to(ROOT))for i in range(1,8)],'independentReview':'pending'}
(C/'clio-writing-samples-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');assert hashlib.sha256(old.read_bytes()).hexdigest()==oldhash;print(json.dumps({'pageCount':7,'sha256':manifest['sha256'],'sourcePDFPreserved':True}))
