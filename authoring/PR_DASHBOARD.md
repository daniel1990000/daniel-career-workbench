# PR job routes dashboard

Added 13 September 2026 in response to Daniel's request for a selectable dashboard exploring work outside his usual career track. The established career dashboard, fonts, palette, simple checkbox interaction and geographic limits are retained. This is an Operate surface: scan the practical hiring barrier, inspect the provisional NOC assessment, open the advert, then tick after applying.

## Research scope

70 individual employer adverts across thirteen routes (50 added in the expansion): claims, insurance sales, pharmacy support, IT support, property administration, office administration, payroll, logistics, financial sales, office operations, recruitment, procurement and medical administration. Fourteen have more accessible entry requirements, eleven need conditions clarified, forty-three have explicit experience gaps and two require licences. The 20 original records are preserved; three candidate additions already in the career dashboard were replaced before publishing. This is a screened exploration list, not an exhaustive market inventory or a set of guaranteed qualifying jobs. Individual adverts were visible on the checked date; application forms were not exercised. Search snippets and broad search-result pages alone were not sufficient for inclusion. Employer adverts hosted on LinkedIn are linked when an accessible employer career-page equivalent was unavailable.

`pr_research.json` is the authored evidence summary. It carries each advert URL, check date, advertised conditions, candidate gap and provisional NOC rationale. `dist/pr-data.js` and the downloadable CSV contain this data. The route guide in `dist/pr.html` links current IRCC CEC, language, CRS and NOC references. No resumes or cover letters have been generated for this exploration batch.

NOC code/TEER values were checked against the official IRCC table. Exact NOC profiles could not all be retrieved; advert-to-NOC matching remains an inference, not a confirmed employer classification. Remote work must meet the physical-in-Canada and Canadian-employer rule. Ontario nomination was not assessed because current provincial program pages were inaccessible; old program rules were not substituted. No language test results, permit extension, driving qualification, software skill, licence or professional tenure has been invented.

Thirty-six screening entries explain exclusions, uncertain duties and previously recorded roles. The three insurance training/claims entry paths and no-experience pharmacy advert are supported by explicit requirements in the inspected ads. The Walmart and Shoppers positions include dispensary checkout duties; the dashboard tells Daniel to verify the dominant prescription-related role. No hospitality or general retail-floor vacancy was added.

## State and integration

- Main career source is restored to v3 via the revert of the incorrect bulk-applied migration.
- Baseline main view: 156 prepared roles to apply, 62 recorded applications, 239 previous records. Genuine user ticks continue to override defaults.
- PR dashboard: separate `daniel-pr-routes-records-v1` browser-storage key and backup format. The original 20 IDs and storage key are preserved. The 50 new IDs begin unticked; existing user ticks and backups retain their meaning. Suggested order now sorts hiring fit before job number.
- Both dashboards have reciprocal visible links. No application status is inferred from document preparation or moved between dashboards.
- A tick stores an ISO timestamp, displays Toronto time and moves the row to Applied. Untick, Undo, storage failure recovery, cross-tab updates and import of newer backup records are supported.

## Verification

`node authoring/check_pr.cjs` and `node authoring/check_checkbox.cjs` passed. New scripts passed Node syntax checks. Checks cover source duplicates, unique IDs, location/TEER fields, source links, required assets, both selectors, filters, state transitions, timestamps, Undo, separate storage, backup validation, failed-save rollback and escaping. This was a static and logic verification, not a browser or visual session.
