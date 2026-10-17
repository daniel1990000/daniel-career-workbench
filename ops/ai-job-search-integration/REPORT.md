# Career workflow integration, 17 October 2026

The owner-private dashboard now has a connected preparation workspace at `/prepare.html`. It keeps evidence, requirements, research, versioned documents, form answers, proposed corrections, interview examples, learning plans and recorded outcomes under the exact vacancy identity. Codex handles explicitly exported tasks through local authoring commands. Opening the site runs no search or model task.

## Source and preservation

Both native Sites and private GitHub source began at `a50480a39871621e1df8b01bb83c569e48588e14`. Deployed v36 uses `d5170ea3fca64870065ea93e69955360b446c4f1`; subsequent source changes contain receipts and handover notes. The regression suite passed before changes. `baseline.json` and `baseline-tests.txt` retain that result.

The upstream adoption ledger pins ai-job-search to `407dc34a2c4951e4ea3b047eaccdf2e4081a139a`. It records source-file SHA-256 values, decisions, local paths, dependencies and MIT attribution. Workbench v30 and ai-job-search have separate read-only update checks; both matched their reviewed versions during this session. Candidate defaults, numeric fit weights, moderncv geometry, external model services, Gmail/Notion sync and schedules remain excluded.

Historical application documents, ZIPs and vacancy identities retain their original bytes. The new browser store uses `daniel-career-preparation-v1`; the existing application and PR storage keys retain their values and behavior. Complete backup controls cover all three stores and preserve older backups. Conflicting imports fail for explicit reconciliation. A result cannot clear local or inherited holds, overwrite document history, select submitted versions or update application outcomes. Local user resolutions record the original source and reason.

## Scanner measurements

The instrumented v36 diagnostic wrote about 46.5 MB of checkpoint data across 237 saves. The candidate wrote about 7.2 MB, including atomic completed-result files and a compact manifest. The input capture now has one disk read for hashing and parsing. Diagnostic timings overlap and carry instrumentation overhead; the uninstrumented command comparison below supports the performance decision.

Five alternating trials per arm and scenario produced 40 comparisons, using pinned v34, v35, v36 and the candidate. The experiment ran real child scanner commands in disposable copies with retained board and availability inputs. Each fixture response had an explicit 25 ms delay. These timings include startup, dashboard loading, input processing, discovery, checks, persistence and output generation. They exclude fixture setup, engineering, human review and publication.

| Version | Uninterrupted median | Interrupted + recovery median |
| --- | ---: | ---: |
| v34 | 2.166 s | 3.250 s |
| v35 | 2.439 s | 2.816 s |
| v36 | 2.481 s | 2.850 s |
| Candidate | 2.250 s | 2.657 s |

The candidate improved on v36 by 9.3% uninterrupted and 6.8% with controlled interruption. It remains 3.9% slower than v34 uninterrupted. It completed 235 availability checks in both scenarios. v34 completed 356 after interruption because it repeated 120 checks. All 40 semantic comparisons passed. Valid resume retained observation dates, candidate/v36 rejected corrupted results, and v35 reproduced its known corruption-acceptance defect. Additional tests cover atomic orphan recovery, missing result files, changed inputs, incompatible schemas and exclusive locks.

Keep this optimization for its bounded overhead reduction and recovery behavior. No live-network, total preparation-time, hiring, token or cost improvement follows from these fixtures. `benchmark-40.json` retains every trial, exact source/input hashes and ranges. The profiler receipts distinguish dashboard load, hashing, capture parsing, identity processing, availability, discovery and output phases.

## Three-vacancy operational cohort

Current official APIs returned full adverts for both Dentsu roles and WSP Environmental Planner. The cohort retained raw responses, retrieval dates, hashes, exact requirement wording, evidence references and validated request/result round trips outside `dist`.

| Role | Mapped requirements | Supported | Result |
| --- | ---: | ---: | --- |
| Dentsu Coordinator, Planning, R1131685 | 7 | 3 | Held: Office/experience evidence, contract/authorization/NOC questions and prior-submission check |
| Dentsu Creative Account Coordinator, R1130852 | 10 | 2 | Held: Office and agency-support evidence, employment/NOC questions and history |
| WSP Environmental Planner, 96713 | 7 | 1 | Held: 4+ years of Ontario assessment/regulatory experience not established; preserve selected stretch |

Daniel did not know his current browser submission statuses and supplied no export. The cohort keeps history unknown. No new or revised application PDF, submission or employer message resulted. Existing PDFs remain available without recertification. Interview packets use exact requisitions, state that submitted versions are missing, and ask about the mapped duties and gaps. No new behavioral anecdote or numerical result was invented. Specific STAR examples still need original event evidence or user confirmation.

The cohort records measured retrieval commands and software processing separately. Two initial acquisition commands failed because Python requests was absent; curl then succeeded. Manual source reading, analysis, waiting, corrections, engineering and context switching lack a complete timed envelope. This session therefore does not meet the planned full-effort measurement standard and makes no total application-preparation speed claim. Provider tokens and costs remain unknown. A later accepted-artifact cohort should start a full session ledger before collection.

The optional learning exercise uses the checked official Google Analytics demo-account resource and links to Dentsu’s preferred-tool gap. It promises introductory exposure only. It does not establish experience in the employer’s media tools or remove an essential gate. The recurring Outlook issue remains a missing-evidence question rather than an invented learning deficiency.

## Document tools and coverage

Both pinned upstream tools passed on four existing v15 resume/letter samples. The career wrapper checks extraction, expected pages, required text, excluded candidate-history terms, page boundaries and a calibrated bottom safety margin. It treats date extraction and possible page-break issues as findings for review and imposes no whitespace-fill target. Synthetic missing-content, wrong-count, excluded-history, footer and altered-receipt cases fail the relevant checks.

Every new or revised PDF still needs independent factual review and inspection of every actual page against its exact hash. The local result command checks actual artifact bytes; browser import checks metadata and request bindings. Neither tool proves that an inspection occurred. Cross-document dates, claims and the employer’s exact form still require independent factual review. Historical documents have no new review receipt.

## Discovery and insight

The bounded FreeHire trial used two Canadian queries with ten results each: 20 canonical URLs, two preliminary leads through existing Career Ops filters, zero verified suitable additions. The sample includes wrong-country labels, possible employer/requisition aliases and substantial clinical/sector experience gaps. Collection timings are retained; total manual review effort is unknown. Keep the optional capture adapter outside active board configuration until a later trial establishes useful coverage or less work.

LinkedIn’s current robots notice prohibits automated access without express permission. No automated LinkedIn search ran. Manual advert/link ingestion and employer verification remain available. Aggregator enrichment never becomes a candidate fact or final employer requirement.

Progress reads actual browser records, groups duplicate vacancy identities, states denominators, supports a submission-date cohort and shows unknown dates/outcomes. It keeps prepared documents, submissions, closed vacancies and employer rejections separate. Silence remains unknown. Drafting a follow-up never marks it sent.

## Verification limits and release

The baseline and final career regression suites, preparation event-handler tests, PDF checks, preservation checks and scanner quality audit cover the affected behavior. DOM tests exercise actual page scripts, including hostile text, unsafe links, corrupt storage, stale imports, status preservation and backup conflicts. No supported browser/rendering tool exists in this environment, so actual desktop/mobile rendering, keyboard interaction and visual usability remain unverified. No preview browser was improvised.

Raw research, tooling, QA and temporary files stay outside the published bundle. Measure the expanded archive before publishing and preserve the existing owner-only audience and disabled automation. The release receipt records the exact tested commit, synchronized remotes, archive hash, native deployment and authenticated owner readback. A source push alone does not establish publication.
