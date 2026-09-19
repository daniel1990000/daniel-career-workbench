import json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];DIST=ROOT/'dist';SRC=ROOT/'authoring/extra_search_2026-09-19/adverts'
D=json.loads((DIST/'data.js').read_text().split('=',1)[1].rstrip(';\n'))
reject={
'camhtem':'Direct clinical screening, recruitment and assessment experience required.',
'camhsch':'Clinical rating and neurocognitive assessment experience required.',
'ellis':'Practical construction compliance, permitting and agency experience not established.',
'amico':'Ten years of specialist experience required.',
'ems':'Five years of specialist compliance experience and ISO auditing required.',
'sussex':'Three years in relevant government or industry work required.',
'slr':'Ten years of environmental planning experience required.',
'ballet':'Three years of relevant administration required.',
'caf':'Mandatory bilingual requirement and three to five years of specialist experience.',
'mp':'Required transport arrangements do not match the supplied constraints.',
'hydroadmin':'Two to three years of corporate administrative support and advanced Office required.',
'cobalt':'Specialist bond administration and underwriting background not established.',
'intactcl':'Graduate window is spring 2025 to 2027 and start is June 2027; supplied qualification dates do not match.',
'aviva':'One to three years in the insurance industry required.',
'stalwartanalyst':'Required 3.7 GPA not established by the supplied UK degree classifications.',
'potentia':'Three-plus years of executive administration required.',
'able':'Two years in regulated technical business operations not established.',
'moomoo':'Five years of procurement experience required.',
'jefferies':'Prior financial or regulatory internship and securities knowledge required.',
'accenture':'Distinction-average academic requirement not established; extensive travel also required.',
'drugdata':'Strong Python, SQL and Azure requirements not supported by the evidence bank.',
'iagri':'Actual work is a one-day event in Woodstock, outside the selected area.',
'foodwork':'Two to four years of nonprofit programme and event delivery not established.',
'alimentiv':'One to three years of direct clinical trial master-file experience required.',
'jam':'Salesforce Marketing Cloud support experience required.',
'stantec':'Professional capital-project coordination requirements not established.',
'edgecom':'B2B software customer-success experience and commercial account-growth focus are poor matches.',
'notifiedsupport':'Advert explicitly says no longer accepting applications.',
'purpose':'Two to four years of wealth-management operations required.',
'ripple':'Specialist B2B technical support requirements not established.',
'boxhub':'Three-plus years of supply-chain or procurement experience required.',
'trevant':'Hands-on creator partnership and influencer-platform experience not established.',
'givego':'Two to five years of specialist supply-chain experience required.',
'axa':'Specialist underwriting and financial-analysis duties are a weak transfer; advert also mixes property and commercial-bond descriptions.',
'carta':'Financial-statement knowledge and specialist finance background not established.',
'tcs':'Advert lacks an experience/qualification section; suitability for this high-paid technical project role remains unconfirmed.',
'huawei':'One to two years of procurement or project-management experience is required; duration of relevant management work is not established.',
'compucom':'French applicability is unresolved and role includes upselling; not selected for the non-sales batch.',
'oxford':'Four to six years of relevant corporate support and SharePoint administration required.',
'trench':'Three-plus years and maintenance-system/procurement knowledge required.',
'hub':'Commercial insurance experience and policy documentation knowledge required.',
'manulifegro':'Must be pursuing an undergraduate degree with spring 2027 graduation.',
'newmark':'Commercial real-estate experience, financial modelling and transport requirements do not match.',
'greenshield':'One to three years of group-insurance experience required.',
'trisura':'Two to three years of commercial-insurance experience required.',
'avicanna':'Strong supply-demand forecasting and Excel financial analysis are central; not established.',
'tac':'Sales, renewals and upselling role requiring two to five years of SaaS/cybersecurity sales.',
'yorkschool':'Three to four years of relevant administration and database proficiency required.',
'metcap':'Property or construction procurement experience required.',
'blyth':'Three to five years and specialist safety/procurement requirements do not match.',
'tekstaff':'Advert explicitly says no longer accepting applications.',
'sun18766':'MRI sequence development and medical-image processing requirements do not match.',
'indspiregov':'Specific Indigenous identity and training-program eligibility are mandatory and not established.',
'rpia':'C-suite support and advanced Concur experience required; additional transport constraint.',
'mondelez':'Advert explicitly says no longer accepting applications.',
'dailybread':'Closed: advert says no longer accepting applications and deadline was 18 September.',
'sickintern':'Full description is readable but no active Apply entry point was shown; employer route could not be verified.',
'fidonboard':'Workplace moves to Mississauga in late 2026; also requires securities qualification.',
'raiseproj':'Likely same client assignment as Cella: identical global brand initiative, Thursday office day and 12-month term. Not counted twice.',
'tokio':'Already recorded under Tokio Marine Canada.',
'mclean':'Exact role already recorded.',
'bellcom':'Same Bell Media communications vacancy already recorded.',
'sun18754':'Exact Sunnybrook requisition already recorded.',
'upstream':'Same Unity Health MAP UpstreamLab role already recorded.',
'nascent':'Exact Office Coordinator role already recorded.'}
prior=json.loads((SRC/'previous_roles.json').read_text())
norm=lambda s:re.sub('[^a-z0-9]','',s.lower())
known={(norm(x.get('employer','')),norm(x.get('title',''))) for x in prior}
knownurls={x.get('url','').split('?')[0] for x in prior if x.get('url') and 'indeed.com' not in x.get('url','')}
decisions=[];rows=[]
aliases={'hydroadmin':'Toronto Hydro','camhtem':'CAMH','camhsch':'CAMH','stalwartanalyst':'Stalwart Insurance Group','foodwork':'Canadian Centre for Food & Ecology','mp':'Office of the Member of Parliament for Davenport','tokio':'Tokio Marine Canada','mclean':'McLean & Company','bellcom':'Bell Media','upstream':'Unity Health Toronto'}
for key,reason in reject.items():
 s=json.loads((SRC/(key+'.json')).read_text());body=s['body'];title=re.search(r'^# (.+)',body,re.M)
 title=title.group(1).strip() if title else key
 match=re.search(r'^####\s*\n+([^\n]+)',body,re.M)
 emp=match.group(1) if match else key
 emp=re.sub(r'†\S+','',emp).strip();emp=re.split(r' (?:Toronto|Markham|Scarborough|North York|Etobicoke|Greater Toronto Area|Vaughan|Ontario),?',emp)[0].strip()
 emp=aliases.get(key,emp)
 duplicate='already recorded' in reason.lower() or (norm(emp),norm(title)) in known or s.get('url','').split('?')[0] in knownurls
 decision='Already recorded' if duplicate or key=='raiseproj' else 'Archive' if 'no longer accepting' in reason else 'Unconfirmed' if key in ['sickintern','tcs','compucom'] else 'Deprioritize'
 row=dict(employer=emp,title=title,decision=decision,reason=reason,url=s.get('url',''),checked='2026-09-19',search_batch='extra-september19');decisions.append(row)
 if not duplicate and key!='raiseproj':rows.append(row)
for emp,title,url,reason in [('Wounds Canada','Editorial Assistant/Assistant Editor','https://ca.indeed.com/viewjob?jk=7c65ec5afa970214','Two years of journal editorial experience required; source review does not establish publishing experience.')]:
 rows.append(dict(employer=emp,title=title,url=url,reason=reason,decision='Deprioritize',checked='2026-09-19',search_batch='extra-september19'))
assert not any(x.get('search_batch')=='extra-september19' for x in D['audit'])
D['audit']+=rows
(DIST/'data.js').write_text('window.CAREER_DATA='+json.dumps(D,ensure_ascii=False,separators=(',',':'))+';\n')
(ROOT/'authoring/published_september19_extra.json').write_text(json.dumps(D,ensure_ascii=False,indent=2)+'\n')
(SRC.parent/'decisions.json').write_text(json.dumps(decisions,ensure_ascii=False,indent=2)+'\n')
p=DIST/'index.html';s=p.read_text().replace('Download all 48 weekend pairs','Download all 58 weekend pairs')
s=s.replace('<a href="Daniel_Spurr_15_Wider_Search_Applications_2026-09-19.zip" class="text-link" download>Just the newest 15 pairs</a>','<a href="Daniel_Spurr_10_Extra_Applications_2026-09-19.zip" class="text-link" download>Just the newest 10 pairs</a><a href="Daniel_Spurr_15_Wider_Search_Applications_2026-09-19.zip" class="text-link" download>Previous 15 additions</a>')
s=s.replace('<option value="wide">Newest 15: folders 195–209</option>','<option value="extra">Newest 10: folders 210–219</option><option value="wide">Previous 15: folders 195–209</option>')
s=s.replace('48 weekend application pairs.','58 weekend application pairs.').replace('Folders 195–209 add 15 roles to your previous 33 weekend pairs. Select “Newest 15” in the batch filter for this search. New covers are 110–117 words.','Folders 210–219 add 10 roles to your previous 48 weekend pairs. Select “Newest 10” in the batch filter for this search. New covers are 109–113 words.')
s=s.replace('APF also needs your two reference details','ZS needs your actual academic transcripts; Galderma internship eligibility needs confirmation. APF also needs your two reference details');p.write_text(s)
p=DIST/'app.js';s=p.read_text().replace("state.cohort==='wide'?!j.wide_search:","state.cohort==='extra'?!j.extra_search:state.cohort==='wide'?!j.wide_search:")
s=s.replace('48 adverts: your previous 33 plus 15 additions from the wider search, checked 19 September. Use the Newest 15 batch filter for this search.','58 adverts: your previous 48 plus 10 additions, checked 19 September. Use the Newest 10 batch filter for this search.')
p.write_text(s)
print(json.dumps({'added':10,'weekend':len(D['weekend']),'new_exclusions':len(rows),'audit_total':len(D['audit'])}))
