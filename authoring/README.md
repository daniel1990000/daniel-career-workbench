# Application batch authoring

The published dist/batch_2026-09-13 folders contain the final editable content and PDFs. publication_data.json is the dashboard dataset, with source links and no copied advert bodies. packet_jobs.json contains all 156 numbered jobs. claude_packet_jobs.json and claude_import_review.json record this 16-pair addition and all 56 import decisions.

To regenerate an existing range from its editable_content.json, use Python with reportlab and PyMuPDF: `python authoring/build_documents.py START COUNT` (START is zero based). Use the required PDF artifact-operation marker before authoring. The generator uses dist/assets/fonts and does not retrieve vacancies. Combined applications are regenerated with the pair; Humber’s separately supplied academic CV is retained as the second component. If changing that CV, update and visually check it as well.

The one-page individual documents were checked for selectable text, confirmed contact and education facts, page boundaries and representative visual layout. Read the published README.md and RESEARCH_NOTES.md for scope, source-status and fit limitations. Legacy tracking fields remain in browser backups while the interface uses a checkbox.
