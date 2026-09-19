# Public advert screening trial, 19 September 2026

32 full public adverts screened with seven requirement questions in each call. 8 new pairs selected, 7 duplicate roles excluded and 17 excluded for substantial experience or location requirements. Personal fit and document claims were assessed locally; no candidate profile was included in these calls.

API usage: 75,846 input tokens and 9,956 output tokens. Sum of per-call latency: 221.34 seconds; calls ran with up to three workers. This is not elapsed search time or a measured ChatGPT quota saving. No cost estimate is presented without billing evidence.

The public-only API client is ../screen_public_adverts.py. It asks for the credential without echoing it, does not save the credential, refuses redirects, validates answer choices, and reuses saved results. Do not put the credential in the browser or a committed file. There is no automatic or scheduled background search.

Known limitation: this trial's initial URL/ID duplicate check missed cross-board reposts. The final human employer/title review removed them before document creation. Use canonical employer/title and existing requisitions before future paid screening. The helper now also checks available canonical metadata. Reused results are for these captured adverts; new advert versions need a fresh ID or an explicit cache refresh.

TypeSafe output is evidence to review, not an eligibility decision. For example, the general/specialist question can overlook firm practical requirements. The local review rejected ASUS (marketplace tenure), Trisura (commercial insurance tenure) and Manulife (graphic design requirement), and flagged clinical/degree gaps. Numerical experience bands describe the lower bound, not full qualification. No accuracy rate is claimed.

Source JSON contains the advert text as retrieved on 19 September. results.json records API outputs and usage; review.json records the local disposition and source hash. Employer-facing documents and job records contain only independently reviewed facts. All later application screens remain unverified.
