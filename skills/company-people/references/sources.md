# Sources

Every way this skill finds people, in the order to try them. Cheap sources come first: they answer in seconds, never block, and often settle a role alone. Move down a tier only for roles still open. Cost and speed are starting values; reliability is "untested" until a run proves it. Update this file from the learnings log.

**Cost key:** Free = no limits seen. Rate-limited = blocks after a few calls. Slow = minutes or more. Paid = needs a signup or credits; ask the operator first.

## Tier 1: direct lookups (seconds, no blocking)

| Source | How to query | Gives | Cost |
| --- | --- | --- | --- |
| Clearbit company lookup | `curl -s "https://autocomplete.clearbit.com/v1/companies/suggest?query=<name>"`. Remove Ltd, Inc, LLC, GmbH and similar from the name first | Domain, logo, name variants | Free |
| Company site: team, about, leadership | Fetch `/sitemap.xml` and follow a sitemap index to its child sitemaps. Open pages whose URL has team, about, leadership, company, people, founders, board, then the newest blog and news posts, where hires and leadership changes are announced. One page a second | Names, titles, dated announcements, often LinkedIn links | Free |
| Company site: legal notice | `/impressum`, `/legal`, `/legal-notice`, `/terms`, `/privacy`. In much of Europe the law makes the site name its managing directors here | Legal name, registry number, directors | Free |
| Registry officers | UK Companies House `/company/<number>/officers`; NZ Companies Office; French `recherche-entreprises.api.gouv.fr/search?q=<name>`; Belgian KBO; US SEC EDGAR Form D (`efts.sec.gov/LATEST/search-index?q="<company>"&forms=D`) | Officers with appointment and resignation dates | Free |
| Wikidata (larger companies) | `curl -s "https://www.wikidata.org/w/api.php?action=wbsearchentities&search=<name>&language=en&format=json"`, then the entity's claims: CEO P169, founder P112, website P856 | CEO, founders | Free |
| Google News feed | `curl -s "https://news.google.com/rss/search?q=%22<company>%22+(appoints+OR+hires+OR+CEO+OR+CTO)&hl=en-US&gl=US&ceid=US:en"`. Add `+when:365d` to limit to the last year | Dated appointment and funding news | Free |
| GitHub org | `curl -s "https://api.github.com/orgs/<org>/public_members"`, then `/users/<login>` for each name and bio; top committers from `/repos/<org>/<repo>/commits` | Engineers, sometimes the CTO | Free; 60 calls an hour without a token |
| LinkedIn company page | Open `linkedin.com/company/<slug>` in Playwright, logged out | About, size band, HQ, sometimes a few employees | Free; may show the sign-in wall |

## Tier 2: search engines (seconds each, block after a few queries)

Start with your web search tool and use its links, not its summary. Browser engines (Brave, Bing, DuckDuckGo, Mojeek, Startpage in Playwright) are a fallback: in tests they blocked after 0–3 queries. Move to the next engine at the first block.

| Query | Finds |
| --- | --- |
| `site:linkedin.com/in "<company>" "<title>"` for each title from Step 2, then without a title | LinkedIn profiles: "Name – Title – Company" |
| `site:theorg.com "<company>"` | Org chart, often for startups |
| `"<company>" site:wellfound.com OR site:crunchbase.com OR site:producthunt.com` | Founders and early team |
| `"@<domain>" -site:<domain>` | Staff addresses and names on other sites |
| `"<company>" (podcast OR webinar OR speaker OR keynote)` | People who speak for the company now |
| `"<company>" ("response from" OR "reply from") site:g2.com OR site:capterra.com OR site:trustpilot.com` | Staff replying to reviews under name and title |
| `site:<domain> filetype:pdf` | PDFs whose Author field may name staff (read with `exiftool` or `pdfinfo`) |
| `"<company>" site:x.com OR site:bsky.app` | Bios that name the company |
| `"<company>" (patent OR inventor)` | Inventors: often the technical founders |

## Tier 3: slow or heavy (minutes to hours)

| Source | How | Gives | Cost |
| --- | --- | --- | --- |
| Full site crawl | Every sitemap page, one a second: blog authors, case studies, careers ("you'll report to …") | Names missed by team pages | Slow on large sites |
| Old team pages | Common Crawl index for `<domain>/team*`, `/about*` (if the contact-enrichment skill is installed, its `scripts/cc_scan.py` fetches old copies; otherwise query `index.commoncrawl.org` directly), or the Wayback Machine if it answers | People who left; useful as warm-intro routes | Slow; Wayback often blocks |
| Document metadata in bulk | Download the site's PDFs and Office files, read Author and LastModifiedBy | Staff names | Slow |
| Self-hosted SearxNG | If the operator runs one: `curl "http://localhost:8888/search?q=<query>&format=json"`. Sends one query to many engines; keep Google and Bing out of its engine list, as they block it for weeks | Same as Tier 2 without the blocks | Free; needs setup |

## Tier 4: needs the operator

| Source | Why it waits |
| --- | --- |
| LinkedIn "People" tab | Needs a login. Ask the operator to paste the list from their own session |
| Apollo, RocketReach, ZoomInfo and similar | Signup or credits |

## Reliability seen

| Source | Runs | Result |
| --- | --- | --- |
| Company site incl. blog posts | 1 (Wodify) | Settled CEO and founder in about a minute |
| Browser search engines | 2 | All blocked or failed; web search tool worked |
| LinkedIn profile, Playwright | 2 | Sign-in wall both times; curl returned the page once |
