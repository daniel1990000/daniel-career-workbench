from pathlib import Path
R=Path(__file__).resolve().parents[1]
p=R/'authoring/build_september22.py';s=p.read_text().replace("'wave3','resources']","'wave3','resources','fifo']").replace("'resources-exclusions']","'resources-exclusions','fifo-exclusions']")
s=s.replace(" score=math.floor(.6*fit", " practical=max(0,min(100,int(r.get('practicalScore',practical))))\n score=math.floor(.6*fit")
s=s.replace(" # Restore a deliberately", " j['transport']=r.get('transport')\n j['access_blocked']=bool(r.get('access_blocked'))\n j['blue_collar']=j['blue_collar'] or bool(r.get('blueCollar'))\n # Restore a deliberately")
p.write_text(s)
p=R/'dist/app.js';s=p.read_text();s=s.replace("view:['resources'","view:['fifo','resources'")
s=s.replace("const available=j=>!applied(j)","const available=j=>!j.access_blocked&&!applied(j)")
s=s.replace("j.raw_research?._sector==='resources'","['resources','fifo'].includes(j.raw_research?._sector)")
s=s.replace("['wave2','wave3','resources']","['wave2','wave3','resources','fifo']")
s=s.replace("function baseRows(){", "function baseRows(){\n if(state.view==='fifo')return (D.expansion||[]).filter(j=>j.transport?.category==='ontario'&&available(j));")
s=s.replace("const done=noFilters&&['resources'","const done=noFilters&&['fifo','resources'")
s=s.replace("const counts={resources:","const counts={fifo:(D.expansion||[]).filter(j=>j.transport?.category==='ontario'&&available(j)).length,resources:")
s=s.replace("  resources:['Mining & natural resources','Mine laboratories, geochemistry, resource-sector communications and environmental support. Scores reflect your evidence and practical barriers. Read transport and training conditions before applying. Rotational camp work does not necessarily include flights from Toronto.'],", "  fifo:['Camp routes from Markham','Ontario pickup comes first. These two adverts provide the last leg to the lodge, not confirmed door-to-door travel from Markham. Your KFC experience is relevant. Both remain conditional on travel arrangements and cook-versus-helper duties; TEER 0–3 is not yet confirmed.'],\n  resources:['Mining, resources & camp support','Includes Ontario camp routes, explicitly labelled western connections, and local resource-sector work. Six earlier SGS leads are excluded from actionable lists because a no-driving route from Markham was not established. They remain in All reviewed and Screening decisions.'],")
start=s.index("  fresh:['New on 23 September'");end=s.index('\n',start)
s=s[:start]+"  fresh:['New on 23 September','Additional adverts across mining, camp support, marketing, climate, office, property, pharmacy, retail and food service. Access-blocked records are excluded here. Verify first identifies a real gap or an unchecked condition; no application has been submitted.'],"+s[end:]
s=s.replace("${j.missing_attachment?", "${j.transport?`<p class=\"access-note\"><strong>${esc(j.transport.label)}</strong><br>${esc(j.transport.gateway||j.transport.journey)}</p>`:''}${j.missing_attachment?")
s=s.replace("<div class=\"detail-body\">${j.priority_score", "<div class=\"detail-body\">${transportDetail(j)}${j.priority_score")
s=s.replace("function openDetail(uid){", """function transportDetail(j){
 const t=j.transport;if(!t)return '';
 return `<section class="travel-summary"><h3>${esc(t.label)}</h3>${j.access_blocked?'<p><strong>Excluded from actionable lists. Your application history is preserved.</strong></p>':''}${fact('Journey from Markham',t.journey)}${fact('Employer transport',t.employer_leg)}${fact('Costs still yours or unresolved',t.costs)}${fact('Driving licence',t.licence)}${fact('Camp and rotation',[t.camp,t.rotation].filter(Boolean).join(' '))}${fact('Questions to resolve before accepting',t.questions)}${(t.links||[]).filter(l=>safeURL(l.url)).map(l=>`<p><a href="${safeURL(l.url)}" target="_blank" rel="noopener noreferrer">${esc(l.label)} ↗</a></p>`).join('')}</section>`;
}
function openDetail(uid){""")
s=s.replace("$('view-help').textContent=help;", "$('view-help').textContent=help;\n $('access-review').hidden=!['fifo','resources'].includes(state.view);")
p.write_text(s)
p=R/'dist/index.html';s=p.read_text().replace('<button class="nav-item" data-view="resources">','<button class="nav-item" data-view="fifo"><span>Camp routes from Markham</span><b id="nav-fifo">0</b></button>\n      <button class="nav-item" data-view="resources">');s=s.replace('Mining &amp; natural resources','Mining, resources &amp; camp support')
s=s.replace('<p class="view-help" id="view-help"></p>', '''<p class="view-help" id="view-help"></p>
      <section id="access-review" class="access-review" hidden aria-label="Markham transport review">
        <p><strong>Start with Ontario pickup.</strong> The Cochrane route has a coach option through North Bay; Geraldton has a Toronto–Thunder Bay flight option. Ask about the travel allowance, exact pickup, room and meals. No fully funded Markham-to-camp package is confirmed.</p>
        <details><summary>What was checked, and why the list is smaller</summary><p>Screened current title lists containing 599 Dexterra and 414 Sodexo postings, then inspected relevant adverts alongside mining employers and Aramark. Catalog totals are search coverage, not suitable jobs. Many remote roles require a licence, trade certification or previous camp experience.</p><p>Four new conditional records were added. The three cook/prep adverts remain TEER unknown because cooking and helper duties can classify differently. Six earlier SGS records are now excluded from actionable lists. Western pickups are labelled separately; travel from Ontario is not assumed paid.</p><p><button class="text-button" data-view="audit">Read the individual screening decisions</button> · <button class="text-button" data-view="checked">See all reviewed records</button></p></details>
      </section>''')
p.write_text(s)
p=R/'dist/styles.css'
if not p.exists():
 p=next((R/'dist').glob('*.css'))
s=p.read_text()+'''\n/* Evidence-based access labels, kept prominent on narrow screens. */
.access-note{font-size:.84rem;line-height:1.55;color:var(--ink,#20342d);padding:9px 11px;border-left:3px solid #9d7851;background:#f4efe5;border-radius:3px;max-width:65ch}
.access-review{padding:14px 18px;margin:16px 0;background:#f4efe5;border:1px solid #d9cebb;border-radius:10px;line-height:1.6}
.access-review[hidden]{display:none}.access-review p{margin:5px 0 10px}.access-review summary{cursor:pointer;font-weight:600}
.travel-summary{padding:16px;border:1px solid #d9cebb;background:#faf7f0;border-radius:10px;margin-bottom:20px}.travel-summary .detail-section{margin-top:16px}
''';p.write_text(s)
