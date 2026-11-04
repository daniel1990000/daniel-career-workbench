# Exact selected application preflight

Run `python authoring/workbench/preflight-selected.py selection.json --require-critical-answers` on each new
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

Run again with `--require-critical-answers --review review.json`. Only when a current explicit owner-review hold applies, set `requiresOwnerApproval` true and also pass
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


## Critical work-authorization answers for new applications

For every new selection set `criticalFactsRequired: true` and include an explicit
`criticalAnswerChecks` list. Run both initial and final preflight with
`--require-critical-answers`. Historical sent manifests/receipts retain their
original bytes and use the legacy read-only mode; do not retrofit approvals.

Bind each work-authorization answer to its selected answer path/SHA, the latest
immutable candidate profile path/SHA, and its exact employer question. Distinguish:
- `current_canada_work_eligibility`: a plain current Canadian eligibility question;
  confirmed unexpired open-permit facts support Yes. Any-employer wording also
  requires confirmed absence of printed work restrictions.
- `current_canada_work_permit_required`: the applicant needs a current permit;
  an unexpired open permit supports Yes. This does not answer whether the employer
  must obtain a permit or provide sponsorship.
- `employer_sponsorship`: use the separately sourced sponsorship answer, with
  reviewed Canadian country context; do not copy it to US/UK authorization.
- `source_specific`: exact compound wording, dates, country-specific status or
  other meanings need bound candidate-evidence text, an exact quote, explicit
  `scopeResolved: true`, `expectedAnswer` and a factual `reviewReason`. Missing or
  ambiguous facts remain held. Do not use a conservative No to fill an unknown.

An undefined ongoing-authorization question additionally needs a bound
`scopeResolution` of kind `candidate_answer_to_exact_question`, `candidate_standing_answer` or
`employer_definition`, with source path/SHA and exact clarification quote. A
finite permit expiry alone does not resolve what ongoing means. Do not interpret
ongoing as permanent without evidence. Never turn temporary status into current
ineligibility, or a no-sponsorship answer into indefinite authorization.

Automatic rules accept only exact Yes/No or narrowly enumerated affirmative
employer labels. Qualified free text requires separate source-specific review;
never strip a qualifier to obtain a pass. Each selected question needs its own
answer file. The independent reviewer must set `criticalAnswersReviewed: true`
only after checking question polarity, country, actual selected value and source
applicability. This is part of the existing independent review, not a new owner
approval step.

Example binary binding inside `criticalAnswerChecks`:

```json
{
  "answerPath": "/absolute/selected/answers/canada-work.txt",
  "answerSHA256": "exact selected answer hash",
  "kind": "current_canada_work_eligibility",
  "country": "Canada",
  "candidateProfile": {"path": "/absolute/immutable-profile.json", "sha256": "exact profile hash"}
}
```

Immediately before Submit, compare the actual current UI and all controls with
that reviewed selection. After submission, retain the receipt and inspect the
stored application answers when the portal provides them; otherwise record that
stored-answer readback is unavailable. The local checker cannot inspect an ATS
backend, prove that an employer stored the displayed value, or prevent rejection.
An eligibility-themed rejection is a discrepancy to investigate, not proof that
No was entered. Never withdraw or reapply to investigate it.


4 November latest user confirmation resolves the discussed VGW wording: Canadian
work eligibility is Yes; employer sponsorship now or in the future is No. Use
private profile2026-11-04.2 and its verbatim standing-confirmation source. For an
equivalent ongoing question, bind that standing answer and the matching explicit
candidate fact with `candidateFactId`; do not reinstate the old ambiguity hold or
infer No from expiry. This does not change the printed permit expiry or establish
PR, citizenship, indefinite authorization or foreign-country work rights.
