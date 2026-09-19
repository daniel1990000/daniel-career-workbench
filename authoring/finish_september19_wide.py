import json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];DIST=ROOT/'dist';SRC=ROOT/'authoring/wide_search_2026-09-19/adverts'
D=json.loads((DIST/'data.js').read_text().split('=',1)[1].rstrip(';\n'))
reject={
'fitch':('Fitch Group','Sustainability Analyst','Already recorded','Same role as existing folder 055 under a Fitch Ratings label.'),
'gaulin':('Gaulin Media / Second Harvest','Communications Coordinator','Already recorded','The full advert describes Second Harvest, already recorded. Different listing employer is not a new vacancy.'),
'dulcedo':('DULCEDO / Sundae Creative','Account Coordinator, Brand Communications','Already recorded','Body identifies Sundae Creative; the same role is already in the previous work.'),
'restaurants':('Restaurants Canada','Economic Analyst','Deprioritize','Requires three to five years of economic research and forecasting plus advanced analytical tools.'),
'morningstar':('Morningstar','Copy Editor','Deprioritize','Three years of professional editing, with financial-journalism experience, are not established.'),
'publicis':('Publicis','Office Assistant','Deprioritize','Mandatory bilingual requirement; also includes office hospitality/service duties.'),
'teneo':('Teneo','Administrative Assistant / Reception','Deprioritize','Three-plus years of reception and administration experience are required.'),
'govan':('Govan Brown & Associates','Project Administrator','Deprioritize','Construction/engineering education and construction project-management experience are required.'),
'porter':('Porter Airlines','Administrative Assistant','Deprioritize','Requires two to five years of office/executive support, not established in the evidence bank.'),
'metrolinxadmin':('Metrolinx','Administrative Assistant','Deprioritize','Minimum four years of administrative experience required.'),
'cfl':('Canadian Football League','Content role','Deprioritize','Extensive football knowledge is a central requirement not established in the supplied background.'),
'era':('ERA Architects','Proposal role','Deprioritize','Requires two to five years of proposal work in architecture/engineering/construction.'),
'pri':('PRI','Proposal Coordinator','Deprioritize','Requires three to seven years of proposals and AEC/public procurement experience.'),
'quanta':('Quanta','Proposal Coordinator','Deprioritize','Five years of professional proposal experience required.'),
'cosmic':('Cosmic Design','Project Coordinator','Deprioritize','At least one year in a design agency is specifically required; independent website projects do not establish this.'),
'mace':('Mace','Sustainability Support','Deprioritize','Full description entails senior consulting leadership and commercial responsibilities; an accessible Apply route was not confirmed.'),
'jacobs':('Jacobs','Environmental Planning / Assessment','Deprioritize','Five years supporting relevant consulting projects required.'),
'deciem':('DECIEM','Brand Marketing Analyst','Deprioritize','Five years of relevant experience required.'),
'aquent':('Aquent','Research Analyst','Deprioritize','Minimum five years of primary market research required.'),
'havas':('Havas','Marketing Business Analyst','Deprioritize','Specialist enterprise CRM/business analysis platform experience is central and not established.'),
'cclmarketing':('Connor, Clark & Lunn','Marketing Operations Analyst','Deprioritize','Salesforce/Pardot and Power BI experience central to delivery is not established.'),
'kensington':('Kensington','Marketing Insights & Reporting Analyst','Deprioritize','Two to four-plus years and production BI/reporting platform experience required. Full advert was obtained after an initial fetch failure.'),
'zenwriter':('ZenaTech','Technical Writer','Deprioritize','Two to four-plus years of technical writing plus software/API documentation and structured authoring requirements are not established.'),
'broccolini':('Broccolini','Project Administrative Assistant','Archive','LinkedIn explicitly says no longer accepting applications; also requires three years of relevant administration.'),
'armstrong':('Armstrong Fluid Technology','Project Support & Document Controller','Deprioritize','Strong mechanical knowledge, electronic document management and ERP experience are not established.'),
'newcomer':("Newcomer Women’s Services Toronto",'Project Administrative Support Assistant','Already recorded','Already in the previous work; full advert also gives a past 24 August 2026 deadline.'),
'bpa':('BPA','Proposal Coordinator / OSP Administrator','Unconfirmed','Exact Toronto office eligibility remains unconfirmed from the GTA listing, and advanced SharePoint/Adobe/proposal automation are not established. Not counted as an application.'),
'cassels':('Cassels Brock & Blackwell','Reception / Client Coordinator','Deprioritize','Corporate front-of-house and visitor-service focus is a weak match to the requested career direction.')}
rows=[]
for k,(emp,title,decision,reason) in reject.items():
 s=json.loads((SRC/(k+'.json')).read_text());rows.append(dict(employer=emp,title=title,decision=decision,reason=reason,url=s.get('url',''),checked='2026-09-19',search_batch='wide-september19'))
for j in json.loads((SRC/'nonprofit_candidates.json').read_text())[:4]:
 rows.append(dict(employer=j['employer'],title=j['title'],decision='Deprioritize',reason=j['gaps'],url=j['url'],checked='2026-09-19',search_batch='wide-september19'))
assert not any(x.get('search_batch')=='wide-september19' for x in D['audit'])
D['audit']+=rows
(DIST/'data.js').write_text('window.CAREER_DATA='+json.dumps(D,ensure_ascii=False,separators=(',',':'))+';\n')
(ROOT/'authoring/published_september19_wide.json').write_text(json.dumps(D,ensure_ascii=False,indent=2)+'\n')
(ROOT/'authoring/wide_search_2026-09-19/decisions.json').write_text(json.dumps(rows,indent=2)+'\n')
p=DIST/'index.html';s=p.read_text().replace('Download all 33 weekend pairs','Download all 48 weekend pairs')
s=s.replace('<a href="Daniel_Spurr_8_New_Applications_2026-09-19.zip" class="text-link" download>Just the newest 8 pairs</a>','<a href="Daniel_Spurr_15_Wider_Search_Applications_2026-09-19.zip" class="text-link" download>Just the newest 15 pairs</a><a href="Daniel_Spurr_8_New_Applications_2026-09-19.zip" class="text-link" download>Previous 8 additions</a>')
s=s.replace('<option value="latest8">Newest 8: folders 187–194</option>','<option value="wide">Newest 15: folders 195–209</option><option value="latest8">Previous 8: folders 187–194</option>')
s=s.replace('33 weekend application pairs.','48 weekend application pairs.').replace('Folders 187–194 add eight new roles to your previous 25 weekend pairs. Select “Newest 8” in the batch filter to see only these additions.','Folders 195–209 add 15 roles to your previous 33 weekend pairs. Select “Newest 15” in the batch filter for this search.')
s=s.replace('All covers are brief. Each has a resume, cover letter and private notes.','New covers are 110–117 words. Each role has a resume, cover letter and private notes. APF also needs your two reference details before its combined application can be completed.')
s=s.replace('Full-time hourly rates use stated weekly hours','Short temporary contracts are left out of annual salary comparisons. Full-time hourly rates use stated weekly hours')
p.write_text(s)
p=DIST/'app.js';s=p.read_text().replace("state.cohort==='latest8'?!j.latest_search:cohort(j)!==state.cohort","state.cohort==='wide'?!j.wide_search:state.cohort==='latest8'?!j.latest_search:cohort(j)!==state.cohort")
s=s.replace('33 adverts: your previous 25 plus eight new additions, checked 19 September. Use the Newest 8 batch filter for this search.','48 adverts: your previous 33 plus 15 additions from the wider search, checked 19 September. Use the Newest 15 batch filter for this search.')
s=s.replace("${closed(j)?`<p class=\"closed-time\">", "${j.missing_attachment?`<p class=\"metadata\"><strong>${esc(j.missing_attachment)}</strong></p>`:''}${closed(j)?`<p class=\"closed-time\">")
p.write_text(s)
p=ROOT/'.gitignore';s=p.read_text();p.write_text(s+'\nauthoring/qa_september19_wide/\n')
print(json.dumps({'added':15,'weekend':len(D['weekend']),'new_exclusions':len(rows),'audit_total':len(D['audit'])}))
