# Activities & Organizations Associated with Dollars

Derived from `index/dollars.csv` (170 rows) + `index/summaries_full.jsonl` (activity descriptions, model-extracted, unverified). Each row cites the document the figure appears in and the orgs co-occurring on that document.

## Activity-to-dollar mapping (readable form)

| Activity | Dollars (doc) | Orgs |
|---|---|---|
| USAID digital development (Geospatial, Digital Strategy 2020-2024) | **$100B**, **$82M**, **$5M** (ddi-digital-development) | USAID, Google/Geospatial |
| USAID Information Integrity and Resilience (IIR) OKRs | **$20M**, **$2M**, **$1M**, **$1.5M** (agency-information-integrity-efforts) | USAID, Meta/Google/YouTube |
| USAID–YouTube–Internews pilot (RDMA, SE Asia Media & HR) | **$170k** (×3 mentions, e1880c92fa92); **$170k + $1M + $500k** (20220921 synergies) | USAID, YouTube, Internews |
| USAID–Google–YouTube talking points / Ukraine crisis support | **$10M**, **$45M**, **$5M**, **$10M**, **$10M** (talking-points-asks) | USAID, Google, YouTube |
| Belarusian independent media round table (Sept 8, 2023) | **$14,996,730** (ata-belarusian-orgs) | USAID, Meta, Google, Internews |
| Disinformation response across bureaus (Feb 2022) — Ukraine media/resilience | **$2.88B** (media program), **$60M**, **$12M**, **$450M**, **$5.8M**, **$79.8M**, **$24M** (3a-IM) | USAID, Ukraine, Meta/YouTube |
| USAID LAC Bureau – Meta meeting (Apr 9, 2024) | **$1B** (apr-09-24-briefer, likely Meta investment / pledge context — not a USAID figure) | USAID, Meta, Honduras/Guatemala/Salvador, LAC |
| USAID/Google follow-up questions (mis/disinformation, Ukraine) | **$5M** (usaid-follow-up-questions-google) | USAID, Google |
| Digital/tech development talking points (Jan 2021) | **$1M**, **$250K** (chatlog Machleder/Meils) | USAID, Google/Meta |
| Harmful-speech monitoring methodology (Facebook, Twitter, YouTube) | **$9,000**, **$9,600**, **$39** + **$500** (methodology pilot) | USAID, Facebook, Twitter, YouTube |
| USAID disinformation primer (context unclear) | **$78B**, **$2.4B**, **$8.05B**, **$23.8B**, **$3B**, **$8B** (usaid-disinformation-primer) | USAID |
| Disinformation activity data sheet (Internews) | **$464,368**, **$15M**, **$3.5M**, **$5M**, **$1.5M**, **$2.1M** | USAID, Internews |
| FMI engagement (~$30M, context: engagement content) | **$30M** (fmi-engagement-content) | USAID, Meta/YouTube |
| 5i-MDA response to Feb 2022 disinfo incident | **$358M**, **$8M** (fbs-5i-mdm-response) | USAID |
| USAID administrative/agency overhead (dinner invites, governance) | **$220** (dinner invite re-invite) | USAID, YouTube |

## What this is and isn't

- This is **not** a budget allocation table. Dollar figures appear as prose inside documents; the only defensible per-activity association is what the document itself describes.
- No figure is tagged per-organization by the mirror; "orgs" above are co-occurring entities on the document, not "the org spent $X."
- The April 2024 briefer's $1B is Meta-side (Meta's investments/initiatives, per the briefing context), not USAID dollars spent.
- Billions in the primer ($78B/$2.4B/$8.05B etc.) are likely market/industry-context references, not USAID budget line items.
- 43-scanned/OCR-skipped documents contribute no dollar figures here.
- Aggregates would be misleading; the numbers are qualitative-context, not a ledger.

## Caveats

- Entity/org tagging and summaries are model-extracted, unverified.
- Dollar formatting in some rows is truncated (e.g., "$170", "$1.5M").
- The full 170-row source is `index/dollars.csv`; see it for every amount with its parent doc and context.
