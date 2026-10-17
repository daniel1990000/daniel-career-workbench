Build a complete career workflow around the existing dashboard: **discover → assess → prepare → review → track → interview → learn**. Adapt the useful parts of `ai-job-search`, while preserving v15 rules, existing documents, application identities, browser history and holds.

The application remains owner-private. Searches and AI preparation are explicitly initiated; opening the dashboard does not run them. No applications or employer messages will be sent during implementation or testing.

1. **Establish the integration baseline**

   - Reconcile the current GitHub and native Site source with deployed v36.
   - Pin `ai-job-search` to reviewed commit `407dc34a2c4951e4ea3b047eaccdf2e4081a139a`.
   - Record adopted files, modifications, upstream hashes, dependencies and MIT attribution.
   - Establish separate update checks for the sales Workbench and `ai-job-search`; review updates selectively.
   - Run the existing regression suite before changes and retain the baseline results.

   **Deliverables:** integration plan, upstream adoption manifest, baseline receipts and a reproducible development setup.

2. **Create the shared evidence and preparation model**

   This becomes the foundation for applications, interviews and skill-gap analysis.

   Each vacancy retains its existing UID and requisition identity. Its preparation record contains:

   - Original advert and application-route references, capture dates and hashes.
   - Essential and preferred requirements, preserving the employer’s wording.
   - Candidate evidence references and the exact claim each supports.
   - Separate checks for qualifications, location, employee terms, authorization and NOC/CEC questions.
   - Supported, partially supported, missing and unresolved requirements.
   - Documents, versions, review receipts, next actions and measured effort.

   Candidate evidence will reference the authoritative v15 material and original sources. It will distinguish academic work, paid work, independent projects and user-confirmed facts. Discovering a technology in a repository will not establish Daniel’s proficiency.

   Add preparation states such as **needs evidence**, **held**, **ready to draft**, **drafted**, **changes requested** and **review passed**. These remain separate from Submitted, Interviewing and other application outcomes.

   **Storage decisions:**
   
   - Preserve existing application storage keys.
   - Put new browser preparation state in a separately versioned store keyed by vacancy UID.
   - Extend backup/export controls to cover it without breaking existing backups.
   - Keep raw research, profiling output and temporary artifacts outside the published bundle.
   - Add a compatible handoff format carrying history provenance and selected application status. Private notes stay excluded by default.
   - Keep CLI history explicitly unknown unless a browser export is supplied.

   **Acceptance:** export/import round trips preserve records; malformed imports and conflicting updates cannot silently overwrite outcomes or clear holds.

3. **Investigate uninterrupted-scan overhead**

   Profile the real scanner before changing its persistence strategy.

   Measure:

   - Startup and dashboard loading.
   - Input hashing and capture parsing.
   - Discovery and identity processing.
   - Checkpoint serialization, bytes written and disk time.
   - Availability checks and final output generation.

   The leading hypothesis is repeated serialization of the entire growing checkpoint after each completed check. Also investigate reading the same capture for hashing and parsing.

   Start with the smallest effective change. If whole-checkpoint rewrites dominate, trial atomic per-result persistence with a compact manifest. Every completed result must retain its integrity binding and original observation date. Preserve locks, explicit resume, changed-input rejection and completed-run publication rules.

   Extend the benchmark with an explicit pinned v36 arm. Run five alternating trials per arm and scenario for v34, v35, v36 and the candidate: **40 command comparisons**, covering uninterrupted execution and interruption plus recovery.

   **Acceptance:** complete semantic parity, no repeated persisted checks in the controlled interruption, and rejection of corrupted or incompatible checkpoints. Keep an optimization only when its measured benefit justifies its complexity. Report regressions openly.

4. **Build the application preparation workspace**

   Adapt upstream `/apply`, `/rank`, application-form guidance and reviewer feedback into the existing dashboard.

   Each role gets one preparation workspace containing:

   | Area | Behaviour |
   |---|---|
   | Vacancy | Full-advert reference, freshness, deadline and application route |
   | Requirements | Evidence mapping, gaps and unresolved eligibility questions |
   | Research | Reusable, dated employer facts with original sources |
   | Documents | Existing files, proposed revisions and version history |
   | Form answers | Exact questions, supported answers and measured word/character counts |
   | Review | Factual findings, proposed corrections and artifact checks |
   | Next action | The specific remaining task or hold |

   Drafting will use a compact packet containing only relevant verified material. Company research can reuse unchanged sources, but a cached summary cannot independently verify a claim.

   Reviewer feedback will identify exact proposed changes and their reasons. Applying feedback must not silently introduce unsupported claims or overwrite a newer draft.

   Preparation runs through Codex and local authoring commands. Dashboard controls export preparation requests and import validated results; they will not imply an installed AI service.

   **Acceptance:** a complete preparation request can leave the browser, be processed, and return to the exact vacancy without changing submission status or unrelated records.

5. **Strengthen document production and review**

   Trial upstream `verify_pdf.py` and `verify_layout.py` on representative v15 documents before integrating them.

   Adopt useful checks for:

   - Extractable text and expected page count.
   - Missing required content and problematic date extraction.
   - Text outside page boundaries, footer collisions and awkward page breaks.
   - Excluded employment, unsupported claims and inconsistent dates.
   - Consistency across resume, letter and application-form answers.

   Calibrate layout rules to the existing template. Do not impose upstream moderncv geometry, two-page defaults or letter style.

   Preserve the existing independent-review requirement. Every new or revised PDF needs factual review and visual inspection of every actual page, recorded against its exact hash. Automated checks cannot certify that inspection.

   For accepted revisions, update linked editable sources, downloads, duplicate vacancy references and relevant ZIPs together while retaining historical versions.

   **Acceptance:** defective artifacts fail the relevant checks; historical documents remain unchanged; a review receipt becomes invalid when its PDF changes.

6. **Run the measured application-preparation cohort**

   Once the preparation workflow works, test it on **three vacancies**:

   - Two potentially suitable roles selected from the current queue.
   - One held role to test whether the workflow identifies the blocker and stops unnecessary drafting.

   Final selection depends on current employer evidence and application history. Do not force two completed applications if the facts support fewer.

   Record the full session:

   - Source collection and accessibility problems.
   - Evidence reuse and new checks.
   - Drafting, factual review and page inspection.
   - Waiting, retries, corrections and rework.
   - Final acceptance or the documented reason for a hold.
   - Available usage receipts; unknown tokens and costs remain unknown.

   Keep software replay comparisons separate from actual preparation effort. A three-case cohort will provide operational observations, not a statistically reliable speed or hiring claim. If browser history is unavailable, report that limitation and retain the repeat-application check.

   **Deliverables:** case records, accepted artifacts where justified, review receipts and a measured report including blocked cases.

7. **Add interview preparation and a reusable example bank**

   Adapt upstream `/interview` to use the exact vacancy and, where known, the actual submitted document versions.

   Produce:

   - Stage-specific preparation for screens, technical interviews and later rounds.
   - Likely questions tied to duties, gaps and earlier interview feedback.
   - Supported examples structured around situation, task, action and result.
   - Honest responses where experience is missing.
   - Verified company context and useful questions to ask.
   - A consistency check against application claims.
   - An optional Codex mock-interview handoff.

   Missing submitted documents will be labelled; the latest draft will not automatically be treated as what the employer received. New facts from practice remain proposed evidence until supported or confirmed.

   **Acceptance:** preparation for one requisition cannot accidentally use another role’s documents, and interview coaching cannot manufacture examples or results.

8. **Add skill-gap and portfolio development**

   Adapt upstream `/upskill` and the useful evidence-discovery parts of `/expand`.

   - Aggregate explicit requirements and recorded gaps across distinct, relevant vacancies.
   - Show required versus preferred skills and the number of roles contributing.
   - Separate learning gaps from missing evidence, credentials and experience requirements.
   - Link every finding to its source vacancies.
   - Recommend a short, ordered learning plan with checked resources and practical portfolio exercises.
   - Preserve proficiency levels: introductory exposure does not satisfy professional experience.
   - Review existing projects for overlooked evidence without inferring ownership or unaided coding ability.

   Avoid importing upstream numeric fit weighting or guessing requirements from titles. Learning completion does not automatically clear a vacancy hold.

   **Acceptance:** duplicate postings do not inflate demand, unsupported inferred skills do not become candidate facts, and each recommendation has a traceable reason.

9. **Improve discovery and prioritization**

   Evaluate additional upstream sources through bounded trials.

   - Trial FreeHire for distinct Canadian vacancies relevant to the current career tracks.
   - Review LinkedIn’s connector against applicable access restrictions; support manual link or advert ingestion where automated collection is unsuitable.
   - Keep current employer/ATS sources authoritative for availability and final requirements.
   - Add adapters to Career Ops rather than creating a second scanner.
   - Preserve source restrictions, uncertainty, capture dates and provenance.
   - Measure useful unique leads, duplicates, source failures and review effort.

   Adapt upstream ranking into an explainable queue based on scope, deadlines, supported fit, unresolved requirements and existing history. Keep selected WSP stretches visible with their holds.

   **Acceptance:** retain a connector only if it adds useful coverage or reduces work. More scraped postings alone do not count as success.

10. **Add progress and outcome analysis**

   Adapt `/outcome` and `/html-report` into the existing browser tracker.

   - Show submissions, screens, interviews, offers and recorded outcomes.
   - Separate prepared documents, submitted applications, closed vacancies and employer rejections.
   - Display missing dates and unknown outcomes explicitly.
   - Summarize preparation effort and recorded revision counts.
   - Surface existing due tasks and applications worth reviewing for an update.
   - Link interview feedback to the next preparation round.

   Follow-up drafting can be supported as an explicitly initiated preparation task. Drafting never records a message as sent. Silence never automatically becomes rejection.

   **Acceptance:** statistics use clearly stated denominators and actual browser records. Source-only views cannot invent application history or explain rejection causes.

11. **Validate and release in manageable increments**

   Release order:

   | Increment | Included |
   |---|---|
   | Foundation | Evidence schemas, compatible handoffs and measured scanner changes |
   | Preparation | Role workspace, research reuse, form answers, document checks and cohort |
   | Development | Interview preparation, example bank and skill-gap analysis |
   | Coverage and insight | Retained discovery adapters, prioritization and outcome views |

   For each increment:

   - Run affected tests plus the required career regression suite.
   - Check historical-file preservation, browser-record compatibility and hold retention.
   - Test hostile advert text, unsafe links, malformed imports and stale results.
   - Verify desktop/mobile usability and keyboard access with supported browser tooling when available; disclose unavailable rendering verification.
   - Synchronize the same tested source commit to GitHub and native Sites.
   - Preserve owner-only access and disabled automation.
   - Verify publication and retain release/readback receipts.

   The deployment archive is already close to its expanded-size limit. Keep tooling and research out of `dist`, measure archive size before publication, and preserve existing downloads. If documents require more capacity, plan a separately tested private-storage change with stable download links before exceeding the limit.

12. **Keep the integration maintainable**

   Document the workflow in `AGENTS.md`, `NEXT.md`, the handover and release receipts. Provide focused commands for preparation packets, artifact checks, interview packets, gap reports and benchmarks.

   Retain a clear upstream adoption ledger:

   - **Adapt:** preparation, evidence mapping, review feedback, form answers, interviews, learning analysis and outcome reporting.
   - **Trial:** PDF tools and relevant discovery connectors.
   - **Keep existing equivalents:** vacancy identity, browser tracking, recovery safeguards and v15 templates.
   - **Defer:** Gmail/Notion synchronization, paid model services, unattended schedules and alternative document templates. These add separate connections or workflows without being necessary for this implementation.

The completion criteria are a usable connected workflow, preserved history and safeguards, validated artifacts, and honest measurements of where work became easier or faster.