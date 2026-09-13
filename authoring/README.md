# September 13 application batch authoring

The published dist/batch_2026-09-13 folders contain the final editable content and PDFs. publication_data.json is the cleaned dashboard dataset, with source links and no copied advert bodies. packet_jobs.json defines the fixed numbering.

To regenerate an existing range after editing its editable_content.json, use Python with reportlab and PyMuPDF installed: `python authoring/build_documents.py START COUNT` (START is zero based). Use the required PDF artifact-operation marker before regeneration. The generator loads font files from dist/assets/fonts and does not retrieve new job information. The Harlequin combined application is regenerated with its pair.

All final individual documents were checked for one-page layout, selectable text, confirmed contact and degree facts, and page boundaries. Recheck source status before applying. The published batch's README and RESEARCH_NOTES document count, selection and personal-answer limitations.
