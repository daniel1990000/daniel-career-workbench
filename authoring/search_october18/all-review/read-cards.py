import json, pathlib, re, html, sys
lo,hi=map(int,sys.argv[1:3]);base=pathlib.Path('authoring/search_october18/all-review')
corpus={r['index']:r for r in map(json.loads,(base/'corpus.ndjson').read_text().splitlines())}
for p in pathlib.Path('work/all-review-o18/retrieval').glob('*/*.json'):
 d=json.loads(p.read_text());i=d['index']
 if i in corpus:corpus[i]['fullText']=d['fullText']
for i in range(lo,hi+1):
 r=corpus[i]
 if not r['dashboardSource'].startswith('Configured'):continue
 t=html.unescape(html.unescape(r['fullText']));t=re.sub('<[^>]*>',' ',t);t=re.sub(r'[ \t\xa0]+',' ',t)
 lines=[s.strip() for s in t.splitlines() if s.strip()]
 print(f"\n{i:03} {r['employer']} | {r['title']}")
 q=next((n for n,s in enumerate(lines) if re.match(r'(?i)^(qualifications|minimum requirements|what (you bring|we.re looking|we look for)|your (qualifications|skills)|requirements|who you are|what experience we need|what you.ll bring)',s)),None)
 if q is not None:
  tail=lines[q:];end=next((n for n,s in enumerate(tail[1:],1) if re.match(r'(?i)^(additional information|compensation|salaries|salary|benefits|why (join|work)|what we offer|about (aecom|bmo)|for positions based)',s)),len(tail));qualified=tail[:end]
 else:qualified=[s for s in lines if re.search(r'(?i)(\byears?\b|\bmust\b|\brequired\b|\bdegree\b|certification|licen[cs]e|\bSQL\b|\bPython\b)',s) and not re.search('(?i)(salary|we.ll support your|salaries|recruiters|arrest and conviction)',s)]
 hard=[s for s in qualified if re.search(r'(?i)(\byears?\b|\bmust\b|\brequired\b|\bdegree\b|certifi|licen[cs]e|\bSQL\b|\bPython\b|\bCFA\b|\bCPA\b|\bCIP\b|\bPMP\b|\bMaster)',s)]
 out=list(dict.fromkeys(hard+qualified[1:3]));print('\n'.join(s[:340] for s in out[:7]) if out else 'NO QUALIFICATIONS EXTRACTED; READ BODY')
 if len(out)>7:print(f'[+{len(out)-7} qualification lines retained; inspect for plausible role]')
