# Application writing checks

Read the full root `PROJECT_INSTRUCTIONS_V15.md`, current sourced candidate facts,
later explicit corrections, and Stop Slop before drafting. This checklist is a
startup reminder, not a replacement for the guide or evidence.

1. Read the actual advert and required questions. Keep the exact employer,
   requisition and prior application identity. Select evidence for the duties.
2. Keep an email note around 75–100 body words. Distinguish it from an attached
   cover letter; if the employer asks for a cover letter in the email body, treat
   that body as the letter. Keep letters concise, usually two or three short
   paragraphs. Required content takes priority over a word target.
3. Use plain `resume`. Remove filler, apologetic training paragraphs, generic
   relevance claims, em dashes and invented enthusiasm. Use direct examples;
   distinguish paid AI work, academic work and client website delivery. Do not
   invent metrics, dates, software tenure or professional duties.
4. Omit the routine work-authorization/permit-expiry, sponsorship, availability
   and salary paragraph. Answer those topics truthfully only when the employer
   asks. Preserve mandatory form answers and do not reopen settled facts.
5. End every new application email and cover letter with Daniel's chosen text:

   ```text
   I’m really interested in the role and I’d love to hear back.

   Kind regards,
   Daniel
   ```

   This explicit choice overrides generic advice against stock enthusiasm or
   adverbs. Do not append this ending to standalone screening answers.
6. Read aloud for natural flow, remove expendable sentences and verify each
   factual claim against its exact source. Keep excluded service employment out
   of fit evidence. A pattern check cannot establish human tone or truth.
7. Check the exact selected text before sending or upload, including text
   extracted from the selected PDF. Inspect every rendered new PDF page and
   retain the independent factual/visual review required by AGENTS.md. Bind the
   receipt to the file hash, vacancy UID, page count and source references. Check
   the actual submitted artifact/body against that selection when submission is
   authorized; retain the receipt, not an assumption from document creation.
8. Daniel subsequently removed the extra strongest-fit owner-review hold for this
   workflow and requested occasional samples. Do not automatically pause every
   strongest-fit packet for approval. Respect any remaining explicit packet or
   recipient hold and verify current bounded submission permission separately.
   Independent factual, substantive resume and rendered-page review still apply.
9. Preserve original sent files and previous references. Revise into new versions.
   No rewrite authorizes a resend, recipient change or application submission.

## Deterministic check

```sh
npm run writing:check -- /path/to/selected-email.txt --kind email
npm run writing:check -- /path/to/selected-cover-text.txt --kind cover-letter
npm run writing:check -- /path/to/required-answer.txt --kind form-answer
npm run test:writing
```

The checker reports the exact input SHA-256, spelling, em dashes, closing and
known eligibility/terms patterns. Length is advisory. It neither sends anything
nor modifies text. It cannot catch every paraphrase or certify factual support,
tone, form completion or visual quality. Do not treat a pass as release approval.

Use `historical` or `source` only for a whole preserved historical artifact or
source excerpt: these return `not-applicable`, not a review pass. Do not mix quoted
source text with a new draft and exempt the draft. Check the new text separately.
`form-answer` permits required eligibility/terms content without a letter closing.

If an employer explicitly requires a flagged answer inside a new letter/email,
pass `--exceptions /path/to/exceptions.json`. Each exception must give its exact
answer `text`, a saved UTF-8 employer `source` path and the exact `question` found
in that file. Paths resolve from the command's working directory. Example schema:

```json
[{"text":"Exact required answer here", "source":"saved-advert.txt", "question":"Exact employer request here"}]
```

Only one matching answer occurrence is exempt from the boilerplate check; spelling
and closing checks remain. A reviewer must verify the source is genuine and the
answer is truthful. Never use a fabricated exception to suppress a finding.

## Context recovery

GitHub's October 30 application snapshot is older than the active Drive handover.
Reconcile that handover before application work. This writing update does not
replace the live ledger, resolve browser access, or clear recipient-specific holds.
Show Daniel materially different writing approaches for feedback; give concise
updates with major changes, grouped minor fixes, verification and the next step.

## Selected payload gate

Follow [the exact selected-payload preflight](SELECTED-PAYLOAD-PREFLIGHT.md) for each new application. A full, balanced one-page resume needs substantive factual and visual review; short cover letters are acceptable. Do not use whitespace alone as a quality score or pad content. The CLI binds selected bytes and review records; it is not an automatic browser interlock or send authorization.
