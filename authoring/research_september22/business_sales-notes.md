# Business, sales and marketing research — 22 September 2026

Final merge input: `business_sales.json` only. Intermediate `business_sales-new.json`, `business_sales-jobbank.json` and `business_sales-indeed.json` are superseded snapshots and include subsequently excluded records.

## Final results
- 63 distinct retained adverts: 24 Business development & technical sales, 39 Marketing & campaign coordination.
- 38 provisionally skilled marketing roles: 36 duties-matched NOC11202 and 2 tentative operational/e-commerce matches.
- 9 software-sales roles retain tentative NOC62100 / TEER2 only where the advert describes product explanation, advice or demonstration. These remain Verify first, never an immigration determination.
- 16 records have no assigned NOC/TEER: 15 primarily lead-qualification sales roles and PharmAchieve mixed office/marketing coordination. They must not count as confirmed TEER0–3 jobs.
- 28 hard-gap records were removed to `business_sales-excluded.json`, with explicit reasons.
- 35 retained records have no exact URL/employer-title match in the recovered jobs/history/held/completed buckets. 28 match previous records; preserve their existing application state. Matches are hints, not evidence of a new vacancy.

## Method and currentness
Read employer/ATS material where available (Givex, Okta, MDPI), then individual LinkedIn/Indeed adverts and employer-posted Job Bank vacancies. LinkedIn and Indeed application buttons were visible; final submission forms were not tested. Do not describe an accessible advert as a guaranteed open application.
Job Bank NOC11202 Toronto-area search returned 93 distinct posting links across four pages, all downloaded and screened. Direct Python urllib access worked when web.open failed. HTML/text evidence is under `marketing-jobbank/`; first-page catalog is `marketing-jobbank-catalog.html`. 22 initially selected Job Bank additions became 11 after stricter qualification review. 369 Secure duplicated an already found LinkedIn role and was ultimately excluded for mandatory Adobe knowledge.
Job Bank postings have explicit advertised-until dates. HOVR closed September21 and was excluded. SalesGamma expires today September22 and needs same-day checking. Old June/July posting dates were not automatically discarded when the current employer advert had a future September/October deadline. Holiday Inn Woodbridge old/new postings were deduplicated to the newer September21 vacancy.
Job Bank partner-only summaries were followed to the original board where useful; unknown full requirements were not treated as qualification proof. V-CAN has Toronto text but a BC postal code and remains Verify first. The Amity advert looked freshly listed but contained a Summer/Fall2020 start, so was rejected.
SalaryMinAnnual for Job Bank hourly jobs is a calculation from the published minimum weekly hours times52, not a promised salary. Part-time hours unknown means null. Base and commission/OTE are separated wherever the advert specifies them; OTE is never treated as guaranteed base.

## Qualification and ranking limits
A marketing degree, freelance WordPress/PPC work, research/writing, and customer-facing experience support retained candidates. Generic one-year marketing requirements still need the freelance dates and work scope substantiated. Advanced Excel functions, basic Canva, unknown employer systems and precise commute conditions remain visible verification gaps. The dataset does not claim every requirement is met.
Known mandatory multi-year specialist work, established outbound-sales history, design software expertise, driving licences, mandatory French, and substantial supervision were rejected rather than padded into the shortlist. French described only as preferred/asset is retained with the competitiveness gap.
Fit scores compare Daniel’s evidence to the advert; they are not a percentage chance of interview or hire. Career scores express ESG/environment preference and must not be mistaken for job legitimacy or probability. Employer green-job labels are self-reported and not independently verified.

## NOC rationale
Marketing campaign planning, content, publicity and campaign research generally match official NOC11202 (TEER1). MinsterFB and Stormtech remain tentative because operational work may dominate. No marketing title alone establishes its NOC.
Official NOC62100 (TEER2) covers technical sales involving explanation/advice on technical goods or services. Merely booking meetings for a SaaS company is insufficient: fifteen retained sales records have null NOC and TEER. Nine stronger product-discussion adverts remain tentative rather than confirmed.
Official source URLs are included per record.

## Removed after final review
- **LEAP Legal Software — Business Development Representative**: Requires CRM/professional-services sales exposure not established. [4465772577](https://ca.linkedin.com/jobs/view/business-development-representative-bdr-at-leap-legal-software-4465772577)
- **Archon Systems — Sales Development Representative**: Requires one year sales experience and CRM record; no relevant sales tenure established. [4458992290](https://ca.linkedin.com/jobs/view/sales-development-representative-at-archon-systems-inc-4458992290)
- **Vena Solutions — Sales Development Representative 1**: Requires outbound cold-calling experience not established. [4462888756](https://ca.linkedin.com/jobs/view/sales-development-representative-1-at-vena-solutions-4462888756)
- **Riverside — Business Development Representative**: Requires outbound prospecting experience not established. [4442888821](https://ca.linkedin.com/jobs/view/business-development-representative-at-riverside-4442888821)
- **Tag — Social Media Coordinator**: Requires proficiency in social-media management and measurement tools; advert body also says Senior. [4461302100](https://ca.linkedin.com/jobs/view/social-media-coordinator-at-tag-4461302100)
- **Fuji Spray — Junior Marketing Coordinator**: Requires Photoshop, Illustrator and InDesign proficiency not established. [4460614838](https://ca.linkedin.com/jobs/view/junior-marketing-coordinator-at-fuji-spray-4460614838)
- **Colliers — Marketing Coordinator**: Requires intermediate InDesign proficiency not established. [4460533984](https://ca.linkedin.com/jobs/view/marketing-coordinator-at-colliers-4460533984)
- **Bather — Digital Marketing Coordinator**: Requires fashion experience, email platform experience and digital-agency coordination not established. [4464534107](https://ca.linkedin.com/jobs/view/digital-marketing-coordinator-at-bather-4464534107)
- **Klick — Paid Social Coordinator**: Explicit one-year hands-on paid-social ownership required; PPC alone does not demonstrate it. [4463547346](https://ca.linkedin.com/jobs/view/paid-social-coordinator-at-klick-4463547346)
- **Canaan Inc. — CRM Marketing Coordinator**: Requires one to two years customer relationship management experience not established. [Advert](https://ca.indeed.com/viewjob?jk=2c082ec3f88dccbe)
- **CI Financial — Digital Marketing Coordinator**: Requires one to three years financial/media/agency experience not established. [4461316319](https://ca.linkedin.com/jobs/view/digital-marketing-coordinator-at-ci-financial-4461316319)
- **XR Extreme Reach — Campaign Services Activation Coordinator**: Requires understanding of broadcast traffic procedures not established. [4466913236](https://ca.linkedin.com/jobs/view/campaign-services-activation-coordinator-at-xr-extreme-reach-4466913236)
- **FDM Group — Marketing Executive**: Requires email campaign and CRM/automation experience not established. [4464792941](https://ca.linkedin.com/jobs/view/marketing-executive-at-fdm-group-4464792941)
- **369 Secure Ltd. — Digital Media Analyst**: Requires Illustrator/Photoshop proficiency not established. [4464157649](https://ca.linkedin.com/jobs/view/digital-media-analyst-at-369-secure-ltd-4464157649)
- **WellnessLiving — Marketing Operations Coordinator**: Requires SaaS/technology marketing or operations experience and web-form/CRM workflows not established. [4465220019](https://ca.linkedin.com/jobs/view/marketing-operations-coordinator-at-wellnessliving-4465220019)
- **David Health International — sales and promotions coordinator**: Requires two to under three years relevant marketing experience not established. [3631422](https://www.jobbank.gc.ca/jobsearch/jobposting/49964449)
- **MTFX INC — sales and marketing coordinator**: Requires two to under three years relevant marketing experience and Salesforce not established. [3646707](https://www.jobbank.gc.ca/jobsearch/jobposting/50072374)
- **X&H Construction — marketing coordinator**: Lists Photoshop as job technology knowledge; proficiency not established. [3611005](https://www.jobbank.gc.ca/jobsearch/jobposting/49812300)
- **RE/MAX Hallmark Realty Ltd. — marketing specialist**: Lists Illustrator and Mailchimp as job technology knowledge; proficiency not established. [3651012](https://www.jobbank.gc.ca/jobsearch/jobposting/50111783)
- **Cotti Coffee — marketing coordinator**: Lists supervision of one to two people; supervisory readiness not established. [3660823](https://www.jobbank.gc.ca/jobsearch/jobposting/50194542)
- **Global Media Communications — marketing coordinator**: Lists supervision of one to two people and physical demands; supervisory readiness not established. [3675517](https://www.jobbank.gc.ca/jobsearch/jobposting/50309868)
- **M&K Media — media coordinator**: Requires two to under three years relevant experience and supervises staff. [3605254](https://www.jobbank.gc.ca/jobsearch/jobposting/49812671)
- **Precision Landscaping — marketing specialist**: Requires two to under three years relevant experience; Photoshop/MS Access not established. [3612499](https://www.jobbank.gc.ca/jobsearch/jobposting/49823311)
- **Stage Right Home Furnishings Inc. — social media coordinator**: Requires two to under three years relevant experience plus InDesign/QuickBooks. [3666844](https://www.jobbank.gc.ca/jobsearch/jobposting/50252516)
- **Space Monkey — marketing coordinator**: Lists Dreamweaver/Illustrator/Figma/Mailchimp/Shopify technical knowledge not established. [3646929](https://www.jobbank.gc.ca/jobsearch/jobposting/50079904)
- **M.A.Y. Cosmetics Inc. — Electronic commerce (e-commerce) sales coordinator**: Lists Photoshop plus staff supervision/training not established. [3607975](https://www.jobbank.gc.ca/jobsearch/jobposting/49791450)
- **Canada Computers Inc. — Marketing Event Specialist**: Proven event/retail-marketing project experience required; end-to-end events not evidenced. [Advert](https://ca.indeed.com/viewjob?jk=05580af4ddd65c2e)
- **The Hazelton Hotel — Marketing Coordinator (Part-time)**: Requires business social-content, Photoshop and photography/digital-asset knowledge not established. [Advert](https://ca.indeed.com/viewjob?jk=2becd3966c607d9c)


## Additional rejected search coverage
Airwallex, Loopio, Netskope, Dandy, Rootly, Trolley, League, Litmus, Cohere and several other BDRs required established professional quota/B2B software sales; Ring required3+years. Madison, Ace Beverage and Children Believe had mandatory driving/car requirements; Spicers required3–5years and bilingual English/French; Trinity required3+life-sciences marketing; ShellCRM required3+years. RebekahPrice required2+years hands-onShopify/Meta/Klaviyo.
Job Bank exclusions also included NP Digital and BorderPass3–5years, Demarco5years+licence, Saltex broad Adobe stack+3–4reports, Convergine5–10reports, Intco2years+medical equipment sales/SAS, and AFÉSEO mandatory French. Mississauga/Brampton/Oakville/Bolton and other distant daily commutes were excluded. No commission-only opportunity was included.
No applications, employer messages or cover letters were produced by this research subtask.