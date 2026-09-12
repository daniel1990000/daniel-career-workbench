# Daniel Spurr career dashboard

Private static dashboard for the September 12, 2026 search batch. Scope: Toronto, Markham and Ontario-eligible remote career roles.

The data contains 71 new leads, 61 prepared resume/letter pairs, 10 specific holds, 239 merged historical role groups and 108 additional screening decisions. Each new lead links to its advert and documents. The previous application to Waste to Resource Ontario remains a historical submitted record.

Serve `dist` as static files. There is no build step or external runtime dependency. User-entered application records stay in the browser, keyed to stable vacancy identities, with JSON backup export/import. CSV export preserves the current filtered view. Import retains newer local records and validates accepted fields.

Validation: JavaScript syntax; isolated DOM-harness checks of rendering, search, location and priority filters, details, record save and cohort arithmetic; 122 document links; unique vacancy identities; allowed locations; PDF page counts, text bounds and extraction; visual inspection of representative PDFs. No browser QA was requested or performed.

Source snapshots are dated. A prepared packet is not a submission. Most final employer screening forms require login and remain unverified. Keep all private preparation notes out of employer uploads.
