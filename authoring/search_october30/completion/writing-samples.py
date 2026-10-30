from pathlib import Path
import json,hashlib,html,re
import fitz
from bs4 import BeautifulSoup
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor
ROOT=Path(__file__).resolve().parents[3];A=ROOT/'authoring/search_october30';C=A/'completion';B=Path('/workspace/career-batch-20261030/completion');O=ROOT/'dist/search-october30/O30-MOVABLE';Q=ROOT/'work/search-october30/writing-sample-pages';Q.mkdir(parents=True,exist_ok=True)
for name,file in [('Libre','LibreFranklin.ttf'),('LibreBold','LibreFranklin-Bold.ttf')]:pdfmetrics.registerFont(TTFont(name,str(ROOT/'dist/assets/fonts'/file)))
style=ParagraphStyle('body',fontName='Libre',fontSize=10,leading=15,spaceAfter=10,textColor=HexColor('#21313b'));heading=ParagraphStyle('heading',parent=style,fontName='LibreBold',fontSize=15,leading=20,spaceBefore=14,spaceAfter=10);small=ParagraphStyle('small',parent=style,fontSize=8.5,leading=13);title=ParagraphStyle('title',parent=heading,fontSize=23,leading=29)
esc=lambda s:html.escape(s)
def make(path,story):SimpleDocTemplate(str(path),pagesize=(612,792),leftMargin=54,rightMargin=54,topMargin=50,bottomMargin=50,title='Daniel Spurr | Two writing samples',author='Daniel Spurr').build(story)
front=[Paragraph('Daniel Spurr',title),Paragraph('Two writing samples',heading),Paragraph('Prepared for Movable Ink | Content Marketing Coordinator',style),Spacer(1,18),Paragraph('1. Academic research',heading),Paragraph('Marine Conservation Governance in St Helena as a UK Overseas Territory. Excerpt from my MSc dissertation at King’s College London: original pages 4, 6 and 7 (abstract and introduction). Original text, citations and page numbering are retained; the complete reference list is outside this excerpt.',style),Paragraph('2. Public method note',heading),Paragraph('What a seizure map cannot prove. Sahel Futures; first published 6 September 2026 and rewritten 11 September 2026. This is from my independent, AI-assisted research project. The original note explicitly labels its numerical example hypothetical and discloses AI assistance.',style),Paragraph('Source: https://sahelfutures.org/research/what-a-seizure-map-cannot-prove/',small),Paragraph('The method note’s paragraphs, headings and table are reproduced from the captured published page. Interactive controls and website navigation are omitted. Only the export layout has changed; this packet does not present AI-assisted project writing as unaided writing.',small)]
# Improve spacing in newly authored source notes only; original samples remain unchanged.
for p in front:
 if hasattr(p,'text'):
  p.text=re.sub(r'(?<=\d)(?=[A-Za-z])|(?<=[A-Za-z])(?=\d)',' ',p.text)
make(Q/'front.pdf',front)
raw=B/'Sahel-writing-sample.raw';article=BeautifulSoup(raw.read_bytes(),'html.parser').find('article');titletext=article.find('h1').get_text(' ',strip=True)
story=[Paragraph('Sample 2 | AI-assisted independent research',small),Paragraph(esc(titletext),title),Paragraph('Daniel Spurr | Sahel Futures | First published 6 September 2026; rewritten 11 September 2026',small),Paragraph('https://sahelfutures.org/research/what-a-seizure-map-cannot-prove/',small)]
paragraphs=[]
for node in article.find_all(['p','h2','h3','table']):
 if node.find_parent('table'):continue
 text=node.get_text(' ',strip=True)
 if not text:continue
 if node.name=='table':
  cells=[[c.get_text(' ',strip=True)for c in row.find_all(['th','td'])]for row in node.find_all('tr')];table=Table(cells,colWidths=[35,145,130,150],hAlign='LEFT');table.setStyle(TableStyle([('FONTNAME',(0,0),(-1,-1),'Libre'),('FONTSIZE',(0,0),(-1,-1),9),('BACKGROUND',(0,0),(-1,0),HexColor('#e7edf0')),('BOTTOMPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),8)]));story.extend([table,Spacer(1,12)]);continue
 paragraphs.append(text);story.append(Paragraph(esc(text),heading if node.name in ['h2','h3']else style))
# Preserve the public source citation, which is an unordered-list item in the page.
for li in article.find_all('li'):
 text=li.get_text(' ',strip=True)
 if text:story.append(Paragraph(esc(text),small));paragraphs.append(text)
make(Q/'article.pdf',story)
thesis=ROOT/'authoring/application-pilot-20261017/Daniel_Spurr_dissertation_original.pdf';out=O/'Daniel_Spurr_two_writing_samples.pdf'
with fitz.open()as d:
 with fitz.open(Q/'front.pdf')as src:d.insert_pdf(src)
 with fitz.open(thesis)as src:
  for n in [3,5,6]:d.insert_pdf(src,from_page=n,to_page=n)
 with fitz.open(Q/'article.pdf')as src:d.insert_pdf(src)
 d.set_metadata({'title':'Daniel Spurr | Two writing samples | Movable Ink','author':'Daniel Spurr'});d.save(out,garbage=4,deflate=True,no_new_id=True)
with fitz.open(out)as d:
 pages=len(d);extract='\n'.join(p.get_text()for p in d);assert '\ufffd'not in extract
 for i,page in enumerate(d,1):page.get_pixmap(matrix=fitz.Matrix(1.4,1.4)).save(Q/f'page-{i}.png')
 (Q/'extracted.txt').write_text(extract)
 manifest={'pairId':'O30-MOVABLE','uid':'2ab53cee9a164f151d41','kind':'writing_samples','path':str(out.relative_to(ROOT)),'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'pageCount':pages,'author':'/root','sourceBindings':[{'reference':str(thesis.relative_to(ROOT)),'sha256':hashlib.sha256(thesis.read_bytes()).hexdigest(),'originalPages':[4,6,7]},{'reference':str(raw),'sha256':hashlib.sha256(raw.read_bytes()).hexdigest(),'url':'https://sahelfutures.org/research/what-a-seizure-map-cannot-prove/','AIassisted':True}],'exportRule':'Verbatim academic pages and published method-note paragraphs/table, with clearly labelled source notes; no unaided-writing claim.','renders':[str((Q/f'page-{i}.png').relative_to(ROOT))for i in range(1,pages+1)],'independentReview':'pending'}
 (C/'writing-samples-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');print(json.dumps(manifest))
