# 17 October employer-direct dashboard update

Source base: Sites version 32, commit 6c924749409835120f673c5277e4cfb9eca12a03. This update retains the existing project and all historical records, documents and browser tracking keys.

Nine new, deduplicated records have tailored resume and cover PDFs plus editable DOCX files: two user-selected WSP substantial stretches, four HDR/Stantec adjacent stretches, Toronto Hydro, Intact and Esri Canada. All nine remain conditional, NOC/TEER-unclassified and in the resolve-first scope. The dedicated October 17 view displays them without allowing the skilled-career filter to silently hide the selected WSP records. Prepared is not submitted.

The company-by-company coverage page preserves the research distinction between 81 additional employer groups (60 completed within their stated inventory scope, one catalogue source variation, 20 partial/blocked), 139 selected role/availability assessments, and three new conditional shortlist options. The earlier 16-consultancy coverage is separate. No complete-all-employers or fully-qualified-match claim is made.

Rebuild new data and coverage from retained JSON:

    python authoring/search_october17/build.py
    python authoring/search_october17/build_report.py

Run checks:

    node authoring/career-ops/test.mjs
    node authoring/search_october17/test.mjs

The existing Career Ops refresh was attempted with its saved October 16 catalogue capture. It reached 176 of 236 API tasks before the execution session ended on an automatic-review timeout; it did not write a final result. The existing dated October 16 scan remains intact. No partial results are claimed as a completed refresh. The new 81-company direct search is represented separately with its current source dates and evidence.

Application-pair ZIPs are assembled from five same-origin files in the browser, avoiding duplicate archive bytes near the host’s expanded-size limit. All historical downloads remain untouched. New PDF extraction, bounds, byte-level assets and ZIP round-trip checks pass; source workers visually reviewed the PDF pairs. Local browser preview cannot be reached by the cloud browser; standalone Chromium startup is blocked by runtime socket permissions. Live browser inspection should be attempted after deployment. No browser rendering is claimed from the DOM simulation tests.

The first packaging preflight exceeded the host limit by 1,357,824 bytes. A bounded lossless repack of 94 historical September 13 cover-letter PDFs saved 2,508,734 bytes. Every page retained identical extracted text, geometry and pixel-for-pixel 108-dpi rendering; filenames and original ZIP payloads remain intact. The proof records original/optimized SHA-256 values and rendering hashes. No document content was revised.

## IntuitionLabs follow-up, 17 October 2026

Base: published version 33, commit b694e2e98870a23d452a909d1c667c805c155804. One new record, uid 54699580952398837fec, adds Associate AI Specialist, Regulatory and Medical Writing (103) as a lower-priority adjacent stretch. Full advert reviewed at 04:58 UTC and retained at 05:01 UTC; recent graduates and zero years are expressly allowed. Degree acceptance, domain readiness, Canadian employee terms and meeting availability remain unconfirmed; NOC/TEER remains unclassified. No application or employer contact.

The independent factual check passed against two current source resumes. Both one-page PDFs were visually reviewed by the document author; the preparation-note English requirement was corrected to the employer’s “flawless” wording before integration. The PDF and DOCX bytes are copied unchanged from that reviewed bundle.

`intuitionlabs-input.json` and `intuitionlabs-official-advert.txt` retain the one-role addendum. The 81-employer ledger, its 139 assessments, both original CSVs and dated Career Ops scan remain unchanged. No whole-board refresh is claimed for this bounded integration. The coverage page and JSON label the later focused check separately. All nine existing October 17 records and all older statuses remain unchanged.

Final dashboard verification uses the existing simulated-DOM behavior tests and authenticated live-file retrieval. No browser rendering is claimed for this follow-up because this workspace has no available supported cloud preview browser. Both application PDFs were inspected visually.

The consolidated update also corrects the nine v33 cover letters to the retained v15 style: three short body paragraphs, 111–127 body words, employer-team Hi greeting and brief thanks. Their PDF/DOCX/TXT versions match; all original resume bytes, role records, filenames, notes and application statuses are preserved. `cover-style-correction-proof.json` retains hashes and the author’s visual-review results. `python authoring/search_october17/test_documents.py` checks all ten pairs’ one-page PDF bounds, cover paragraphs/length, exclusions, DOCX structure and nine unchanged original resumes.
