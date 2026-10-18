#!/usr/bin/env python3
"""Source-bound review of every email-address/vacancy group in prior retained-route scan.
Never contacts employers; raw inventory classes are heuristics, not ground truth."""
import json,re,hashlib,html,gzip,os,datetime,collections,urllib.parse
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
IN=ROOT/'authoring/email-applications-20261018/email-route-inventory.json'
OUT=ROOT/'authoring/email-completion-20261018'
D=json.loads(IN.read_text()); vacancies=D['vacancies']; routes=D['emailRoutes']
byurl={v['canonicalUrl']:v for v in vacancies if v.get('canonicalUrl')}
# Load current reviewed leads and historical records for record metadata/outcomes by exact URL.
meta=collections.defaultdict(list)
for p in [ROOT/'authoring/search_october18/dashboard-data.json',ROOT/'authoring/search_october16/existing-records.json']:
 try:
  x=json.loads(p.read_text()); rows=x.get('leads',[]) if isinstance(x,dict) else x
  if isinstance(x,dict) and p.name=='dashboard-data.json': rows += x.get('recommendations',[])
  for r in rows:
   if not isinstance(r,dict):continue
   u=r.get('url') or r.get('application_url') or ''
   if u:meta[u.split('#')[0].rstrip('/')].append(r)
 except Exception:pass

def plain(s):
 s=html.unescape(html.unescape(s or ''));s=re.sub(r'<(script|style)\b[^>]*>.*?</\1>',' ',s,flags=re.I|re.S);s=re.sub(r'<[^>]+>',' ',s);return re.sub(r'\s+',' ',s).strip()
def is_explicit(t):
 t=plain(t)
 # Must directly tell applicant to submit/send materials to the address. “questions about application process” is not a route.
 patterns=[r'\b(?:please\s+)?(?:submit|send|forward)\b.{0,220}\b(?:application|resume|résumé|cover letter|cv|letter of interest|application materials)\b.{0,160}\b(?:to|via email)\b',
 r'\b(?:to apply|how to apply|submit applications? to|applications? (?:should|must) be sent to|please apply by email to)\b.{0,180}',
 r'\bemail (?:your|a|the) (?:application|resume|résumé|cv|cover letter)\b.{0,180}\bto\b',
 r'\b(?:send|submit) (?:your )?(?:resume|résumé|cover letter|cv)\b.{0,150}@']
 return any(re.search(p,t,re.I|re.S) for p in patterns)
def classify(g):
 t=plain(g.get('exactContext','')); em=g['email'].lower(); raw=g.get('routeClass','')
 if re.search(r'accommodat|accessibility|accessible|disabilit|interview.{0,30}support|selection process.{0,30}accommod',t,re.I):return 'accommodation_or_accessibility'
 if re.search(r'privacy|personal information|data protection|unsubscribe|privacy officer',t,re.I):return 'privacy_or_data'
 if re.search(r'for further information|questions? (?:about|regarding|on) (?:the )?(?:application|recruitment) process|contact.{0,60}(?:with questions|for (?:more )?information|about.{0,20}(?:role|position)|regarding (?:the )?(?:position|application))|please direct.{0,30}inquir',t,re.I):return 'process_or_recruiter_contact'
 if re.search(r'confidential inquiry|salary range|press inquiry|media inquiry|investor relations',t,re.I):return 'general_or_special_contact'
 if is_explicit(t):return 'explicit_email_application_instruction'
 if re.search(r'\b(applicationEmails|application_emails)\b|application email|email applications preferred|submit applications to',t,re.I):return 'application_metadata_or_uncertain'
 if raw=='possible_email_application_context':return 'ambiguous_application_context'
 if raw=='recruiter_or_process_contact':return 'process_or_recruiter_contact'
 if raw=='general_contact':return 'general_or_special_contact'
 return 'unclear_context'
def classify_fit(title,employer,text,source_history):
 x=(title+' '+employer+' '+plain(text)).lower()
 primary=bool(re.search(r'climate|environment|sustainab|conservation|gis|geospatial|ecolog|forest|water|energy|policy|carbon|ghg|nature|research analyst|research associate',x))
 secondary=bool(re.search(r'research|analyst|editor|editorial|writer|writing|communications|content|market research|data analyst|program coordinator|project coordinator|policy',x))
 if re.search(r'\b(?:volunteer|unpaid)\b',x):return 'exclude_unpaid_or_volunteer'
 if re.search(r'\b(?:retail|server|cashier|frontline|call centre|call center|donor care|support worker|sales development|sdr|cold call|business development representative|delivery support)\b',title.lower()+' '+plain(text[:1000]).lower()):return 'exclude_out_of_scope_family'
 if re.search(r'\b(?:chief executive|executive director|vice president|director of|head of|principal scientist|senior counsel)\b',title.lower()):return 'deprioritize_seniority'
 if primary:return 'potential_primary_family_parent_review'
 if secondary:return 'potential_secondary_family_parent_review'
 if re.search(r'\b(?:coordinator|assistant|associate|administrator|specialist|officer)\b',title.lower()):return 'unclassified_career_role_parent_review'
 return 'likely_outside_family_parent_review'
def source_metadata(refs):
 found=[];bodymatches=[]
 for ref in refs:
  fp=ROOT/ref.get('file','')
  if not fp.exists():continue
  try:
   raw=fp.read_bytes(); data=gzip.decompress(raw).decode('utf8','ignore') if fp.suffix=='.gz' else raw.decode('utf8','ignore')
   if fp.suffix.lower() in {'.html','.htm'}:
    mt=re.search(r'<link[^>]+rel=["\']canonical["\'][^>]+href=["\']([^"\']+)',data,re.I)
    ti=re.search(r'<title[^>]*>(.*?)</title>',data,re.I|re.S)
    if mt or ti:found.append({'file':ref['file'],'url':mt.group(1) if mt else None,'title':plain(ti.group(1)) if ti else None})
   elif fp.suffix.lower() in {'.json','.jsonl'}:
    try:obj=json.loads(data)
    except:continue
    def walk(v,anc=None):
     if isinstance(v,dict):
      a=dict(anc or {}); textfields=[]
      for k,val in v.items():
       if isinstance(val,str):
        lk=k.lower()
        if lk in {'url','canonicalurl','sourceurl','source_url','joburl','postingurl'} and val.startswith('http'):a['url']=val
        elif lk in {'title','jobtitle','role','positiontitle'} and len(val)<300:a['title']=val
        elif lk in {'employer','company','organization','organisation'} and len(val)<200:a['employer']=val
        elif lk in {'description','descriptionplain','fulltext','full_advert_text','body','html','text','content'}:textfields.append(val)
      if any(ref.get('bodySha256')==hashlib.sha256(t.encode()).hexdigest() for t in textfields):
       bodymatches.append({'file':ref['file'],'url':a.get('url'),'title':a.get('title'),'employer':a.get('employer')})
      for val in v.values():
       if isinstance(val,(dict,list)):walk(val,a)
     elif isinstance(v,list):
      for q in v:walk(q,anc)
    walk(obj)
  except:pass
 return bodymatches or found
# Build exact address/vacancy groups. With no vacancy URL, use source-file/email identity to avoid false merges.
groups={}
for g in routes:
 email=g['email'].strip().lower(); url=g.get('identityUrl') or ''
 refs=g.get('sourceReferences') or []
 ident=('url:'+url) if url else ('source:'+('|'.join(sorted({r.get('file','') for r in refs})) or 'unknown'))
 key=(ident,email)
 x=groups.setdefault(key,{'identityUrl':url or None,'email':email,'contexts':[],'routeClasses':set(),'sourceReferences':[],'matchedDashboardRecords':[]})
 if g.get('exactContext') and g['exactContext'] not in x['contexts']:x['contexts'].append(g['exactContext'])
 x['routeClasses'].add(g.get('routeClass','unknown'))
 for r in refs:
  if r not in x['sourceReferences']:x['sourceReferences'].append(r)
 for r in g.get('matchedDashboardRecords',[]):
  if r not in x['matchedDashboardRecords']:x['matchedDashboardRecords'].append(r)
# Group source references and contexts, then produce classification and suggested role fit.
rows=[]
for idx,(k,g) in enumerate(groups.items(),1):
 url=g['identityUrl']; vac=byurl.get(url) if url else None
 matches=g['matchedDashboardRecords']
 title=(vac or {}).get('title') or next((x.get('title') for x in matches if x.get('title')),'')
 employer=(vac or {}).get('employer') or next((x.get('employer') for x in matches if x.get('employer')),'')
 location=(vac or {}).get('location') or next((x.get('location') for x in matches if x.get('location')),'')
 history=(vac or {}).get('recordReferences',[])
 statuses=[str(x.get('status') or '') for x in matches]+[str(x.get('status') or '') for x in history]
 # Include all neighboring source contexts to distinguish direct application instructions from mere contact.
 context=' | '.join(g['contexts'])
 result=classify({'exactContext':context,'email':g['email'],'routeClass':next(iter(g['routeClasses']))})
 sourceMeta=source_metadata(g['sourceReferences']) if (not title or not url) else []
 if not title and sourceMeta:title=next((m.get('title') for m in sourceMeta if m.get('title')),'') or ''
 if not employer and sourceMeta:employer=next((m.get('employer') for m in sourceMeta if m.get('employer')),'') or ''
 if not url and sourceMeta:url=next((m.get('url') for m in sourceMeta if m.get('url')),'') or None
 routeClass=result
 fit=classify_fit(title,employer,context,statuses) if result=='explicit_email_application_instruction' else 'not_applicable_until_application_route_verified'
 # Parent-supplied sent/deadline status controls.
 disposition='not_submitted_or_outcome_unknown'
 e=g['email']; u=url or ''
 if e=='careers@carbonzero.ca' and '76815' in u:disposition='sent_by_parent_2026-10-18T05:43:42Z'
 elif e=='info@environfocus.com' and '76653' in u:disposition='sent_by_parent'
 elif e=='hr@elmerpress.com' and 'elmerpress.com' in u:disposition='sent_by_parent_single_email_for_two_roles'
 elif e=='projectcoordinator@kcitalent.com' or (e=='projectcoordinator@kcitalent.com'.lower()):disposition='sent_by_parent_2026-10-18_no_resend'
 elif e=='hiring@theccfe.org' and '76717' in u:disposition='closed_per_parent_live_check'
 elif e=='jobs@catie.ca' and '347563' in u:disposition='404_per_parent_live_check'
 elif e=='spatterson@ipac.ca' and '349106' in u:disposition='internal_application_workflow_not_email_route'
 # Apply context-inferred status from saved history, retaining exact wording.
 if any(re.search(r'closed|expired|filled|deadline passed|no longer active|404',s,re.I) for s in statuses) and disposition=='not_submitted_or_outcome_unknown':disposition='historical_status_closed_or_expired_in_saved_record'
 rows.append({'routeGroupId':f'RTE-{idx:04d}','identityRule':k[0].split(':',1)[0],'sourceIdentity':k[0][7:] if k[0].startswith('source:') else None,'sourceURL':url,'email':e,'title':title or None,'employer':employer or None,'location':location or None,'decision':result,'parentFitSuggestion':fit,'disposition':disposition,'routeEvidenceQuotes':g['contexts'],'rawHeuristicClasses':sorted(g['routeClasses']),'sourceReferences':g['sourceReferences'],'sourceMetadataResolved':sourceMeta,'dashboardMatches':matches,'recordStatuses':statuses,'reviewDepth':'retained_context_and_metadata_triage; full-source manual reading not claimed','needsParentLiveCheck':disposition in {'not_submitted_or_outcome_unknown','historical_status_closed_or_expired_in_saved_record'} and result=='explicit_email_application_instruction'})
# Build counts and surfaced current parent candidates.
counts=collections.Counter(x['decision'] for x in rows)
fitcounts=collections.Counter(x['parentFitSuggestion'] for x in rows)
report={'generatedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sourceInventory':'authoring/email-applications-20261018/email-route-inventory.json','method':'Merged 1,745 retained route-context entries by lowercase address + exact canonical vacancy URL; where URL missing, grouped by address + exact capture-file set, avoiding title-based merging. Reviewed all retained exact contexts and available source metadata. Automated source classification is provisional, not live verification or manual full-ad reading.','coverage':{'rawRouteContextEntries':len(routes),'routeGroups':len(rows),'distinctAddresses':len({x['email'] for x in rows}),'groupsWithExactUrl':sum(bool(x['sourceURL']) for x in rows),'groupsWithoutResolvedUrl':sum(not x['sourceURL'] for x in rows),'groupsWithTitle':sum(bool(x['title']) for x in rows),'groupsWithEmployer':sum(bool(x['employer']) for x in rows),'groupsWithExactDashboardMatch':sum(bool(x['dashboardMatches']) for x in rows),'fullSourceManualReadCount':0,'liveSourceChecks':0,'identityRule':'Exact canonical URL+email; absent URL: exact source-file set+email. Similar title/employer alone never merges.'},'decisionCounts':dict(counts),'parentFitSuggestionCounts':dict(fitcounts),'limitations':['This pass triages retained contexts and source metadata, not complete advert bodies for all groups.','A group with no captured URL or source metadata remains unresolved; no identity is inferred from the address alone.','Email application instructions do not establish current vacancy status or candidate eligibility; parent fresh-retrieval/live-check controls.','Sent/closed status is included only where parent directly supplied it or saved history says so.'],'groups':rows}
(OUT/'retained-route-audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
# compact human-readable all-group table; exact quotes/evidence stay in JSON
lines=['# Retained email-route audit','',report['method'],'',f"Reviewed {len(rows)} address-vacancy groups ({len({x['email'] for x in rows})} distinct addresses) from {len(routes)} raw route-context rows.",'', 'Decision counts:']
for k,v in counts.most_common():lines.append(f'- {k}: {v}')
lines += ['', 'Potential candidate-family email routes for parent review (not eligibility approvals):','']
for x in rows:
 if x['decision']=='explicit_email_application_instruction' and x['parentFitSuggestion'] in {'potential_primary_family_parent_review','potential_secondary_family_parent_review','unclassified_career_role_parent_review','deprioritize_seniority'}:
  lines.append(f"- {x['routeGroupId']} — {x['title'] or '[title unresolved]'} | {x['employer'] or '[employer unresolved]'} | {x['email']} | {x['sourceURL'] or '[URL unresolved]'} | {x['parentFitSuggestion']} | {x['disposition']}")
lines += ['', 'Full row-level evidence, quotes, source paths, and unresolved identities are in `retained-route-audit.json`. No messages were sent and no employer pages were live-checked by this task.','']
(OUT/'retained-route-audit.md').write_text('\n'.join(lines))
print(json.dumps({'coverage':report['coverage'],'decisionCounts':dict(counts),'fitCounts':dict(fitcounts),'extraPotentialCount':sum(1 for x in rows if x['decision']=='explicit_email_application_instruction' and x['parentFitSuggestion'] in {'potential_primary_family_parent_review','potential_secondary_family_parent_review','unclassified_career_role_parent_review'})},indent=2))
