# Sources

Where each source is, and how far to trust it. High means it gave correct results every time it applied in tests.

| Source | How to query | Gives | Reliability |
| --- | --- | --- | --- |
| DNS and RDAP | `scripts/domain_health.sh` (Step 2) | Mail provider, SPF, DMARC, registrant | High |
| Company website | Sitemap crawl (Step 3) | Published addresses, phones | High |
| Association member pages | Step 3 | Named staff addresses | High when present |
| GitHub API | Step 4 | Real staff addresses | High when an org exists |
| NZ Companies Office | `app.companiesoffice.govt.nz/companies/app/ui/pages/companies/search?q=<name>&mode=standard`; take the id from `viewCompanyDetails('<id>')`, then open `/companies/<id>/directors` and `/shareholdings` | Directors, shareholders | High |
| Belgian KBO | kbopub.economie.fgov.be, search by company name or number | Directors and roles, phone | High |
| French registry | `https://recherche-entreprises.api.gouv.fr/search?q=<name>`; also takes a director's name | SIREN, directors, their other companies | High |
| Australian ABR | `abr.business.gov.au/Search/ResultsActive?SearchText=<name>`, then `/ABN/View?abn=<abn>` | ABN, status, GST, state | High; officers need a paid ASIC extract |
| IP Australia patents | ipsearch.ipaustralia.gov.au in Playwright; wait 5 seconds for it to render | Inventors, applicant, attorney | High |
| US companies (untested) | SEC EDGAR full-text search for the company's Form D (`efts.sec.gov/LATEST/search-index?q="<company>"&forms=D`); state business registries through OpenCorporates search snippets | Executive officers and directors of funded US companies | Untested |
| UK Companies House | `find-and-update.company-information.service.gov.uk/company/<number>/officers` | Officers, appointment dates | High |
| Substack | Step 7 | Bio, X handle, location hints | High when it exists |
| Broker snippets (RocketReach, ContactOut, Prospeo, ZoomInfo) | Search `"<company>" email format` or `"<name>" "<company>" email` | Pattern shares, masked emails, phone prefixes | Medium: patterns right, but sometimes tied to the wrong person or company |
| Common Crawl | `scripts/cc_scan.py` (Step 3) | Old copies of pages | Medium; slow |
| Wayback CDX | `web.archive.org/cdx/search/cdx?url=<domain>/*` | Old pages | Low: blocked at once |
| Gravatar | Not used (Step 6) | — | Low: no hits on work addresses |

## Rate limits seen

| Source | What happened | Rule |
| --- | --- | --- |
| Brave Search (browser) | CAPTCHA after 2–3 queries; had a LinkedIn profile other engines missed | Rotate with the other engines; move on at the first CAPTCHA |
| Bing, Mojeek, Startpage (browser) | Not tested yet | Rotate with the others; log how many queries each allowed |
| DuckDuckGo HTML | Blocked after 2 queries; sometimes empty | Rotate with the others |
| GitHub API, no token | 60 requests an hour; user search unreliable | Search for the org, then read its repo commits |
| Common Crawl index | Often times out (504); 400 pages took about 2 hours | Use only as the Step 3 fallback; run it in the background |
| Company sites | A 6-thread crawl got 429s and a "Just a moment" page | One page at a time, about one a second |
| Wayback Machine CDX | Blocked (429) after the first burst | At most 2 requests a run |
| RocketReach, ContactOut, ZoomInfo pages | 403 every time | Never fetch; read their snippets in search results |
