"""Bounded October 17 cover-style and preservation checks, not a full vacancy audit."""
from pathlib import Path
import json,zipfile,re,subprocess,xml.etree.ElementTree as ET
import fitz
root=Path(__file__).resolve().parents[2];rows=json.loads((root/'authoring/search_october17/records.json').read_text())['rows'];ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
for r in rows:
 for key in ['resume_path','letter_path']:
  doc=fitz.open(root/'dist'/r[key]);assert len(doc)==1,r['id']
  txt='\n'.join(p.get_text() for p in doc);assert 'Toronto, ON' in txt
  assert not any(x.lower() in txt.lower() for x in ['Tesco','Cineplex','XOYO','KFC','Wetherspoons','Superdrug','Tim Hortons','Wendy','retail experience','customer-service background']),r['id']
  for page in doc:
   for block in page.get_text('blocks'):assert block[0]>=0 and block[1]>=0 and block[2]<=page.rect.width and block[3]<=page.rect.height,r['id']
 for key in ['resume_docx_path','letter_docx_path']:
  with zipfile.ZipFile(root/'dist'/r[key]) as z:assert z.testzip() is None
 with zipfile.ZipFile(root/'dist'/r['letter_docx_path']) as z:
  xml=ET.fromstring(z.read('word/document.xml')) # Text is taken from w:t only.
  paras=[''.join(t.text or '' for t in p.findall('.//w:t',ns)) for p in xml.findall('.//w:body/w:p',ns)]
 greeting=next(i for i,p in enumerate(paras) if p.startswith('Hi '));closing=next(i for i,p in enumerate(paras) if p.startswith('Thanks'))
 body=[p for p in paras[greeting+1:closing] if p.strip()]
 assert 2<=len(body)<=3,(r['id'],len(body));words=len(' '.join(body).split());assert 100<=words<=200,(r['id'],words)
 cover=' '.join(paras).lower();assert 'dear hiring' not in cover and 'would welcome the opportunity' not in cover
 if r['employer']!='IntuitionLabs':
  for key in ['resume_path','resume_docx_path']:
   old=subprocess.check_output(['git','show','b694e2e98870a23d452a909d1c667c805c155804:dist/'+r[key]],cwd=root)
   assert (root/'dist'/r[key]).read_bytes()==old,r['id']+' resume changed'
 print(r['id']+': one-page PDFs, '+str(words)+' cover body words, '+str(len(body))+' paragraphs; original resumes preserved.')
print('PASS: all ten pairs meet bounded PDF/DOCX/style checks; nine existing resumes are byte-identical to v33.')
