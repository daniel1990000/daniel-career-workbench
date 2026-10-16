import os,re,json,html,datetime,collections
ROOT=os.path.dirname(__file__)
cvp=os.path.join(ROOT,'charityvillage_extraction.json'); cv=json.load(open(cvp));
HEADINGS=re.compile(r'(?im)^\s*(?:Responsibilities|Key Responsibilities|Major Responsibilities|Duties|Core Responsibilities|Your Responsibilities|What You\s*(?:will|\x27ll) do|Qualifications|Essential Qualifications|Requirements|What You Bring|What We\s*(?:Need|Are Looking For)|Skills and Experience|Experience and Qualifications|Desired Qualifications|Knowledge and Skills|About You)\s*:?[ \t]*$')
def get_section(text, names, maxlen=5000):
 low=text.lower(); starts=[]
 for name in names:
  # headings may be one line, or text between tags now normalized newline
  for m in re.finditer(r'(?im)^\s*'+re.escape(name)+r'\s*:?[ \t]*$',text): starts.append((m.start(),m.end(),name))
 if not starts:return None
 starts.sort(); start,end,name=starts[0]
 nxt=HEADINGS.search(text,end)
 stop=min(len(text),nxt.start() if nxt else len(text),start+maxlen)
 return text[end:stop].strip()
family=re.compile(r'\b(research|analyst|data|policy|climate|environment|GIS|geospatial|evaluation|survey|insight|market research|communications|editor|editorial|content|marketing|writer|project (?:coordinator|officer|analyst)|operations (?:coordinator|analyst)|program coordinator|programme coordinator|knowledge mobilization|AI|digital)\b',re.I)
senior=re.compile(r'\b(senior|manager|director|chief|executive|lead|head|vice president|supervisor)\b',re.I)
licensed=re.compile(r'\b(clinical|nurse|physician|medical secretary|lawyer|social worker|counsellor|psychologist|licensed|registered nurse|case manager)\b',re.I)
volunteer=re.compile(r'\b(volunteer|board of directors|board member|unpaid|part.?time)\b',re.I)
qual=[]
for a in cv['new_nonduplicate_leads']:
 d=a.get('description',''); title=a.get('title',''); employer=a.get('employer','')
 a['full_advert_text']=d
 a['source_checked']='2026-10-16'
 a['exact_salary']=a.get('salary')
 a['exact_deadline']=a.get('valid_through')
 a['full_time_status']=a.get('employment_type')
 a['exact_requisition_or_job_id']=a.get('job_id') or (a.get('url','').rsplit('-',1)[-1])
 a['core_duties_extract']=get_section(d,['Responsibilities','Key Responsibilities','Major Responsibilities','Duties','Core Responsibilities','Your Responsibilities','What You Will Do','What You’ll Do'],1600) or d[:1200]
 a['essential_requirements_extract']=get_section(d,['Essential Qualifications','Qualifications','Requirements','Skills and Experience','Experience and Qualifications','What You Bring','What We Are Looking For','Desired Qualifications','Knowledge and Skills'],2400) or 'No separate requirements heading reliably extracted; read the full advert text.'
 a['application_route']='CharityVillage advert page contains Apply button; click-through destination was not resolved in the source capture.'
 a['ai_screening_disclosure']=[d[max(0,m.start()-160):min(len(d),m.end()+240)] for m in re.finditer(r'\b(?:AI|artificial intelligence)\b',d,re.I)]
 a['explicit_language_gate']='French/bilingual requirement present' if re.search(r'\b(bilingual|French required|fluency in French|French language)\b',d,re.I) else None
 a['licence_gate']='Driver licence requirement/asset mentioned; inspect whether mandatory' if re.search(r'driver[’\']?s?\s+licen[cs]e|valid.*licen[cs]e',d,re.I) else None
 a['clinical_or_professional_gate']='Clinical/licensed profession wording; hold pending review' if licensed.search(title) else None
 a['preliminary_role_family_match']=bool(family.search(title))
 a['preliminary_seniority_hold']=bool(senior.search(title))
 a['preliminary_volunteer_or_parttime_hold']=bool(volunteer.search(title))
 a['preliminary_clinical_or_licensed_hold']=bool(licensed.search(title))
 # Find a service or technical requirements gate; use exact source text rather than infer.
 years=sorted(set(int(x) for x in re.findall(r'(?:minimum|min\.?|at least|\b)(\d{1,2})\s*\+?\s*years?',a['essential_requirements_extract'],re.I)))
 a['years_explicit_in_extracted_requirements']=years
 a['preliminary_route']='quality candidate for parent review' if a['preliminary_role_family_match'] and not (a['preliminary_seniority_hold'] or a['preliminary_volunteer_or_parttime_hold'] or a['preliminary_clinical_or_licensed_hold']) else 'hold / manual exclusion review'
 if a['preliminary_route']=='quality candidate for parent review':qual.append(a)
# Create a fit-filtered shortlist with all broad adverts in separate source file.
json.dump({'checked_date':'2026-10-16','source':'CharityVillage','source_listing_pages':cv['listing_urls'],'listing_pages_captured':len(cv['listing_capture_status']),'unique_adverts':cv['listing_link_count'],'full_adverts_captured':cv['full_ad_capture_count'],'all_new_nonduplicate_broad_leads':cv['new_nonduplicate_leads'],'duplicates':cv['duplicates'],'out_of_scope':cv['out_of_scope'],'quality_candidate_count_before_requirement-review':len(qual),'quality_candidate_records':qual,'count_note':'Family/title and gross senior/volunteer/clinical hold screening only. Every candidate still requires live-status, full requirements, route, fit and driving/language/licensing checks.'},open(os.path.join(ROOT,'charityvillage_extraction.json'),'w'),ensure_ascii=False,indent=2)
# Main source coverage summary plus candidates/hard holds from all sources.
summary={'checked_date':'2026-10-16','coverage':{},'machine_candidate_total_before_eligibility':0,'quality_candidate_count_before_requirement_review':0,'seniority_or_other_holds':0,'duplicate_count':0,'scope_notes':'Source acquisition output; parent retains final eligibility and quality calls.'}
summary['coverage']['CharityVillage']={'listing_pages':len(cv['listing_capture_status']),'unique_ads':cv['listing_link_count'],'full_ad_captures':cv['full_ad_capture_count'],'nonduplicate_broad_leads':len(cv['new_nonduplicate_leads']),'family_title_candidates':len(qual)}
for source,file,keys,holdkey,dupkey in [
 ('GoodWork','goodwork_extraction.json','new_candidates','seniority_holds','duplicates'),
 ('WorkInNonProfits','workinnonprofits_extraction.json','candidate_adverts','seniority_holds','duplicates')]:
 x=json.load(open(os.path.join(ROOT,file))); candidates=x.get(keys,[]);holds=x.get(holdkey,[]);dups=x.get(dupkey,[])
 summary['coverage'][source]={'direct_postings':x.get('unique_posting_pages',x.get('advert_count')),'full_ad_captures':x.get('full_ad_capture_count',x.get('advert_count')),'new_candidate_records':len(candidates),'seniority_holds':len(holds),'duplicates':len(dups)}
 summary['machine_candidate_total_before_eligibility']+=len(candidates)
 summary['quality_candidate_count_before_requirement_review']+=len(candidates)
 summary['seniority_or_other_holds']+=len(holds)
 summary['duplicate_count']+=len(dups)
summary['machine_candidate_total_before_eligibility']+=len(qual)
summary['quality_candidate_count_before_requirement_review']+=len(qual)
summary['seniority_or_other_holds']+=len(cv['new_nonduplicate_leads'])-len(qual)
summary['duplicate_count']+=len(cv['duplicates'])
json.dump(summary,open(os.path.join(ROOT,'coverage_summary.json'),'w'),ensure_ascii=False,indent=2)
print(json.dumps(summary,ensure_ascii=False,indent=2))
