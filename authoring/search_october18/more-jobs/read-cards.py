import json,re,sys
from pathlib import Path
A=Path(__file__).parent;rows=json.loads((A/'review-inventory.json').read_text());lo,hi=map(int,sys.argv[1:3]);limit=int(sys.argv[3])if len(sys.argv)>3 else 950
for n,r in enumerate(rows,1):
 if not lo<=n<=hi:continue
 lines=[s.strip()for s in r['fullText'].splitlines()if s.strip()];i=next((i for i,s in enumerate(lines)if len(s)<120 and re.search(r'(?i)qualifications|requirements|what you.{0,8}(bring|need|have)|about you|who you are|your (skills|experience)|you.{0,5}(have|bring)|what we.{0,6}look',s)),None)
 tail=lines[i:]if i is not None else lines
 qualified=[s for s in tail if re.search(r'(?i)(years?|experience|proficien|degree|bachelor|master|ph\.?d|\bSQL\b|\bPython\b|Power ?BI|ArcGIS|SPSS|NVivo|French|licen[cs]e|contractor|freelance|part.time|must.{0,20}(resid|based)|Ontario|Canada|English|United States|full.time)',s)and not re.search(r'(?i)(regardless of|equal opportunity|discrimination|job experience, skills|employment decisions|privacy policy|work experience, education|consideration without)',s)]
 hard=[s for s in qualified if re.search(r'(?i)(\d\+?\s*(?:to|-|–)?\s*\d*\s*years?|must|\bSQL\b|\bPython\b|Power ?BI|ArcGIS|degree|contractor|freelance|United States|French)',s)]
 out=list(dict.fromkeys(hard+qualified));out.sort(key=lambda s:(0 if re.search(r'(?i)\d[+– \-to]*(?:years?|yrs)',s)else 1 if re.search(r'(?i)must|\bSQL\b|\bPython\b|Power ?BI|ArcGIS|contractor|freelance|United States|French',s)else 2));buf='';print(f'\n{n:03} {r["id"]} {r["employer"]} | {r["title"]} | ALIASES{r["possibleAliasUids"]} | FLAGS{r["scopeFlags"]}')
 for s in out:
  if len(buf)>limit:break
  chunk=s[:430]if len(s)>430 else s;print('- '+chunk+(' [long source line; see full text]'if len(s)>430 else ''));buf+=chunk
 if not out:print('NOQUALSECTION;READFULL')
 print(f'[{len(lines)}lines, qualifications start {i}, selected{len(out)}lines; fulltext retained]')
