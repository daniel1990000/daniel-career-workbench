from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1];DIST=ROOT/'dist'
p=DIST/'app.js';s=p.read_text()
s=s.replace('...(D.weekend||[])];','...(D.weekend||[]),...(D.blue||[])];',1)
s=s.replace("view:['weekend','pending'","view:['blue','weekend','pending'",1)
s=s.replace("function baseRows(){","function baseRows(){\n if(state.view==='blue')return (D.blue||[]).filter(available);",1)
s=s.replace("['weekend','pending','imports','sept17'].includes", "['blue','weekend','pending','imports','sept17'].includes")
s=s.replace('const counts={done:', 'const counts={blue:(D.blue||[]).filter(available).length,done:',1)
s=s.replace('const titles={','const titles={\n  blue:[\'Blue-collar roles\',\'Seven roles in Toronto and Markham, checked 19 September. Previous experience is optional or no minimum is stated; equipment training is still a gap. Polytainers has possible TEER 3 duties; the other roles are income options, not confirmed PR routes. Covers are 91–99 words.\'],',1)
s=s.replace("const [title,help]=titles[state.view];", "document.querySelectorAll('.dashboard-switch a').forEach(a=>{const active=a.getAttribute('href')===(state.view==='blue'?'index.html?view=blue':'index.html');if(active)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current');});\n const [title,help]=titles[state.view];",1)
s=s.replace("${fact('TEER assessment',j.teer_note)}", "${fact('TEER assessment',j.teer_note)}${safeURL(j.teer_source)?`<p><a href=\"${safeURL(j.teer_source)}\" target=\"_blank\" rel=\"noopener noreferrer\">Official occupation / eligibility source ↗</a></p>`:''}${safeURL(j.alternate_url)?`<p><a href=\"${safeURL(j.alternate_url)}\" target=\"_blank\" rel=\"noopener noreferrer\">Alternative night-shift advert ↗</a></p>`:''}")
s=s.replace("${esc(j.source_status||j.status_reason||'Earlier record')}</span>", "${esc(j.source_status||j.status_reason||'Earlier record')}</span>${j.kind==='blue'?`<p class=\"metadata\">${j.teer_source&&j.teer_source.includes('CPV=73401')?'Possible TEER 3 · confirm duties':'Income option · TEER 0–3 unconfirmed'}</p>`:''}")
p.write_text(s)
for name in ['index.html','pr.html']:
 p=DIST/name;s=p.read_text()
 anchor='<nav class="dashboard-switch"'
 start=s.index(anchor);end=s.index('</nav>',start)
 s=s[:end]+'<a href="index.html?view=blue">Blue-collar</a>'+s[end:]
 if name=='index.html':
  s=s.replace('<nav class="main-nav" aria-label="Dashboard views">','<nav class="main-nav" aria-label="Dashboard views">\n      <button class="nav-item" data-view="blue"><span>Blue-collar roles</span><b id="nav-blue">7</b></button>',1)
  s=s.replace('<div class="downloads">','<div class="downloads"><a href="Daniel_Spurr_Blue_Collar_Applications_2026-09-19.zip" class="button" download>7 blue-collar application pairs</a>',1)
  s=s.replace('<option value="extra">','<option value="blue">Blue-collar: folders 220–226</option><option value="extra">',1)
  s=s.replace('<article><h3>58 weekend application pairs.</h3>','<article><h3>58 career + 7 blue-collar pairs.</h3><p>Select Blue-collar for the seven new entries, folders 220–226. They have a separate download and also appear in To apply. <a href="blue_collar_2026-09-19/README.md">Read the blue-collar index</a>.</p>',1)
 p.write_text(s)
p=DIST/'pr.css';p.write_text(p.read_text()+'\n@media(max-width:900px){.dashboard-switch{flex-wrap:wrap;width:auto}.dashboard-switch a{flex:1 1 auto}}\n')
# Preserve the original nine screening findings locally, correcting an employer-only duplicate error.
source=Path('/workspace/scratch/176f72534896/work/blue_search/blue_exclusions.json')
excluded=json.loads(source.read_text())
excluded=[x for x in excluded if x['employer']!='Amphenol Canada']
excluded+= [dict(employer=a,title=b,reason=c) for a,b,c in [
 ('Giesecke+Devrient','Machine Operator — Mailing & Insertion','Requires 1–2 years running inserters.'),
 ('D7Group','Apprentice Fire Sprinkler Fitter','Requires completed Level 1 schooling, documented apprentice hours and a driving licence.'),
 ('Coastal Reign','Screen Printing Press Operator','Requires two years of screen-printing experience.'),
 ('Stormtech','DC Machine Operator / Material Handler','Requires existing forklift operator licence.'),
 ('Give and Go','Machine Operator 1','Requires one year of manufacturing machine-operation experience.'),
 ('Cascades','General Assistant Operator','Requires five years of manufacturing/industrial experience.'),
 ('Qualified Metal Fabricators','Machine Operator — Metalworking','Requires one to two years of experience; an apply entry point was not verified.'),
 ('Dart Container','Blank Press Operator','Requires tool proficiency, mechanical troubleshooting and handling dies; these skills are not established. Not added despite attractive pay.')]]
(ROOT/'authoring/blue_screening_september19.json').write_text(json.dumps(excluded,indent=2)+'\n')
print('Blue view and source links added; 58 weekend records preserved.')
