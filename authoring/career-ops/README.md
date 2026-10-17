# Career Ops integration

Selected MIT-licensed upstream modules are pinned at v1.35.0, commit `24745c5f8a6b2ee56d7c25176d05c4dfe97c5b3b`. `upstream.json` records file SHA-256 hashes, checked by the tests. The complete upstream application and candidate defaults are not installed. `js-yaml` is an authoring dependency required by the expanded provider code. No paid API, AI call, background schedule or credential was added.

## Refresh

From this Site checkout:

```sh
npm ci --ignore-scripts
node authoring/career-ops/refresh.mjs
node authoring/career-ops/test.mjs
```

Review outputs and publish through Sites. The web page reads saved results; opening it never launches a scan. Run only one authoring refresh at a time.

The scanner reads the dashboard, collects configured public sources, applies title/location filters, normalizes posting identities, detects duplicates and checks supported employer APIs. It emits `dist/career-ops-data.js`, `dist/career-ops-report.json` and dated evidence under `runs/`. It does not edit candidate documents, base application data or browser storage. Existing human screening annotations are joined by normalized URL; annotations do not promote a discovery to a qualified application.

The current configuration has 77 sources across nine used providers: Greenhouse, Lever, Ashby, BambooHR, iCIMS, SmartRecruiters, Workday, SuccessFactors and Job Bank Canada. Teamtailor support is vendored but unused. Upstream HTTP/SSRF guards are retained; collection uses bounded concurrency, timeouts and provider page caps. A Workday capture key includes the request body so paginated POST responses cannot overwrite one another.

For a partial acquisition or replay:

```sh
node authoring/career-ops/refresh.mjs --board-config path/to/config.json --discovery-only
node authoring/career-ops/refresh.mjs --scan-cache authoring/search_october06_full/boards.json
```

A cached replay reuses the dated provider capture but performs fresh vacancy API checks. Zero `discovery_requests` on a replay does not mean the earlier capture required no requests. The replay validates the configured source URLs against the capture.

## 6 October expanded search

The two acquisitions returned 20,809 normalized postings from 77 configured sources. These are coverage counts, not eligible jobs. The original pass surfaced 392 title/location candidates. Full-ad retrieval was attempted for 288; 287 complete source captures were obtained and one Broadridge advert remained blocked. CharityVillage supplied 200 listing links and 52 advert captures. Separate manual searches covered environmental, policy, research, editorial, public-sector and operational routes.

The finished batch contains 32 new dashboard records and 20 tailored document pairs, including the original five records/two pairs. The other records remain explicit holds. The screening ledger contains 452 decisions, distinguishing retrieved-requirement review from title/job-family triage. All 370 remaining machine candidates have an annotation. This does not mean every source posting was individually read or that a prepared document clears an unresolved requirement.

The final API run checked 87 existing/new supported records: 64 conclusive and 23 uncertain, with two duplicate groups. The dashboard now contains 867 records across the main and PR pages. The full report and downloadable index expose source dates, gaps, deadlines and coverage limits.

Important limits: AECOM hit its 5,000-posting safety cap. Ada returned a 404. Zero-return boards are unresolved, including University of Toronto, where separate manual research found adverts. Job Bank used ten keyword searches with a five-page cap per keyword; it is not an exhaustive national search. A current accessible advert may be older or no longer accepting submissions.

## Boundaries

- Current v15 candidate facts, evidence exclusions and the established document template remain authoritative. Never import upstream scoring, sponsorship gates, candidate defaults or application templates.
- Discovery is not eligibility. Read the complete advert before preparing an application. Upstream excerpts can be truncated. Do not infer TEER/CEC from titles or remote-Canada labels.
- `active` means the API returns the posting, not that a final submission succeeded. Inconclusive checks retain prior evidence. A returned advert previously closed is flagged for reopening verification.
- Normalized identity handles Workday requisitions and SmartRecruiters IDs across alternate slugs/locales. Supporting NOC/policy URLs cannot form duplicate groups. Different requisitions with similar titles are possible reposts, not automatically new hiring seats or automatically merged records.
- Application outcomes and browser keys remain unchanged. Vacancy closure never means an application was rejected. No application or email is sent by this integration.
- Review upstream updates before replacing pinned modules, run focused tests, and never replace this project's AGENTS.md with upstream instructions.

## Rebuilding this search's deliverables

`authoring/search_october06_full/` retains normalized source captures, full-ad evidence, curated records and preparation scripts. `build.py` generates the PDF pairs and record overlay from `curated.json`; `screen.py` writes the requirements-review ledger; `finish_screening.py` adds the final explicitly labelled title-triage pass; `finalize.py` builds the report and downloadable ZIP. After rebuilding records/screening, refresh the scanner with the saved capture so discovery and annotations reflect the current cohort. Review generated documents before publication.


## 16 October proxy runtime and new cohort

When this managed environment provides an HTTP proxy, run:

```sh
CAREER_OPS_TRUST_PROXY_EGRESS=1 node --import ./authoring/career-ops/proxy-runtime.mjs authoring/career-ops/refresh.mjs
```

The opt-in loader uses Undici 7's `EnvHttpProxyAgent` for Node 24 global fetch. This fixes vacancy API checks that otherwise bypassed the session proxy. Pinned vendor modules and their URL/SSRF guards are unchanged. The loader does nothing without the explicit flag and configured proxy. Undici 8 is incompatible with this Node runtime's global-fetch handler.

The 16 October acquisition returned 21,265 posting occurrences from the configured 77 sources; 281 additional ATS endpoints returned 6,822 occurrences. These overlap and are not unique eligible jobs. A saved-capture replay performs fresh API checks while retaining the acquisition date. The latest cohort adds 19 records and 16 tailored pairs, with three holds. Five closer options, ten conditional fits and one high stretch do not meet the requested 100 high-quality-new-role target; the shortfall is explicit in the website and downloadable summary.

`python authoring/search_october16/curate.py` and `python authoring/search_october16/build.py` rebuild the parent-reviewed cohort. Source JSON retains the retrieved full text, URLs and provenance. Redundant raw HTML, per-request mirrors and QA PNGs remain local and are ignored; selected-source evidence is also in the downloadable batch. Review depth is explicit in the 935-URL ledger. User-confirmed Excel PivotTables/VLOOKUP is included; carbon accounting is not claimed. Existing vacancy identities, application outcomes, storage keys and downloads are preserved.

Large JSON captures from this search are stored as lossless `.json.gz` files to satisfy the source repository's object-size limit. Before a saved-capture replay or rebuilding on a fresh checkout, restore them locally (the uncompressed counterparts are ignored):

```sh
python - <<'PY_RESTORE'
from pathlib import Path
import gzip
for p in Path('authoring').rglob('*.json.gz'):
    p.with_suffix('').write_bytes(gzip.decompress(p.read_bytes()))
PY_RESTORE
```

### Expanded immediate-income pass

After publishing the initial 19 career-route records, the same authorized search continued through official frontline employer boards. Eight Workday endpoints were tried; four returned adverts and four were unavailable (HTTP 422). The Walmart endpoint migrated from wd5 to wd504; canonical identity now follows tenant and requisition across shard changes. GTA filtering now explicitly includes Richmond Hill, Thornhill, Vaughan, Pickering, Ajax and Mississauga, consistent with Daniel’s confirmed scope.

257 complete additional adverts were retrieved. Country/worksite gates remove US Scarborough and other out-of-country hits; experience/licence gates remove optometrists, loss prevention, experienced coordinator and corporate roles. Only explicit entry routes are selected, with old pre-September ads held out. Repeated employer/duty-family/worksite postings are counted once rather than treating each requisition as an extra opportunity. The final expanded cohort contains 112 new records and 109 pairs: the original 19 career records (16 pairs) and 93 conditional income routes (93 pairs). Eight income adverts list full-time hours and most are part-time. After Daniel confirmed day/evening/weekend availability, standing and lifting up to 23 kg, 17 explicit overnight/early-start roles and their unpublished packets were removed. Thirty-six selected income adverts have stale pay figures below Ontario’s current $17.95 general minimum. These conditions are not cleared by document preparation.

`python authoring/search_october16/curate_income.py` then `python authoring/search_october16/build.py` rebuild the expanded packets and the 1,192-source-URL research ledger. `phase1-records.json` protects the first published cohort’s IDs, requisitions and download paths. Every new PDF is checked by extraction and bounds, with current sample renders inspected; browser QA remains unavailable. No application or message to an employer has been sent.

To stay within the 256 MiB deployment input limit, new income packs include the resume and cover as separate PDFs with editable text and notes. They do not duplicate those PDFs into a combined file, which those adverts do not request. All 16 previously published career combined PDFs and all legacy downloads remain intact.

The host limits both compressed input and expanded archive size to 256 MiB. Income pair ZIPs are built in the browser from their five same-origin files when requested; the full-batch ZIP remains downloadable. A ZIP round-trip test verifies each entry byte-for-byte. New income PDFs use lossless font-glyph subsetting and compressed PDF objects, with unchanged text verified before replacement and layout checked afterward. The unused, unlinked historical `.repair-tmp` file moved from `dist` to `authoring/archived_repair`; all normal legacy download URLs and application files remain available. Preflight checks cover compressed size and full expanded TAR size.

## Career Workbench checkpoint recovery

`refresh.mjs` now saves each completed board and canonical ATS availability task under its run directory. A lock prevents overlapping refreshes. On explicit `--resume EXACT_RUN_DIRECTORY`, unchanged completed results are reused with their original dates. Configuration, dashboard inputs, source capture and collector version must match. Errors remain recorded errors; rechecking failed sources belongs in a new run. Interrupted read-only requests without a saved result can repeat on explicit resume.

Keep the same `--board-config`, `--scan-cache` and `--discovery-only` arguments when resuming. Inspect `.refresh.lock/owner.json` and confirm the process is stopped before removing an interrupted owner's stale lock. A completed run is a no-op on resume, so it cannot overwrite a newer report. Native browser application records are not part of a source scan. The older 17 October interrupted run predates these checkpoints and cannot be resumed by inventing one.

`node --test authoring/career-ops/checkpoint.test.mjs authoring/career-ops/refresh-resume.test.mjs` checks dependency binding, lock ownership, active-peer settlement and the actual scanner's offline discovery resume. Tests make no source-network requests. Live interrupted availability recovery has not been exercised in this release.

Saved availability rows and overrides now have a SHA-256 binding checked before resume reuse. An altered result stops the run instead of being copied into the final report. This detects changed saved bytes; it is not independent authentication of a provider response. Collector code changes invalidate older in-progress checkpoints, so do not edit a checkpoint to force reuse after upgrading the scanner. Original check timestamps remain unchanged on valid resume.

## Discovery review and maintenance tools (17 October)

Start in the career checkout with `npm run startup`. It verifies the origin,
existing Site identity, required files and full Git history without network or
writes. If the checkout is absent, locate it before editing; otherwise clone
`https://github.com/daniel1990000/daniel-career-workbench.git` with full history.
The sales workbench is a different repository. Fetch/reconcile origin and sites
before maintenance and read AGENTS.md/NEXT.md. Run both upstream metadata checks;
review selectively, preserving per-file provenance.

Use bounded structured reads instead of text-searching monolithic data.js:

```sh
npm run records -- --query "MD Analytics" --limit 5 --excerpt 300
npm run records -- --uid 5ad7f215384453239cb6 --history
npm run records -- --key https://mdanalytics.bamboohr.com/careers/87 --history
```

`review-evidence.json` retains manual observations, separate gate states,
source-file hashes and explicit alias/repost relationships. `npm run
review:refresh` derives `dist/career-review-data.js` from that ledger, the saved
scan and earlier retained captures. Full refreshes call it after saving the scan.
It never rewrites the scan checkpoint, old UIDs, application outcomes or documents.
History indexing covers current dashboard vacancy URLs and older scanner
results/normalized boards when retained; it is bounded source coverage, not proof
of no earlier application. Similar employer/title across different requisitions
is a possible repost. Verified aliases link records without merging identities.

The default discovery view shows career-route titles. Separate views retain broad
matches outside scope or needing scope review. These are triage filters, not a
qualification/employee-terms judgement. The reviewed-leads/holds tab keeps advert
access, final form, explicit deadlines, requirements, employee duration and NOC
questions independent. Exact timed deadlines use an ISO timestamp with timezone;
a day-only deadline stays day-only. API active cannot erase an observed hold.
The page ignores stale review annotations when the saved scan date changes.
Unknown requirements, form questions and classification remain unresolved.

For a permitted saved public HTTP 200 HTML response, run:

```sh
node authoring/career-ops/embedded-advert.mjs CAPTURE.html METADATA.json OUTPUT.json
```

Metadata must contain url, capturedAt and httpStatus. The extractor parses only
public __NEXT_DATA__.props.pageProps.jobData, keeps an allowlist of vacancy fields
and the raw response hash, and drops session/apply flags. No script, fetch,
sign-in or submission is executed. It rejects 403/error captures and missing
complete advert fields. It does not verify final questions or override any source
restriction. Keep original permitted captures for audit; test fixtures synthesized
from retained vacancy fields are labelled as such, never fresh employer checks.

Run `npm test`, review source bindings and generate the committed deployment
archive with `python authoring/workbench/package-site.py --out /tmp/career-site.tar.gz`.
The archive guard checks every static Git blob and both 256 MiB limits. The
expanded archive is close to its limit; do not remove historical downloads to make
room. Record package/validation/publication receipts and refresh the downloadable
improvement log with authoring/search_october17_live/write-report.py.
