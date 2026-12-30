---
name: company-people
description: For a given company, find the people who work there now and pick the ones in the roles the operator wants (CEO, CTO, founder, head of engineering, director, buyer and so on), using LinkedIn search results, the company's own site, registries, press and other free public sources. Use this whenever the user names a company (or a website or LinkedIn company page) and wants to know who works there, who the decision-maker is, who to contact, or wants a list of leads at that company, even if they don't say "people" or "LinkedIn". Hands the chosen people to the contact-enrichment skill to find their email and phone.
---

# Company people

Run Steps 1 to 6 in order, once per company. Stop early only where a step's **Exit** line says so. Return the result in the format in `references/report-template.md`.

- **Model:** use a Sonnet-class model or stronger. Small models stop at the first blocked page.
- **Several companies:** one subagent per company, each with its own scratch folder.
- **Evidence:** every person, title and "still works there" claim needs a source URL with a date if the page shows one. No evidence: don't list the person.
- **Rules marked (starting value)** have not been tested yet. Follow them, then log what happened so they can be tuned.
- **After each run:** if anything behaved differently from this skill, write it under Learnings in the report. If the skill folder is writable, also add a row to `references/learnings-log.md`, and edit the step if it changes how the step works.
- **If instructions conflict:** the operator's instructions win, then this skill, then your own judgement.

## Operating rules

**Tools**

- **Web search:** start with your web search tool: it is the only search that kept working in tests. Use the links it returns, not its written summary; open the page and read the fact there, because its summaries have mixed up names. When it misses, try the same query in browser engines through Playwright (Brave, Bing, DuckDuckGo, Mojeek, Startpage), but expect blocks: in tests they blocked after 0–3 queries. Move to the next engine at the first block. Engines index different pages: in one test only Brave had the LinkedIn profile.
- **LinkedIn public pages:** open them in Playwright, logged out. If Playwright gets the sign-in wall, fetch the same URL with curl, still logged out (`curl -sL -A "Mozilla/5.0" "<url>"`), and read the name, headline and company from the page title and `og:` tags. If both get the wall, use search snippets.
- **Browser:** Playwright, for pages that return 403 to curl or need JavaScript.
- **Shell:** curl, dig, python3 -I, and exiftool or pdfinfo if installed.

Every source, its exact query, and its cost and speed: `references/sources.md`.

**Never**

- Log in to any site. LinkedIn's company "People" tab needs a login, so this skill doesn't open it. If the operator has a list from their own logged-in session, they paste it in and Step 3 starts from it.
- Solve or get around a CAPTCHA. A 429 response or a "Just a moment" page counts as a block too. Stop using that site for this run and log it.
- Put a home address in the output. Registries show them: copy names, roles and dates only.
- Sign up for anything or spend a paid credit without the operator's go-ahead.

## Input and output

**Input:** a company name, website or LinkedIn company URL. Optional:

- Target roles (default: the top decision-maker, the top technical person, and the founders).
- How many people to return (default: up to 5 matched to roles, plus everyone else found in a short list).
- A pasted people list from the operator's LinkedIn session.
- Location, if the company has several offices.

**Output:** one company record plus a people table.

| Field | Content |
| --- | --- |
| company | Legal name, trading name, website domain, LinkedIn company URL, HQ city, size band, registry number |
| people | One row per person: name, title, LinkedIn URL, role match, current confidence, sources |
| picked | The people matched to the target roles, in priority order, with why |
| not_current | People who appear but have left, with the evidence they left |
| handoff | For each picked person: the input line for contact-enrichment |
| source_log | Each technique tried: hit, miss or blocked |

## Step 1: Pin down the company

Goal: one company, with its domain and LinkedIn slug, so later searches don't mix it up with a namesake.

1. Find the website and the LinkedIn company page. From a name, try the Clearbit lookup first (`references/sources.md`, Tier 1), then search `"<company>" site:linkedin.com/company` and `"<company>" official site`. If the operator gave one of them, find the other.
2. Read the site's legal notice, terms or privacy page for the legal name and registry number.
3. Open the LinkedIn company page in Playwright. Logged out, it often still shows the about text, website, industry, size band, HQ and a few employees. If it shows the sign-in wall, fetch it with curl (Operating rules), then fall back to the search result snippet.
4. Check the website and the LinkedIn page point at each other (the page lists the website; the site links the page). If they don't, look for a namesake: same name in another country or industry. Name it in the report so later searches can exclude it.
5. Find the registry entry for the company's country (UK Companies House, NZ Companies Office, French recherche-entreprises API, Belgian KBO, Australian ABR, US SEC EDGAR for funded companies). Note the legal name and number. Step 3 reads its officers.
6. Note the size band. It decides how deep Step 3 goes:

| Size (LinkedIn band or best estimate) | Expect | Search depth (starting value) |
| --- | --- | --- |
| 1–10 | Founders do every job; titles are loose | Registry officers plus the team page usually cover everyone |
| 11–200 | Clear C-level and heads of teams | All sources in Step 3 |
| 200+ | Many people per role; regional splits | Search by role and location; stop at the target roles |

**Exit:** two or more companies fit and nothing tells them apart → stop and ask the operator which one, giving each one's domain and city.

## Step 2: Decide which roles to look for

Goal: a list of titles to search for, per target role, that fits this company's size.

1. Start from the operator's target roles. If none were given, use the default.
2. Expand each role into the titles this company is likely to use. Examples:

| Target role | Titles to search |
| --- | --- |
| Top decision-maker | CEO, Founder, Co-founder, Managing Director, President, Owner, General Manager |
| Top technical person | CTO, VP Engineering, Head of Engineering, Engineering Director, Technical Director, Lead Developer (small companies) |
| Finance | CFO, Finance Director, Head of Finance, Controller |
| Operations | COO, Head of Operations, Operations Director |

3. In companies of 1–10 people, expect the founder to hold the technical or finance role. Look for a founder's background (engineer, accountant) before saying the role is empty.

## Step 3: Collect people, cheapest sources first

Goal: every named person tied to the company in a public source, with a title and a date.

`references/sources.md` lists every source in four tiers, cheapest and fastest first, with the exact query for each. Work down the tiers:

1. **Operator's pasted list,** if given: take each name, title and profile URL as a lead. Still check each one in Step 4.
2. **Tier 1, direct lookups:** run all of them. They take seconds and don't block. Most small companies are fully covered here.
3. **Tier 2, search engines:** only for roles still open after Tier 1, plus the plain `site:linkedin.com/in "<company>"` query once to catch people the site doesn't list. Result titles usually read "Name – Title – Company". Open a profile in Playwright when the snippet is cut off; if LinkedIn shows the wall, keep the snippet.
4. **Tier 3, slow sources:** only if a target role is still open, or the operator asked for everyone. Start Common Crawl or bulk downloads in the background and carry on.
5. **Tier 4:** don't run it. List what it would add in the report, so the operator can decide.

For every source, write one source_log line: **found** (with what), **empty** (searched, nothing there) or **not reached** (blocked or skipped, and why). An empty role only counts as empty if its Tier 1 and Tier 2 sources are all found or empty.

**Exit:** a target role has two sources agreeing on one current person → stop searching for that role. Keep going for the others.

**Role not published:** once every Tier 1 and Tier 2 source for a role is found or empty, and Tier 3 found nothing or was skipped, mark the role "not published" and stop searching for it. Step 5 gives the nearest person.

## Step 4: Check each person is current

Goal: drop people who have left, and give each remaining person a confidence that they hold the title now.

1. For each person, take their most recent dated source. Read the scale:

| Evidence | Current confidence |
| --- | --- |
| The company's own site lists them now, or the registry shows them as an active officer | 90% |
| Their LinkedIn headline or snippet names this company and title | 80% |
| A press piece from the last 12 months names them with this title | 75% |
| Only a press piece or page older than 12 months | 50% |
| Only a broker or directory listing | 40% |

If two different rows agree, add 5 points, up to 95%. Two sources means two different publishers: pages on the same site count as one. All values are starting values.

Founding the company doesn't expire. Score "is a founder" on the source alone, and score the founder's current title (Chairman, CEO, gone) separately.

2. Look for signs they left: a LinkedIn headline naming another company, a "former" or "ex-" in a snippet, a registry resignation date, a newer press piece naming someone else in the same role. Any one of these → not_current, with the evidence.
3. If two sources disagree on the title (an old title on LinkedIn, a new one on the site), keep the newer dated one and note the other.
4. Date the event, not the page. A story published this week about a hire from two years ago says nothing about now. If you can't tell when the event happened, use the 50% row.
5. Drop a finding when its sources are mostly about another company's domain: it is probably a company with the same name. List the namesake in the report.

## Step 5: Pick people for the target roles

Goal: one or more people per target role, ranked, so the operator knows who to contact first.

1. Match each current person to a target role using the titles from Step 2. A person can match two roles in a small company.
2. Rank within each role: the highest title first, then the highest current confidence.
3. If a role has no match, say so and give the nearest person (the founder for a missing CTO in a small company, the head of the team for a missing C-level). Mark it "nearest, not exact".
4. Drop people below 50% current confidence from picked. Keep them in the people table.

## Step 6: Hand off to contact-enrichment

Goal: give each picked person to the contact-enrichment skill in the form it takes.

1. For each picked person, write one line: `<LinkedIn URL>` if you have it, else `<full name>, <title>, <company>, <domain>`.
2. Unless the operator said to go on, show the picked list and ask which ones to research. Contact enrichment takes 10–20 minutes per person.
3. When told to go on, run contact-enrichment once per person, one subagent each. Pass along what this skill already knows (the domain, the registry entry, colleague names) so it doesn't search for them again.
4. If contact-enrichment isn't installed, return the handoff lines and stop.
