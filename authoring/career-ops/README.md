# Career Ops integration

Selected upstream code is pinned in `vendor/`; `upstream.json` records its Git commit and SHA-256 hashes. MIT attribution is retained. The complete upstream application is not installed. There are no new npm dependencies, AI provider calls, subscriptions, background tasks or credentials.

## Refresh

From the Site checkout:

```sh
node authoring/career-ops/refresh.mjs
node authoring/career-ops/test.mjs
```

Then use the normal Sites source/version publication workflow. Opening the web page reads the saved results; it does not launch the scanner.

The refresh reads existing records and availability evidence, scans the Greenhouse/Lever boards in `config.json`, checks supported non-LinkedIn employer posting APIs and emits `dist/career-ops-data.js` plus `dist/career-ops-report.json`. It saves source captures and per-posting filter decisions under `runs/`. It never modifies `dist/data.js`, `dist/pr-data.js`, baseline audit files, PDFs, ZIPs or browser storage. Run from one authoring session at a time.

The first run reused the successful 22-board trial capture rather than sending the same discovery requests again. Its original capture contains 800 provider-normalized postings. Later runs save raw board API responses as well. Capture timestamps belong to the observation, not the time a future agent reads the file.

## Boundaries

- Candidate facts and all document preparation remain governed by the dashboard's v15 instructions and selected resume template. No Career Ops default candidate profile, scoring, sponsorship gate, template or job-family assumptions are imported.
- The discovery inbox contains title/location candidates, not qualified applications. Review the complete posting, including licence, language, degree, experience, employment and location requirements. Never infer TEER or CEC eligibility from title/location.
- The configured employer list is recovered from existing posting links and leans toward technology firms. Continue separate environmental, research, editorial and government searches. An empty board can mean a migration; it does not close its historical postings.
- `active` means the API returned/listed the posting; final submission remains untested. An inconclusive check leaves earlier evidence intact and adds an explanatory note. A newly returned posting previously marked expired becomes unverified pending a reopening check. Only conclusive upstream API closure signals change availability to expired.
- Duplicate detection uses primary advert/application URLs and known job-board IDs. Supporting NOC/policy/source links must not be identity keys. Warnings preserve both records. Similar titles with different URLs are not automatically merged.
- Records and application outcomes stay in the existing dashboard and browser keys. This is not a migration of user state into the upstream Markdown tracker. Neither scanner findings nor vacancy closures represent submissions or rejections.
- Upstream Greenhouse descriptions are capped at 4,000 characters; UI excerpts are labelled accordingly. Do not use the excerpt alone to clear essential requirements or draft an application.
- Review upstream updates before replacing pinned modules. Run the focused tests and re-check matching behaviour; do not copy upstream AGENTS.md or alter this project's rules.

## Initial evidence

The initial 20-record trial produced 17 conclusive API results and three inconclusive results. Upstream URL/liveness regression tests passed. The integrated run checked 74 records: 62 conclusive, 12 unresolved. It found one previously unverified Workday posting withdrawn and one exact posting shared by two CC&L records. Discovery yielded 13 unreviewed leads from 800 postings; the other postings' title/location/duplicate decisions are retained in the run directory. These figures describe this run, not future coverage or ChatGPT quota savings.
