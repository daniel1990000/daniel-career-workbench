"""Submit only the public job-search filters; never an employment application."""
import urllib.request,urllib.parse,http.cookiejar,re,html,json,hashlib,datetime
from pathlib import Path
A=Path(__file__).parent;out=Path('work/more-jobs-o18');opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()));url='https://www.gojobs.gov.on.ca/Search.aspx'
with opener.open(url,timeout=30)as r:s=r.read().decode('utf-8','replace')
fields={}
for tag in re.findall(r'<input[^>]+>',s,re.I):
 n=re.search(r'name="([^"]+)"',tag);v=re.search(r'value="([^"]*)"',tag);typ=re.search(r'type="([^"]+)"',tag)
 if n and(typ and typ.group(1)in ['hidden','text']):fields[html.unescape(n.group(1))]=html.unescape(v.group(1))if v else''
for key in ['ucRegion','ucCity','ucCategory','ucCareers']:fields[f'ctl00$MainContent${key}$hiddenSelected']=json.dumps(['REGION-TRNT']if key=='ucRegion'else[''])
fields['ctl00$MainContent$btnSearch']='Search';fields['ctl00$MainContent$radio-buttons']='option-1'
data=urllib.parse.urlencode(fields).encode();req=urllib.request.Request(url,data=data,headers={'Content-Type':'application/x-www-form-urlencoded','Referer':url})
with opener.open(req,timeout=40)as r:raw=r.read();status=r.status
out.joinpath('ops-toronto-results.html').write_bytes(raw);s=raw.decode('utf-8','replace');links=[{'url':urllib.parse.urljoin(url,html.unescape(u)),'title':re.sub('<[^>]+>',' ',html.unescape(t)).strip()}for u,t in re.findall(r'<a[^>]*href=[\"\']([^\"\']*Preview[^\"\']*)[\"\'][^>]*>(.*?)</a>',s,re.S|re.I)];(A/'ops-index.json').write_text(json.dumps({'url':url,'method':'POST public-search filters only','region':'Toronto','httpStatus':status,'capturedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'bodySha256':hashlib.sha256(raw).hexdigest(),'links':links},indent=2)+'\n');print(json.dumps({'status':status,'bytes':len(raw),'links':len(links),'first':links[:6]},indent=2))
