# Career and Workbench updates

The career project owns its source, candidate rules, static Site, application identities and releases. Its initial baseline is Career Search v34. Workbench v30 is the first reviewed sales-workflow release. Version numbers do not need to match.

Run `npm run upstream:check` at the start of maintenance work. This reads the latest Workbench release metadata through your configured GitHub CLI and compares it with `ops/upstream-lock.json`. It changes no files, services or deployments. A failed check means unknown, not up to date.

For each newer release, read its receipt and compare its source with the reviewed merge commit. Classify changes as applicable, already covered, sales-only or requiring a later design. Port applicable fixes on a career branch, retaining original source commits and relevant hashes. Keep candidate preferences and the v15 document rules authoritative. Never copy Workbench's app tree, databases or instructions wholesale.

Run `npm test`, `npm run handoff -- --out /tmp/career-handoff.json`, and the preservation/package checks. Verify browser records and all prior downloads still work. Changes to generated PDFs require independent factual review plus visual review of every page, bound to exact SHA-256 values and page counts. Historical files are preserved, not retroactively approved.

Update the lock only after the release was actually reviewed and each applicable fix was adapted and checked, or explicitly deferred with a reason. Record career release validation and publication receipts in `ops/releases/`. A GitHub push is not a Site deployment.

Keep the native Site source and GitHub source synchronized to the same commit. `origin` is the private GitHub repository; `sites` is the existing native Site source. Before a release, fetch both, reconcile newer changes on a branch and verify the Site's live version. Push the tested source commit to both, then deploy an archive built from that commit. Do not force-push or overwrite a newer Site edit.

This is a manual reviewed update process. No background watcher, automatic merge, model service or paid dependency is installed. If genuinely identical low-level modules later appear in both projects, extract a small versioned package with tests and pin it independently in each app.

The second independent upstream is madslorentzen/ai-job-search, pinned in ops/ai-job-search-integration/upstream-adoption.json. Run `npm run upstream:jobs` separately. Keep the two ledgers independent; a newer head requests a selective review. Retain the MIT notice, adopted file hashes and local modifications.
