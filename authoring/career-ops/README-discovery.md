# Hosted discovery

The 29 October request authorizes daily discovery at 09:00 America/Toronto using
free sources. `dist/discovery-instructions.json` is the saved run procedure.
Enable the linked Sites cloud task only after a fresh task can read Gmail and
save/read back discoveries through the Site's authenticated MCP tools.

`/discovery.html` shows imports, dismissals, original evidence, source failures,
actual run receipts and seven-day source yield. In-scope pending discoveries join
the main job list as unreviewed leads. Existing application records, documents,
UIDs and earlier review holds remain separate. Matched historical identities are
counted instead of reintroduced as new pending jobs. Requisitions with the same
employer/title remain separate possible reposts.

The Worker collects Greenhouse, Lever, Ashby, BambooHR, SmartRecruiters, Workday
and SuccessFactors sources in bounded two-source calls. GoodWork and CharityVillage
use public listing cards, WorkInNonProfits its linked public RSS feed, and Eluta
its public result markup. iCIMS and Job Bank still use the existing authoring
scanner; hosted calls report them as unsupported. Page/request caps produce
partial results. Zero listings, blocks and failures remain explicit. Supported
ATS boards observed in imported employer URLs are registered for later collection.

Email import accepts actual decoded Gmail bodies from supported alert senders.
Only job evidence, message IDs and timestamps are retained, not complete messages,
recipient headers, credentials or attachments. Marketing and application receipts
are excluded. Opaque Indeed advertising links remain exact private source links;
they are not guessed into job IDs. Title similarity cannot merge requisitions.
Indeed's gzip/base64url tracking wrappers are decoded locally with bounded
output, without visiting tracking or feedback endpoints. Import run IDs include
the context's importerVersion so parser upgrades retain earlier receipts.
Full employer verification and requirements review remain outstanding for alerts.

The MCP endpoint supports MCP 2026-07-28 and legacy initialization. Tool calls
and discovery API data require the authenticated Site owner. Scheduled tasks use
the owner's connected Gmail and Site plugin; ordinary server requests do not
inherit those connections. There is no anonymous writer or new subscription.

Validation: `npm --prefix runtime test`, `npm run test:storage`, `npm test`, and
the exact-commit `npm run release:check` gate before publication. New D1 tables
are additive and versioned in the standard migration journal. Reverting source
does not erase imported evidence or original application history.

The LinkedIn profile sign-in handoff is separate from job-alert configuration.
Until user sign-in and saved alert settings are observed, do not claim LinkedIn
is connected. Metered browser collection is outside the free daily task.
