Current real preparation pilot: Dentsu Planning R1131685 has independently reviewed exact resume/letter/combined PDFs. Application remains held. Read authoring/application-pilot-20261017/REPORT.txt and reviews/REPORT.txt. WCH remains held; no submission or employer action. Earlier next-chat and v41-only status below is historical.

Next chat objective: complete one extensive real application preparation pilot.
Read ops/handover/HANDOVER.txt; ops/handover/NEXT-CHAT-PROMPT.txt is ready to paste.
The v41 software work is released. The real accepted-package/full-effort pilot is
still held; begin timing before setup and use current vacancy/candidate evidence.

Owner-private v41 is published and owner-verified. Runtime source a70bff3b094f5631a5b0f963930b287b0134bf08.
Current release: ops/workflow-stages-20261017/RELEASE.json. Receipt-only closeout changes no dist bytes.

Current three-stage implementation: see ops/workflow-stages-20261017/REPORT.txt
and its release/validation receipts. Prepare now includes source-yield review,
material-fact dependency controls, actual-event records and written-offer checks.
The current WCH pilot is held; no accepted new PDF or actual submission is claimed.

# Daniel Career Workbench

The daily pages use a generated compact index. Today includes recorded due tasks,
shared evidence holds and an explicit overall/filtered export choice. Prepare can
load checked retained assessments, reuse supported candidate claims with their
source hashes, record a task/referral route and time a work phase. These actions
keep application outcomes separate. Selecting an older role loads its original
archive data on demand; All applications retains the historical runtime.

After source or review changes run `npm run runtime:build`; `npm test` rejects a
stale index. A full scanner refresh updates it too. `npm run review:refresh`
regenerates both review and daily layers without a new source scan. Use
`npm run lead:promote -- --review EXACT_REVIEW_ID` to track a retained full-ad
review; the command preserves identities and unresolved checks. Promotion does
not establish current availability or create application documents.

The WCH 823 lead is tracked with its original 17 October observation and holds.
Retained Dentsu/WSP assessments remain held. New source holds appear as current
blockers while existing preparation bytes stay readable. A changed record
revision invalidates pending results; export a new request after editing it.

The performance comparison and its limits are in
`ops/workflow-optimization-20261017/`. Local page-loading measurements do not
establish overall application-preparation, hiring, token or cost improvements.

The connected preparation workspace is `/prepare.html`. It covers evidence mapping, document versions, form answers, review, interview examples, learning gaps and recorded progress. Export explicit requests for Codex and import validated results. Start with [the preparation guide](authoring/workbench/README-preparation.md). Historical downloads and application keys remain unchanged.

Private career dashboard based on the existing Career Search v34, with selected research and preparation lessons adapted from Daniel Workbench v30. Current scope: career-only, Toronto/GTA and Ontario-eligible remote. Qualifications, duties, employee terms and CEC/NOC questions remain separate checks.

Live Site: https://daniel-career-search-september-2026.ds69999.chatgpt.site

Private source: https://github.com/daniel1990000/daniel-career-workbench

Start at `/` or `/index.html?view=pending` for the main To apply list: all saved career jobs and leads together, highest ranked first. Open `/workbench.html` for optional tasks and follow-ups. It groups existing career options into application review, specific checks and explicitly recorded tasks due. User-selected WSP stretches stay visible with their holds. It reads the same browser records as the original dashboard. All historical application identities, downloads and storage keys are preserved.

The dashboard is static, with no build step or runtime provider. `dist/` is the published application. `authoring/` contains private preparation tools, retained research and checks. Application updates stay in your browser; export/import a backup from All applications to move them between devices. Browser records are separate from source and Site publication.

## Work in Codex

```sh
npm ci --ignore-scripts
npm test
npm run upstream:check
npm run handoff -- --out /tmp/career-handoff.json
```

Open this repository in Codex and read `NEXT.md` and `AGENTS.md`. The handoff command makes a compact packet from current saved source files, including source-file SHA-256 values. CLI packets cannot access browser application records and say so. For a queue reflecting your application history, download a handoff from Today. Neither method submits applications, connects a model API or starts an unattended worker.

Use `npm run preview` to serve the static app on your own machine. A remote workspace's localhost is not a public preview URL. Regression suites use a simulated DOM; actual browser rendering is a separate check.

## Discovery and recovery

The existing scanner covers configured public employer sources, normalizes vacancy identities and separates discovery from full-ad review. It now checkpoints completed boards and availability tasks, binds resume to the exact inputs, and groups equivalent ATS URLs before checking them.

```sh
CAREER_OPS_TRUST_PROXY_EGRESS=1 npm run scan
# After interruption, inspect the lock owner, then resume with identical flags:
CAREER_OPS_TRUST_PROXY_EGRESS=1 npm run scan -- --resume authoring/career-ops/runs/EXACT_RUN_DIRECTORY
```

Retain the same `--scan-cache`, `--board-config` and `--discovery-only` options on resume. An interrupted read-only request without a stored result can repeat on explicit resume; a persisted result retains its original observation date. Changed inputs need a new run. A stale `.refresh.lock` requires confirming the recorded process is no longer running before removing it. Errors stay uncertain. Only completed runs update the published scan. See `authoring/career-ops/README.md` for source limitations.

## Releases and upstream updates

Career releases are independent. `ops/upstream-lock.json` records Workbench v30 and each adapted lesson. `npm run upstream:check` detects newer release metadata without modifying code. Follow `ops/UPDATES.md` to review, port and test applicable changes. Shared packages are deferred until identical code justifies one.

`ops/career-baseline.json` records all 4,882 original published files. `npm run check:preservation` checks them against an explicit navigation-change allowlist. Historical documents are unchanged, not recertified. New PDFs require independent factual and every-page visual review. No fresh vacancy search or application submission is claimed for this release.

## Speed and quality checks

`npm run test:quality` checks compact handoffs against retained role records and exercises the real scanner's recovery path with retained availability fixtures, including an altered checkpoint. It makes no external source request. `npm run benchmark -- --out work/benchmark/results.json` compares pinned v34, released v35 and current scanner code in disposable copies, using the same saved board/availability inputs. It runs five paired repetitions with an explicitly injected fixture delay; it is not a live network or job-outcome test. See `ops/benchmark-20261017/REPORT.md` for measured overhead, recovery results, failures found and limits.

Application setup is at `/application-settings.html`: the saved profile, salary rules and first10 preparation queue. It uses the corrected February2029 open-permit confirmation and immediate start. Browser submission remains unavailable until TinyFish is installed/connected and its actual tools are verified. See `ops/application-setup-20261018/REPORT.txt`. No background application agent is enabled by the static Site.
