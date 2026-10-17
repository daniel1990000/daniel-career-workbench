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
