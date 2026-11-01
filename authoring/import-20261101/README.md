# 1 November source imports

This folder stores source observations and itemized reconciliation receipts for
the existing Career Workbench saved-lead workflow. It is not an application ledger.
`authoring/search_october18/dashboard-data.json` remains the saved-lead source;
`dist/ranked-jobs-data.js` and the browse index are generated from it. Current
application history remains in the reconciled private handover. GitHub's older
application snapshot must not replace it.

## GoodWork

`goodwork-source.json` records 55 observations from the parent's completed research,
with field-level transcription in `goodwork-transcription.tsv`. Importer did not
re-fetch those pages. Coverage: all three national index pages (135 entries), all
44 Ontario paid links attempted, two additional remote roles and nine cached
category extras. The researcher read 54 direct pages; one returned a cache miss.
This is not a claim to have read all135 direct pages or exhausted the site's
historical archive. Preserve each exclusion, partial source and conflicting pay.

`priority-review-update.json` records the later OAGO education-gate correction.
The source's earlier review remains intact; the saved lead includes the later
source reference/hash. OAGO1023 requires an environmental/related bachelor's.
Daniel's Marketing BA and relevant MSc must both be stated accurately; the MSc
is not an employer-approved substitute. Ontario-specific knowledge/audit delivery
and the uninspected live form remain gaps. A later parent read-only check verified
the official ADP advert1023/589498 and visible Apply button using its supported
cloud browser with normal HTTPS; see oago-employer-verification-20261101.json.
No form was opened and no candidate data entered. This does not repair this
task’s fresh Chromium or permit retrying prior certificate-blocked targets. One combined resume/cover document is
required. Strongest-fit final packets require Daniel's review and approval before
submission; no hiring probability is asserted.

Import outcome: 38 new unverified saved leads, 9 exact-source matches linked in the
audit, 2 possible matches held for identity reconciliation and 6 insufficient or
non-vacancy records retained only in the audit. New leads: 25 Archive, 12
Deprioritize, 1 Verify first. No application-ready additions. EnvironFocus and
Carbonzero prior email history were retained; neither is a new send opportunity.
Similar names/titles do not merge requisitions. Existing source matches do not
replace existing lead reviews, vacancy states or application outcomes.

See `goodwork-import-result.csv` for each source ID, outcome, matched record IDs
and rationale; JSON also retains match state and source/history hashes. The
import used all350 records from the active handover, including219confirmed and
28excluded uncertain attempts, plus existing tracked and saved/prepared history.
All1,275 prior saved leads remain structurally identical. Application activity,
profiles and historical documents were not edited. The saved lead total is1,313.

The one-shot importer requires the reconciled active `--history` file and stops
when its receipt already exists. Do not rerun it to manufacture another batch.
After a deliberate future source revision, reconcile that revision, regenerate
`ranked-jobs-data.js` with the existing packWindow helper and run
`npm run runtime:build`, `npm run test:imports` and `npm test`.
Tests establish preservation and bounded duplicate handling, not source truth or
qualification. Source import is separate from live Site publication; publication
requires the existing exact-commit release gate and verified deployment receipt.
No Site publication was performed for this import.

## Screenshot batch reconciled

All eight replacement chunks were received and validated: 184 consecutive IDs
and 36 source Library IDs. The initially truncated message was not used to fill
missing fields. Raw chunks and their hashes are retained under `screenshots/`.

Reconciliation against the current 219 verified applications, 28 uncertain
attempts and prepared/saved history produced 157 new unverified leads, 7 matching
observations and 20 possible matches held for identity checks. The itemized JSON
and CSV retain existing record IDs and reasons. Matching title/location is not
proof that two requisitions are identical. Eighteen unresolved fragment groups
remain audit-only; the source also reports three title-only groups.

All prior 1,313 saved leads are structurally preserved. The list now has 1,470
records and 1,309 HTTPS posting URLs. No URL or capture date was invented for
screenshots. The 157 additions comprise 95 Verify first, 60 Deprioritize and two
Archive entries based only on visible title flags. None is application-ready.
Actual requirements, availability and fit still require verification. No
submission state, historical PDF or live Site was changed.

Later OAGO route observation: parent clicked Apply, reached the Privacy Policy
Consent & Continue / Decline & Close dialog, and chose Decline & Close. No terms
accepted, personal data entered, application created or submission made. Questions
beyond consent remain unverified. See `oago-consent-route-note-20261101.json`.
