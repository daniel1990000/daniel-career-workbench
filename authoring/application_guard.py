"""Enforce current application-history exclusions before PDF rendering."""
import json,re
EXCLUDED=re.compile(r'\b(?:Tesco|KFC|Cineplex|XOYO|Wetherspoons|Superdrug|Tim Hortons|Wendy.s|Brands Hatch)\b',re.I)
ANONYMOUS=re.compile(r'(?:retail|food.service|hospitality|restaurant|customer.service|customer-facing) (?:experience|background)|(?:my|previous|earlier) (?:retail|food.service|hospitality|restaurant|service) (?:work|role|shifts)|stock replenishment|cash and card payments',re.I)
def validate_application(job,kind):
 content=job['resume'] if kind=='resume' else job['letter']
 text=json.dumps(content,ensure_ascii=False)
 # A target employer's name in a greeting or application statement is permitted;
 # the same employer in candidate experience is never permitted.
 if kind=='cover_letter':
  text=text.replace(job.get('employer','\0'),'').replace(job.get('title','\0'),'')
 if EXCLUDED.search(text) or ANONYMOUS.search(text):
  raise ValueError('Application contains excluded prior service employment. Rewrite using the v15 evidence rules before rendering.')
