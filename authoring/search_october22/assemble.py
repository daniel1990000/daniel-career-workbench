"""Parent editorial pass: preserve authored originals and fit the retained design."""
from pathlib import Path
import json, subprocess
A=Path(__file__).parent
BASE=A.parents[2]
contact={'name':'Daniel Spurr','location':'Toronto, ON','phone':'(437) 432-1860','email':'danielspurr60@gmail.com','website':'sciencedaniel.ca'}
roles=[]
for name in ['esg','research','sustainability','backlog-core','analyst-backlog','editorial','uhn-new']:
    p=A/'drafts'/(name+'.json')
    if not p.exists():p=BASE/'drafts'/(name+'.json')
    if p.exists():
        source=json.loads(p.read_text())
        for r in source['roles']:
            r.setdefault('author',source.get('author','/root/draft_'+name.replace('-','_')))
            roles.append(r)
for r in roles:
    r['experience']=sorted(r['experience'][:2],key=lambda x:0 if x['org']=='DataAnnotation' else 1)
    for e in r['experience']:
        if e['org']=='DataAnnotation':
            e.update(role='Freelance AI Response Evaluation & Text Revision',date='March 2026 - present',bullets=['Evaluate AI responses and revise text in ongoing freelance assignments.'])
        elif e['org']=='Outlier.AI':
            e['date']='November 2024 - September 2026'
            e['bullets']=[e['bullets'][0]]
    for e in r['education']:e.pop('detail',None)
    r['skills']=r['skills'][:2]
    if r['id']=='O22-EPIC':
        r['summary']='Climate-policy MSc and Marketing Management BA graduate with paid experience checking environmental information, numerical consistency and citations. Academic work includes SPSS survey analysis and stakeholder research, relevant to sustainability data review and written reporting.'
        r['projects'][1]['bullets']=['Produced a 9,850-word marine-governance dissertation using stakeholder interviews, policy-document analysis and NVivo coding.']
    elif r['id'] in ['O22-CANADAPOST','O22-AVISO']:
        r['projects']=[p for p in r['projects'] if 'Climate-attitudes' not in p['org']]
        r['projects'][0]['bullets']=['Produced a 9,850-word marine-governance dissertation using stakeholder interviews, policy-document analysis and NVivo coding.']
        r['projects'][1]['role']='Founder and Editor | Independent research project'
        r['projects'][1]['bullets']=['Publish AI-assisted research on resource politics and governance in West Africa at sahelfutures.org; review drafts and state evidence limits.']
        r['summary']='Climate-policy MSc graduate with stakeholder-interview experience and paid scientific-content review. Produced a marine-governance dissertation using policy documents and NVivo, and publishes independent research on resource politics. Brings source evaluation and clear written analysis to environmental-policy research.'
    elif r['id']=='O22-UTH':
        r['summary']='Climate-policy graduate with freelance WordPress publishing and scientific-content review experience. Built websites for two businesses from client briefs through revisions and launch. MSc research combined stakeholder interviews and policy analysis; independent publishing covers resource politics in West Africa.'
        r['projects']=r['projects'][:2]
        r['projects'][0]['bullets']=['Built and continues to manage WordPress websites for two businesses, from client briefs through content revisions and launch.']
        r['projects'][1]['bullets']=['Publishes AI-assisted research on resource politics and governance in West Africa at sahelfutures.org; reviews sources, drafts and evidence limits.']
    elif r['id']=='O22-PINA':
        r['summary']='Climate-policy graduate with experience interviewing stakeholders, analysing policy documents and delivering freelance websites for business clients. Combines academic qualitative research with paid scientific-content review, working from research questions or client briefs through revisions and a finished output.'
        r['projects']=r['projects'][:2]
        r['projects'][0]['bullets']=['Conducted stakeholder interviews over Microsoft Teams, analysed policy documents and coded material in NVivo for a 9,850-word marine-governance dissertation.','Compared interview accounts with policy literature and explained sampling limitations.']
        r['projects'][1]['bullets']=['Built and continues to manage WordPress websites for two businesses, working from client briefs through revisions and launch.']
    elif r['id']=='O22-CKO':
        r['summary']='Research graduate with experience analysing policy documents, interviewing stakeholders and checking scientific content against sources. Delivered freelance websites for business clients and directed AI-assisted digital projects. Brings qualitative research and written review experience to programme research and documentation.'
        r['projects']=r['projects'][:2]
        r['projects'][0]['bullets']=['Analysed policy documents and stakeholder interviews using NVivo for a 9,850-word marine-governance dissertation.','Prepared an interview guide, obtained consent and pseudonymised participants under university data-protection procedures.']
        r['projects'][1]['bullets']=['Built and continues to manage WordPress websites for two businesses, working from client briefs through revisions and launch.']
    elif r['id']=='O22-HRAI':
        r['related_historical_uid']='8795087b6c97055c8fb0'
        r['uid']=None
        r['history_note']='Current CareerBeacon listing is a possible repost of historical closed Indeed vacancy; preserve historical done marker and reconcile before applying.'
        r['summary']='Climate-policy MSc and Marketing Management BA graduate with freelance client website delivery and scientific-content review experience. Organises supporting evidence, uses Excel PivotTables and VLOOKUP, and explains corrections in writing. Interested in environmental stewardship program support and member communication.'
        r['projects']=r['projects'][:2]
        r['projects'][0]['bullets']=['Built WordPress websites for two businesses, from client briefs through content revisions and launch; communicated with clients about requirements and changes.']
        r['projects'][1]['bullets']=['Produced a 9,850-word marine-governance dissertation using stakeholder interviews, policy-document analysis and NVivo coding.']
        r['skills'][1][1]='PowerPoint; Word; basic Outlook email and calendar; client briefs and content revisions.'
    elif r['id']=='O22-ENERGY-ADVANTAGE':
        r['summary']='Climate-policy MSc graduate with academic qualitative and survey-data analysis, paid scientific-content review and freelance client website delivery. Uses Excel PivotTables and VLOOKUP and source checks to organise information. Interested in sustainability data quality and client reporting.'
        r['projects']=r['projects'][:2]
        r['projects'][0]['bullets']=['Analysed climate-attitude survey data in SPSS using demographic tables, charts, cross-tabulations and Pearson chi-square tests; assessed sampling and interpretation limits.']
        r['projects'][1]['bullets']=['Built WordPress websites for two businesses, from client briefs through content revisions and launch; communicated with clients about requirements and changes.']
        r['skills'][1][1]='Client briefs and revisions; WordPress; PowerPoint; Word; basic Outlook email and calendar.'
    r['section_order']=[s for s in r.get('section_order',['projects','experience','education','skills']) if s in ['projects','experience','education','skills']]
    r['projects_label']='Projects'
    r['closing']=r.get('closing','Best,').replace('\nDaniel Spurr','').strip()
out={'instruction_version':'Official v15 working revision 20 October 2026; prepared 22 October 2026','contact':contact,'roles':roles}
(A/'content.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
subprocess.run(['node','--input-type=module','-e',"import fs from 'node:fs';import crypto from 'node:crypto';import {identity} from './authoring/career-ops/core.mjs';const p='authoring/search_october22/content.json';const d=JSON.parse(fs.readFileSync(p));for(const r of d.roles){r.uid=r.uid||crypto.createHash('sha256').update(identity(r.url)).digest('hex').slice(0,20)}fs.writeFileSync(p,JSON.stringify(d,null,2)+'\\n');"],cwd=A.parents[1],check=True)
print('Assembled',len(roles),'roles')
