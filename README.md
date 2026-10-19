# Daniel Career Workbench

Private career dashboard for Toronto/GTA and Ontario-eligible Canada remote work.
Start with [CURRENT.md](CURRENT.md) for the current task, candidate facts,
application-history cautions and maintenance commands. Earlier NEXT/handover
instructions are retained in Git; they do not supersede the current handover.

Live Site: https://daniel-career-search-september-2026.ds69999.chatgpt.site
Private source: https://github.com/daniel1990000/daniel-career-workbench

## Daily use

- `/` opens To apply: saved jobs and reviewed leads, highest ranked first.
- `/application-settings.html#profile-questions` shows current sourced facts,
  conditional missing details, browser differences and affected preparation.
- `/workbench.html` shows tasks and next actions.
- `/prepare.html` covers evidence, document versions, answers and review.
- `/career-ops.html` shows dated discovery/availability observations.

The Site is static. Application records and settings save in the browser. Export
and import complete backups to transfer records. Source publication does not read
or replace browser history. Prepared documents, sent emails and employer-confirmed
submissions are distinct. Seven recorded sent emails must not be resent.

## Development and checks

```sh
npm ci --ignore-scripts
python -m pip install -r authoring/workbench/requirements-checks.txt
python -m playwright install chromium
npm run startup
npm run status
npm test
npm run test:browser
```

Use `CAREER_BROWSER_EXECUTABLE=/absolute/path/to/chromium` if a supported local
browser is already installed. Browser checks create isolated contexts and a local
server; they do not open the owner's profile or contact employers. `npm run
preview` serves dist locally; a remote machine's localhost is not a public URL.

GitHub Actions runs the same release preflight on PRs and main pushes. The workflow
uses full Git history for preservation checks and retains reports/logs. It does
not publish a Site. Making its check mandatory for merging additionally requires
repository branch/ruleset configuration; release checks enforce the local
publication procedure independently.

## Candidate facts and generated runtime

`authoring/candidate-profile/index.json` selects the immutable current version.
See [the profile guide](authoring/candidate-profile/README.md). The latest permit
month is February 2029; older preferences and documents retain their historical
bindings. Current profile data and settings are generated, not hand-edited.

```sh
npm run profile:build
npm run runtime:build
npm run review:refresh
npm run handoff -- --out /tmp/career-handoff.json
```

Use review:refresh after review evidence changes; it also rebuilds the daily
index. Use `npm run lead:promote -- --review EXACT_REVIEW_ID` for an explicit
reviewed-lead promotion. Promotion does not establish current availability or
clear qualification/form/document checks. CLI handoffs explicitly lack current
browser application history; use Today's export when browser state is needed.

## Releases

Commit all source, then run:

```sh
npm run release:check -- --out work/release-check/report.json
npm run release:check -- --verify work/release-check/report.json
```

The gate runs startup, all tests, browser journeys, dependency audit, active-page
link checks and exact-commit archive/blob/size validation. It writes an external
archive and a source-bound receipt, and fails on any check. Verification refuses
changed source or archive bytes. Synchronize that exact commit to GitHub and the
native Site, then publish through Sites with the verified archive. Keep the Site
owner-private and retain the prior saved version for rollback. Record the native
version/deployment in a dated receipt and update `ops/releases/latest.json`.
Receipt-only closeout commits may advance source without changing runtime bytes.

Both compressed and expanded deployment input must stay below 256 MiB. Historical
PDFs/downloads must remain intact. Storage migration is a later improvement stage.

## Discovery, preparation and history

See [Career Ops](authoring/career-ops/README.md) for bounded scans, checkpoint
recovery and source limitations. Opening the Site does not run a scan. See
[preparation](authoring/workbench/README-preparation.md) for exact request/result
binding and independent factual/every-page PDF review. See `ops/UPDATES.md` for
selective upstream review; never merge the sales application or candidate defaults.

Maintain `ops/improvements/WORKFLOW-IMPROVEMENTS.txt` during authorized work.
Tests establish bounded software behaviour, not vacancy suitability, factual PDF
approval, employer acceptance, immigration eligibility or hiring outcomes.
