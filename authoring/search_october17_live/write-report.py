"""Render the retained human job review; performs no network or application action."""
from pathlib import Path
import json
from html import escape

root = Path(__file__).resolve().parents[2]
here = Path(__file__).resolve().parent
review = json.loads((here / 'review.json').read_text())
e = escape
evidence_url = ('https://github.com/daniel1990000/daniel-career-workbench/blob/'
                'a23176e6d2b1939f7af261f838c984cfb83d3795/authoring/'
                'Daniel_Spurr_Project_Instructions_v15.md')
intro = [
    'CAREER REVIEW: 17 OCTOBER 2026', review['shortfall'],
    review['applicationHistory'],
    'Full-time/employee advertising, hiring fit and NOC/CEC assessment are separate. '
    'No final NOC/CEC determination, new application PDFs, employer contact or submission.',
    'Candidate facts: retained current preferences/v15, without a new audit of the underlying coursework.',
]
text = '\n\n'.join(intro) + '\n\nRANKED OPTIONS\n'
cards = []
for r in review['ranked']:
    fields = [('Identity', f"{r['employer']} | {r['title']} | {r['requisition']} | posting {r['postingId']}"),
              ('Employer advert', r['url'])]
    fields += [(k.capitalize(), r[k]) for k in ['location', 'terms', 'pay', 'deadline',
               'required', 'preferred', 'biggestGap', 'decision', 'history', 'form', 'immigration']]
    fields += [('Evidence', '\n'.join(r['evidence'])), ('Retained source', r['source'])]
    text += '\n' + '\n'.join(f'{k}: {v}' for k, v in fields) + '\n'
    body = ''.join(f'<dt>{e(k.capitalize())}</dt><dd>{e(r[k])}</dd>' for k in
                   ['location', 'terms', 'pay', 'deadline', 'required', 'preferred',
                    'biggestGap', 'history', 'form', 'immigration'])
    evidence = ''.join(f'<li>{e(v)}</li>' for v in r['evidence'])
    cards.append(f'<article class="role"><p class="tag">Priority {r["rank"]} · '
                 f'{e(r["requisition"])} · {e(r["postingId"])}</p><h2>'
                 f'{e(r["employer"])}: {e(r["title"])}</h2><p>{e(r["decision"])}</p>'
                 f'<p><a href="{e(r["url"], quote=True)}">Read the employer advert</a></p>'
                 f'<dl>{body}</dl><h3>Your relevant evidence</h3><ul>{evidence}</ul></article>')
held = []
text += '\nCONDITIONAL / HELD\n'
for r in review['held']:
    text += f'\n{r["employer"]} | {r["title"]} | {r["requisition"]}\n{r["url"]}\n{r["decision"]}: {r["reason"]}\n'
    held.append(f'<li><p><a href="{e(r["url"], quote=True)}">{e(r["employer"])}: '
                f'{e(r["title"])}</a> ({e(r["requisition"])})</p><p>{e(r["reason"])}</p></li>')
text += '\nOTHER REVIEWED RESULTS\n'
excluded = []
for r in review['excludedAfterReview']:
    text += f'\n{r["role"]}: {r["reason"]}\n'
    excluded.append(f'<li><b>{e(r["role"])}</b>: {e(r["reason"])}</li>')
text += f'\nCandidate evidence reference: {evidence_url}\n'
occupation = review['occupationChecks']
text += '\nOCCUPATION / CEC CHECKS\n' + occupation['status'] + '\n' + occupation['rules'] + '\n'
text += '\n'.join(r['label'] + ': ' + r['url'] for r in occupation['references']) + '\n'
occupation_links = ' · '.join(f'<a href="{e(r["url"], quote=True)}">{e(r["label"])}</a>'
                              for r in occupation['references'])
scan = review['scan']
text += '\nFRESH SCAN\n' + scan['interpretation'] + '\n'
text += '\n'.join(b['name'] + ': ' + (b.get('error') or b.get('truncation_reason') or
                     'Zero postings returned; coverage unresolved') for b in scan['limits']) + '\n'
text += ('\nCoverage: integrated configured employer/ATS scan plus targeted manual employer, '
         'university, nonprofit, research, editorial and environmental searches. See the saved '
         'scanner report for completed source/error/cap counts and collection dates. '
         'Discovery candidates have not all received full-ad review. Final forms for ranked roles '
         'remain unverified. Browser history remains unknown.\n')
(here / 'SHORTLIST.txt').write_text(text)
(root / 'dist/job-review-october17.txt').write_text(text)
(root / 'dist/job-review-october17.json').write_text(json.dumps(review, ensure_ascii=False, indent=2) + '\n')
improvements = (root / 'ops/improvements/WORKFLOW-IMPROVEMENTS.txt').read_bytes()
(root / 'dist/workflow-improvements.txt').write_bytes(improvements)
page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>17 October job review | Daniel's career search</title>
<style>body{{font:17px/1.6 system-ui,sans-serif;color:#18343c;background:#f4f6f3;margin:0}}main{{max-width:920px;margin:auto;padding:32px 24px}}a{{color:#075a65}}h1,h2{{line-height:1.25}}.role{{background:white;border:1px solid #ccd5cf;border-radius:10px;padding:24px;margin:24px 0}}.tag{{font-size:14px;color:#4d6063}}dt{{font-weight:650;margin-top:14px}}dd{{margin:2px 0}}li{{margin-bottom:18px}}nav a{{margin-right:20px}}:focus-visible{{outline:3px solid #137785;outline-offset:4px}}@media(max-width:600px){{main{{padding:20px 14px}}.role{{padding:18px}}}}</style>
</head><body><main><nav><a href="workbench.html">Today</a><a href="career-ops.html">Discovery &amp; checks</a><a href="job-review-october17.txt" download>Download this review</a></nav>
<p class="tag">Employer adverts checked 17 October 2026</p><h1>Current job review</h1>
<p>{e(review['shortfall'])}</p><p>{e(review['applicationHistory'])}</p>
<p>These are options for review. Final application questions remain unverified. Check advertised terms and immigration questions separately; no final NOC/CEC determination has been made.</p>
{''.join(cards)}
<p><a href="{evidence_url}">Your retained evidence bank</a> · <a href="https://sciencedaniel.ca/wp-content/uploads/2025/04/PGTDissertation_CC_DanielSpurr.pdf">MSc dissertation</a></p>
<h2>Conditional and held</h2><ul>{''.join(held)}</ul>
<h2>Occupation and CEC checks</h2><p>{e(occupation['status'])}. {e(occupation['rules'])}</p><p>{occupation_links}</p>
<h2>Search coverage</h2><p>{e(scan['interpretation'])}</p><p>Source errors: University of Toronto (fetch failed); Ada (404). AECOM reached its cap. OnBoard/eSCRIBE, Quantcast, YLabs, Canon Canada and Wealthsimple returned zero postings; treat coverage as unresolved.</p>
<details><summary>Other reviewed results and reasons to stop effort</summary><ul>{''.join(excluded)}</ul></details>
<h2>Continuing workflow notes</h2><p><a href="workflow-improvements.txt" download>Download the improvement log</a>. Each entry records the observed problem, proposed refinement, status and completion check. We maintain this during authorized work; no background monitoring is running.</p>
<p><a href="career-ops-report.json">Saved scanner coverage and availability checks</a> · <a href="job-review-october17.json">Detailed review data</a></p>
<p>All prior application identities, documents and outcomes remain intact. No application, employer message or automation was started.</p>
</main></body></html>'''
(root / 'dist/job-review-october17.html').write_text(page)
print('Wrote source shortlist, published report files and improvement-log copy.')
