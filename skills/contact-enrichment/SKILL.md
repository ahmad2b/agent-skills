---
name: contact-enrichment
description: Find a person's work email, phone and other ways to reach them, starting from a LinkedIn URL or a name plus company, using only free public sources (DNS, company sites, GitHub commits, registries, search snippets). Use this whenever the user wants contact details for a prospect, lead, founder, executive or decision-maker; asks to "find the email" or "enrich" a LinkedIn profile; wants to check an email Apollo, RocketReach or similar returned; or wants warm-intro routes to someone at a company, even if they don't say "research".
---

# Contact enrichment

Run Steps 1 to 7 in order, once per contact. Stop early only where a step's **Exit** line says so. Return the result in the format in `references/report-template.md`.

- **Model:** use a Sonnet-class model or stronger. In tests a small model stopped at Step 1, while a Sonnet-class model found the email Apollo returned.
- **Several contacts:** one subagent per contact, each with its own scratch folder.
- **Evidence:** every email, phone and claim needs a source URL or a command output. No evidence: write "guess" next to it and give a confidence.
- **Rules marked (starting value)** have not been tested yet. Follow them, then log what happened so they can be tuned.
- **After each run:** if anything behaved differently from this skill (a source broke, a new source worked, a rule was wrong), write it under Learnings in the report. If the skill folder is writable, also add a row to `references/learnings-log.md`, and edit the step if it changes how the step works.
- **If instructions conflict:** the operator's instructions win, then this skill, then your own judgement.

## Operating rules

**Tools**

- **Web search:** start with your web search tool: it is the only search that kept working in tests. Use the links it returns, not its written summary; open the page and read the fact there, because its summaries have mixed up names. When it misses, try the same query in browser engines through Playwright (Brave, Bing, DuckDuckGo, Mojeek, Startpage), but expect blocks: in tests they blocked after 0–3 queries. Move to the next engine at the first block. Engines index different pages: in one test only Brave had the LinkedIn profile.
- **LinkedIn public pages:** open them in Playwright, logged out. If Playwright gets the sign-in wall, fetch the same URL with curl, still logged out (`curl -sL -A "Mozilla/5.0" "<url>"`), and read the name, headline and company from the page title and `og:` tags. If both get the wall, use search snippets.
- **Browser:** Playwright, for pages that return 403 to curl or need JavaScript.
- **Shell:** dig, curl, python3 -I. Use RDAP over curl when there is no whois binary.
- **Scripts in this skill:** `scripts/domain_health.sh`, `scripts/cf_decode.py`, `scripts/cc_scan.py`.

**Never**

- Log in to any site. Opening a public LinkedIn profile in Playwright is fine (Step 1); signing in is not.
- Run SMTP mailbox checks without the operator's go-ahead (Step 6).
- Solve or get around a CAPTCHA. A 429 response or a "checking your browser" / "Just a moment" page counts as a block too. Stop using that site for this run and log it.
- Put a home address in the output. Registries show them: copy names and roles only.
- Sign up for anything or spend a paid credit without the operator's go-ahead.

Rate limits and how to query each source: `references/sources.md`.

## Input and output

**Input:** a LinkedIn profile URL, or a full name plus a company name or website. Optional: what the operator wants beyond the work email.

**Output:** one record per contact. Leave a field empty rather than filling it with a guess that has no support.

| Field | Content |
| --- | --- |
| identity | Full name, current company, title, location, LinkedIn URL |
| identity_confidence | Percent from the Step 1 scale, plus the evidence |
| contact_type | funded_tech, established or sole_trader (Step 1) |
| domain | Email domain, mail provider, pass or fail and why |
| pattern | The pattern, with each real address and its URL |
| email_candidates | Ranked: address, confidence, reason (may be empty) |
| verification | Method and result, or "not verified" and why |
| phones | Number, type (switchboard, direct, mobile, partial), source |
| other_channels | Socials, newsletter, podcast, speaker pages |
| warm_intros | People or firms, their tie to the contact, source |
| do_not_use | Addresses or domains that look valid but fail (stale, parked, wrong person) |
| source_log | Each technique tried: hit, miss or blocked |

## Step 1: Confirm identity and classify the contact

Goal: know who the person is, where they work now, and which contact type they are.

1. Get the name, title and company from the profile:
    - Open the profile URL in Playwright and read the name, headline, current company and location. If LinkedIn redirects to its sign-up or sign-in wall, don't sign in: fetch the URL with curl (Operating rules), then go to the next bullet if that is walled too.
    - Search the exact URL: `"linkedin.com/in/<slug>"`. Search engines index profile pages; the result title usually reads "Name – Title – Company" and shows the location. Try each engine in turn until one returns the profile.
    - If the slug holds the name (`jane-doe-4a1b2c`), also search `"<slug>" "<full name>"`.
    - Don't search a short slug alone (`jdoe`): it returns other people.
    - Still no name → stop and ask the operator for the person's name or company. Don't guess one.
2. Search `"<full name>" "<company>"` and `"<full name>" <title>` to find press, bios and announcements.
3. Tie the person to the company. Take the strongest evidence you found and read its score off this scale:

| Evidence found | Identity confidence |
| --- | --- |
| The company's own site links to this exact LinkedIn profile | 95% |
| A company registry lists the person as director or officer | 90% |
| Two or more separate press pieces name the person with this company and title | 85% |
| One press piece, or search snippets only | 70% |
| Snippets disagree on the company or title | 50% |

If evidence from two different rows agrees, add 5 points, up to 98%. All values are starting values.

4. Check for namesakes. Search `"<full name>" <city>`. If someone with the same name works in the same city or industry, put them in do_not_use with their company and domain.
5. Check for broker mix-ups. If a data broker ties the person to a company with a similar name, use the registry and the company's own site to see which company is theirs. Put the wrong company's domain in do_not_use.
6. Pick the contact type. It decides which sources Steps 3 and 4 try first.

| Type | Signs | Look here first |
| --- | --- | --- |
| funded_tech | Funding rounds, a product company, an engineering team (a public GitHub org is a bonus, not required) | GitHub commits (Step 4), then careers and partner pages (Step 3) |
| established | Trading 10+ years (starting value), mid-size, member of a trade association | Association and legal pages (Step 3), then broker format snippets (Step 4) |
| sole_trader | One or two people, no press, lapsed domains or patents, no GST or VAT registration | Expect no work email. Run Step 2; if it fails, go to Step 7 |

**Exit:** identity confidence below 70% → stop. Report the possible people found and the one fact that would tell them apart.

## Step 2: Find the domain and check its health

Goal: a domain the company owns today and that receives mail. Check every domain, including ones from a paid tool or the company's own contact page. Both have handed us dead domains.

1. List candidate domains: the website domain, country versions (.co.nz, .com.au, .fr), old brand names, and domains seen in commits or press.
2. For each domain run `bash scripts/domain_health.sh <domain>`. It prints MX, SPF, DMARC and the RDAP registrant.
3. Mark the domain pass or fail. It passes only if all three checks pass.

| Check | Pass | Fail |
| --- | --- | --- |
| Owner (RDAP registrant) | The company. Or the owner is hidden, and the live site on the domain is the company's, or the MX host carries the company's name (`acme-com.mail.protection.outlook.com`) | Another company or a reseller |
| MX | A mail provider: Google, Microsoft 365, Proofpoint, Mimecast or similar | No MX, or a parking service (park-mx.above.com, Sedo, ParkingCrew, a GoDaddy lander) |
| SPF | Lists real senders | Allows only an address that can't send, and ends in `-all` |

4. Write down the mail provider. Step 6 reads results by it:
    - Google Workspace: a mailbox check gives a clear valid or invalid.
    - Microsoft 365: often accepts every address, so checks come back unknown.
5. If an old domain's MX points to the same mail tenant as the main domain, it is an alias: mail to either reaches the same inbox. Note it, but build candidates on the main domain.

**Exit:** no domain passes → mark the contact "no email route", put every failed domain in do_not_use, skip Steps 3 to 6, and go to Step 7.

## Step 3: Look for an address the company publishes

Goal: the person's own address, or colleagues' addresses, published by the company or by a group it belongs to. A published address beats any guess.

1. Crawl the whole site. Fetch `/sitemap.xml` (follow any sitemap index) and pick one host (`www.` or the bare domain, not both). Fetch one page at a time, about one a second: team, careers, press, contact and legal pages first, then the rest. If curl gets 403, use Playwright. If the site starts returning 429s, stop the crawl and keep what you have. Pull every address at the company's domains with a regex. Pages that held addresses in past runs:
    - Careers and "join the team" pages ("email your CV to …")
    - Partner and reseller pages
    - Legal notice, privacy policy, terms (publication director, privacy officer)
    - Contact pages, including regional offices
    - Blog author pages: the URL slug is often the author's email (`/author/jane-doeacme-com` → jane.doe@acme.com)
2. If the site blocks both curl and Playwright, or has no sitemap, read old copies from Common Crawl: `python3 -I scripts/cc_scan.py <domain> "<first>|<last>"`. It is slow (hours for hundreds of pages): run it in the background, carry on, and read what it has written after an hour at most.
3. Decode hidden addresses. A link to `/cdn-cgi/l/email-protection#<hex>` hides an address: `python3 -I scripts/cf_decode.py <hex>`.
4. Search the company's press releases on newswires and syndication sites: `"<company>" announces`. The media contact block at the bottom often gives a staff member's full address.
5. Search member pages of the company's industry associations (trade bodies, chambers of commerce): `"<company>" member` plus the association name. Decode hidden addresses there too.
6. Search `"<full name>" "@<domain>"` and `"<full name>" email`. These usually return nothing. Log the miss and move on.

**Exit:** the person's own address is published on a domain that passed Step 2 → give it 95%, skip Steps 4 and 5, and go to Step 6. Keep colleague addresses either way: Step 4 uses them.

## Step 4: Work out the email pattern

Goal: the company's address format, backed by at least 2 real addresses of named people.

1. GitHub (try first for funded_tech). Find the org, list its repos, read the commit authors:

```bash
curl -s "https://api.github.com/search/users?q=<company>+type:org"
curl -s "https://api.github.com/orgs/<org>/repos?per_page=100"
curl -s "https://api.github.com/repos/<org>/<repo>/commits?per_page=100"
```

Keep author emails at the company's domains. Drop `noreply.github.com` addresses and contractors' domains. If the company name finds no org, try old brand names. Without a token you get 60 requests an hour.

2. Add the colleague addresses found in Step 3.
3. Search `"<company>" email format`. RocketReach, ContactOut and Prospeo snippets show pattern shares, for example "first.last 95%". Read the snippet only: their pages block fetching.
4. Name the pattern from the real addresses:

| Real address | Pattern |
| --- | --- |
| jane.doe@ | first.last |
| jane@ | first |
| jmd@ | initials |
| tom.reed@ (Thomas) | first.last with the short first name, so try the person's usual short name too |

5. When sources disagree, the company's own addresses (commits, its site, association pages) beat broker percentages. If early staff use one style (initials or first name) and later staff another, founders often keep the early style: add it as candidate 2.

**Exit:** fewer than 2 real addresses and no broker snippet → go on to Step 5 anyway; every candidate there scores as a guess with no company evidence.

## Step 5: Rank candidates

Goal: 3 to 6 addresses, ranked, each with a confidence and a one-line reason.

1. Write the candidates: the Step 4 pattern first, then first.last, first, flast, f.last, firstl and initials, skipping repeats. Add first@ or initials@ as a founder alias only if Step 4 found early staff using that style.
2. Score each one:

| Evidence for the address | Confidence |
| --- | --- |
| Published by the company, with the person's name, on a domain that passed Step 2 | 95–98% |
| Matches a pattern seen in 3+ company addresses, and broker shares agree at 90%+ | 85–95% |
| Matches a pattern seen in 2 company addresses, or broker shares alone at 85%+ | 70–85% |
| A minority pattern with some evidence (broker share 5–15%, or an early-staff style) | 5–15% |
| No company evidence at all | under 10% |

The values are starting values; tune them from the learnings log.

3. Adjust:
    - Microsoft 365 domain and no company addresses found: subtract 10 points, because Step 6 can't confirm it. (Starting value.)
    - The company's own addresses show more than one pattern (for example first.last and first): rank by the broker majority, cap the top candidate at 80%, and put the other company pattern second. (Starting value.)
    - The pattern is first@ and another staff member shares the person's first name: first@ belongs to whoever joined first. Rank first.last above first@ and subtract 20 points from first@. (Starting value.)
4. Never list an address on a do_not_use domain.

## Step 6: Verify the top candidate

Goal: confirm the top candidate with the cheapest method available. No method below has been run in a test yet: the order is a plan (starting value).

1. Use the first method in this list that is available:

| Method | Available when | How |
| --- | --- | --- |
| Verification API (Reacher hosted, ZeroBounce, NeverBounce, MillionVerifier) | The operator has set up a key | Check the top 1 or 2 candidates only |
| Self-hosted Reacher on a VPS, or through a SOCKS5 proxy, with port 25 open | The operator has set it up | A few checks a minute per domain; cache every result |
| SMTP check from this machine | Port 25 connects (test IPv4 and IPv6 separately: `nc -4 -vz -w5 <mx> 25`, then `nc -6`; they can differ) and the operator approves | Top 2 candidates only, Google Workspace domains only; stop at the first clear answer |
| One paid lookup (Apollo, RocketReach, Prospeo) | The operator approves the credit | Run Step 2 on the domain it returns before trusting it |
| None of the above | Default | Write "not verified: no method available" |

2. Read the result by the mail provider from Step 2:
    - Google Workspace: "valid" means keep it. "invalid" means drop it.
    - Microsoft 365 or any catch-all: "accept-all" or "unknown" proves nothing. Keep the Step 5 confidence.
3. Invalid → check the next candidate. After 3 invalid results (starting value), stop and report the rest as not verified.
4. Don't use Gravatar as a check. It found nothing even for known-real work addresses.

## Step 7: Find other channels and warm intros

Goal: every other way to reach the person, and the people who can introduce us. Do this for every contact. When Step 2 found no email route, this is the main result.

1. Look the company up in its country's registry (`references/sources.md`). Record directors, officers, the largest shareholders and investors. Names and roles only.
2. Search `"<company>" funding` and `"<company>" board`. Funding news names investors and new board members. Recruiter case studies name who placed the executive. Each one is a possible warm intro.
3. Phones:
    - Switchboard: take it from the company's legal, contact or regional pages.
    - Mobile: broker snippets sometimes show the start of it (for example "+61 417 66..."). Record it as "partial"; the full number needs a paid lookup.
    - Check each number belongs to this person, not to a namesake from Step 1.
4. Personal channels. Search `"<full name>"` with substack, podcast and speaker:
    - Substack: read `https://<handle>.substack.com/feed` and `/api/v1/archive`. Post bylines carry the bio and X handle.
    - X, Bluesky and Mastodon bios, a personal GitHub, a personal site.
    - Speaker, podcast, webinar, award and jury pages.
    - For established and sole_trader contacts, stop after 3 searches here: in tests they had almost no personal footprint.
5. People close to them: co-founders, co-inventors on patents (search the country's patent office), the PR agency named on announcements, frequent co-hosts.
6. Hooks: note what the person says they focus on (headline, recent posts, podcast topics), for the operator's message.

## Report

Write the report with the template and worked example in `references/report-template.md`. Put the answer first: the best email, its confidence, and whether it is verified.
