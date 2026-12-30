# Learnings log

Why each rule exists, and what changed it. Add a row whenever a run shows something this skill doesn't cover or gets wrong. Newest first. If the learning changes a step, edit that step in `SKILL.md` too and name it in the last column.

| Date | Contact type | What happened | Change made |
| --- | --- | --- | --- |
| 2026-12-31 | all | Browser engines blocked after 0–3 queries in two runs; the web search tool kept working but its summary mixed up a name. Curl fetched a LinkedIn page that Playwright got walled on | Operating rules: search order, use links not summaries, curl backup for LinkedIn; Step 1 |
| 2026-12-30 | funded_tech | Same contact, two models: Haiku stopped at Step 1; Sonnet found the name through Brave and picked the address Apollo returned | Model guidance: Sonnet-class or stronger; search engines rotated (Operating rules, Step 1) |
| 2026-12-30 | funded_tech | The only full-name company address came from a press release's media contact block | Step 3: search press releases |
| 2026-12-30 | funded_tech | A fast parallel crawl hit 429s and a "Just a moment" page | Step 3: crawl one page a second, priority pages first; 429 counts as a block |
| 2026-12-30 | funded_tech | Company addresses mixed first.last and first; brokers mostly said first; first was right | Step 5: mixed-pattern rule |
| 2026-12-30 | all | Port 25 timed out over IPv4 but connected over IPv6 on the same machine | Step 6: test both; SMTP check from this machine as an option with the operator's approval |
| 2026-12-30 | unknown | Profile URL was a bare handle with no name; a logged-out profile load hit LinkedIn's sign-up wall, and a search for the exact URL returned only other people | Step 1: open the profile in Playwright first, then search the exact URL, then ask the operator for the name |
| 2026-12-30 | all | Runbook turned into this skill | Steps, sources and template split into SKILL.md and references |
| 2026-12-30 | established | A company's own contact page listed an address on a domain now owned by another firm | Step 2: check domains from the company's own site too |
| 2026-12-30 | funded_tech | The careers page published the CEO's address | Step 3: crawl the whole sitemap before guessing |
| 2026-12-30 | established | Association member pages held Cloudflare-hidden staff addresses | Step 3: decode email-protection links |
| 2026-12-30 | sole_trader | A paid tool returned an address on a lapsed, resold domain; brokers mixed the person up with another company | Steps 1 and 2: mix-up check and do_not_use list |
| 2026-12-30 | sole_trader | A same-name person worked in the same field | Step 1: namesake check |
| 2026-12-30 | funded_tech | GitHub org commits gave real staff addresses in one call | Step 4: first source for funded_tech |
| 2026-12-30 | funded_tech | Early staff used initials or first name only; later staff used first.last | Step 4: add the early style as candidate 2 |
| 2026-12-30 | all | Broker pattern shares matched the company's own addresses in every test | Step 4: use them to raise confidence, never as the only evidence |
| 2026-12-30 | established | Executives at older firms had almost no personal footprint | Step 7: stop after 3 searches for personal channels |
| 2026-12-30 | all | Brave and DuckDuckGo blocked after 2–3 queries | Operating rules: use them only for the two named searches |
| 2026-12-30 | all | Gravatar found nothing on work addresses; Wayback blocked at once | Dropped both from the steps |
