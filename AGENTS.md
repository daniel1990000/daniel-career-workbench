# Career dashboard authoring rules

During authorized work, keep `ops/improvements/WORKFLOW-IMPROVEMENTS.txt` current.
Record observed workflow/process problems, evidence, proposed refinements,
priority and a concrete completion check. Deduplicate existing entries and retain
their status/history. Capture ideas as they arise and update the log at handover;
implement safe scoped refinements when Daniel requests improvements, and record
evidence-dependent work as held. During discovery, keep the search moving and
do not imply an unimplemented proposal is complete. Do not enable unattended monitoring.
When publishing a job review, refresh its downloadable improvement-log copy
from that source file (the current report generator does this).

This is the independent Career Workbench repository, based on Career Search v34.
Run `npm run startup` to check repository/Site identity and full history. Start
with README.md, NEXT.md and ops/upstream-lock.json. Check newer Workbench
releases with `npm run upstream:check`; follow ops/UPDATES.md. Port applicable
fixes selectively. Never merge the sales app tree or import its candidate defaults.
The native Site and private GitHub repository should carry the same source commit.
Verify current native source before publication and reconcile newer edits first.

Run `npm test` for career changes. Existing historical source commits are used by
preservation tests; retain native Git history when mirroring the repository.
The live dashboard is static. Saved scans are dated snapshots. Browser application
records remain in the existing storage keys; a checkout cannot read those records.
Use the Today page's handoff for a queue that includes browser application status.
CLI handoffs explicitly lack that browser history and must not imply no prior
submission. Do not submit applications or contact employers without instructions.

Workbench v30 lessons: keep code responsible for exact IDs, hashes, deadlines,
deduplication, scope binding and serialization. Use bounded language work only
from retained facts. Missing evidence requires a check or a hold. Stronger models
cannot supply missing facts. Reuse unchanged source evidence with dates and hashes;
never silently replace contradictions with summaries. Read truncated inputs in
bounded portions and reconcile uncertain writes through readback before retrying.

Every new or revised application requires independent factual review and visual
inspection of every actual generated PDF page. Record author, independent reviewer,
receipt ID, vacancy UID, original candidate/vacancy evidence references, exact PDF
SHA-256, actual page count and pdfPagesInspected=[1..N], with passed factual/visual
statuses. `python authoring/workbench/verify-artifact.py PDF RECEIPT.json` checks
bindings and coverage, not the truth of an inspection claim. Rendering is not review.
Preserve historical documents; this release does not retroactively certify them.
Keep the existing v15 template and evidence rules authoritative.

Measure complete session effort including source checks, waiting, retries and
corrections. Local timings, packet bytes and model names do not establish token,
dollar or overall speed savings. Unknown usage/cost remains unknown. No provider,
automatic routing, unattended search or schedule is implied by this repository.

Read authoring/current_preferences.md and authoring/Daniel_Spurr_Project_Instructions_v15.md before preparing or editing applications. The full v15 rules supersede v14 and all historical generators.

Exclude all prior retail, fast-food, bar, hospitality, cinema and casual service employment from resumes, cover letters and candidate-fit evidence. This includes KFC, Tesco, Cineplex, XOYO, Wetherspoons, Superdrug, Tim Hortons, Wendy's and admissions/ticketing work. Never anonymously reuse excluded work as customer-service experience, stock handling, payments or shift work. Actual freelance client communication belongs with the business website projects.

Lead with relevant paid AI evaluation/senior review, business education, research and applied AI/client projects. Graduate operations trainees need a business/analytical entry pitch, not a retail-support profile. Do not invent staff supervision, plant or safety experience.

Historical bulk generators and old copy are superseded. Use corrected editable_content.json as the current source for revised packets. Before delivering, check PDF extraction and source content for exclusions, inspect rendering and check role-specific relevance. Preserve vacancy IDs and application outcomes. Update matching downloads, duplicate records and batch ZIPs together. A cleanup is not a new full vacancy audit.

For requested job discovery or availability refreshes, use the integrated Career Ops command and boundaries in authoring/career-ops/README.md: `node authoring/career-ops/refresh.mjs`, then `node authoring/career-ops/test.mjs`, review outputs, and publish through Sites. The website shows saved scan results, not an unattended service. Read the full advert before promoting a discovery to a qualified role or preparing documents. Preserve all application identities and browser records. Supporting NOC/policy links are not duplicate vacancy identities. Do not install upstream candidate defaults or replace the v15 template and evidence rules.

Before making speed claims, read ops/benchmark-20261017/PROTOCOL.md and REPORT.md.
Use `npm run benchmark` for paired retained-input scanner measurements and
`npm run test:quality` for handoff completeness and recovery integrity. Keep the
injected fixture delay, real child-command overhead, repeated work and unmeasured
human/model work distinct. Preserve earlier failures and all factual comparisons.
Canonical ATS aliases may compare by vacancy identity; different requisitions,
results, reasons, requirements and evidence must remain distinct. A field-preservation
pass does not establish factual accuracy, visual approval or hiring success.

Connected preparation: read authoring/workbench/README-preparation.md and ops/ai-job-search-integration/REPORT.md. ai-job-search is pinned at 407dc34a2c4951e4ea3b047eaccdf2e4081a139a; its candidate defaults, numeric fit weights and templates are excluded. Browser preparation uses a separate versioned store. Keep application outcomes, source holds, actual submitted versions and personal notes separate. Use local prepare:result for exact artifact checks before browser import. A metadata receipt does not prove inspection. The three-case cohort remains held, with unknown browser history and no new application PDFs.

Discovery improvements released after the 17 October search: use `npm run records -- --query TEXT --limit 20` for bounded structured checks, `npm run review:refresh` after source/evidence changes, and the reviewed-leads/holds and career-scope views on `/career-ops.html`. The review layer retains source dates and hashes; it does not replace the completed scan or infer submission history. `authoring/career-ops/embedded-advert.mjs` reads permitted saved HTTP 200 public HTML only. A restricted or failed source stays unresolved. Use `authoring/workbench/package-site.py --out /tmp/career-site.tar.gz` after committing the exact source to verify all runtime Git blobs and compressed/expanded 256 MiB limits. Retain historical downloads.
