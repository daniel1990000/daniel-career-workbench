# Exact selected application preflight

Run `python authoring/workbench/preflight-selected.py selection.json` on each new
selection. It reads selected UTF-8 email/inline/form text and actual PDF bytes,
not a template. Paths resolve from the working directory. This first command
returns a packet hash and exit2: manual review is still required.

The selection JSON requires `uid`, `employer`, `requisition` (an explicit
documented no-ID value if none exists), exact `destination`, `channel` (`email`
or `portal`), explicit `strongFit` and `requiresOwnerApproval` booleans, and `items`. Every item has `kind`,
`path`, `sha256`. Kinds: `email`, `inline-cover`, `resume`, `cover-letter`,
`form-answer`, `combined-packet`, `preserved-sample`. Include ALL selected text/attachments. A combined
PDF needs explicit `resumePages` (one page) and `coverPages`, covering every page
once; its independent receipt must confirm the same page roles. Other file types
require an equivalent exact-artifact check, not omission from the selection.

A `preserved-sample` PDF requires independent factual/every-page visual review,
a hash-bound `preservedSource` (`path`, `sha256`) and one-based `sourcePages`.
The checker compares every selected page's dimensions, text and rendered pixels
against that source. It preserves original writing, citations and disclosures
without applying new-letter prose rules. New or revised prose cannot use this kind.

PDF items require `reviewReceipt`, using the existing verify-artifact.py schema
and same vacancy UID. The resume must be one page and its independent receipt
must additionally record `substantiveResumeStatus: "passed"`. That means relevant
truthful experience is sufficiently explained, sections are balanced, and the
actual rendered page was read. Technical no-clipping alone is insufficient.
Do not pad text, enlarge fonts artificially, or invent achievements to fill a
page. Concise cover letters remain acceptable.

Form-answer items require `employerRequest` with source `path`, `sha256` and the
exact `question` present in that source. Letter/email exceptions use the writing
check schema plus `sourceSHA256`. Verify the employer genuinely asks for that
answer in this location. An advertised pay range is not a request. Required
form answers do not justify an unsolicited paragraph elsewhere.

After reading the actual composer/form selection and every rendered PDF page,
the independent reviewer records a JSON file with `packetSHA256`, `reviewer`,
`evidenceRef`, and these true only when actually checked:
`selectedPayloadMatches`, `roleEvidenceChecked`, `employerRequestsChecked`,
`resumeCompleteBalanced`, `allRenderedPagesReviewed`.

Run again with `--review review.json`. Only when a current explicit owner-review hold applies, set `requiresOwnerApproval` true and also pass
`--owner-approval approval.json`: `packetSHA256`, `approved: true` and
`userMessageRef` to Daniel's actual approval of the exact resume+cover packet. Strong fit alone no longer creates an extra owner-review hold in the current workflow; Daniel requested occasional samples instead. This does not expand submission authority or remove substantive quality and recipient-specific holds.
Cover-only feedback is not packet approval. Changing text, file bytes, recipient,
role or selection settings invalidates the previous review binding.

This is an operator-run CLI check, not an automatic Gmail/browser interlock.
It cannot authenticate reviewer statements, verify consent or judge human tone.
Never invent receipts or approval evidence to obtain a pass. Existing recipient,
uncertainty, TLS and submission holds still govern. A pass authorizes nothing.
Immediately before a separately authorized action, recheck the actual selected
payload against the reviewed manifest. Afterwards retain actual sent evidence;
do not infer submission from preflight. Preserve all historical files.
