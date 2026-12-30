# Report template

Return this for each contact, in this order. Put the answer first.

```markdown
## <Full name>: <title>, <company>
**Best email:** <address> (<confidence>%, <verified | not verified>)
**Contact type:** <funded_tech | established | sole_trader>

### Identity (<confidence>%)
- <location, LinkedIn URL>
- Evidence: <what ties the profile to the company, with URL>
- Namesakes ruled out: <names and why, or none found>

### Domain
| Domain | Owner | MX | Health |
| --- | --- | --- | --- |

### Pattern evidence
| Address | Person | Source URL |
| --- | --- | --- |

### Email candidates
1. <address>: <confidence>%. <one-line reason>

### Phones
- <number> (<switchboard | direct | mobile | partial>): <source>

### Other channels
- <channel>: <URL>

### Warm intros
- <person or firm>, <tie to the contact>: <source>

### Do not use
- <address or domain>: <why>

### Source log
| Technique | Result | Yield |
| --- | --- | --- |

### Learnings
- <anything that behaved differently from the skill, or "none">
```

## Worked example

A real test run, with the names changed and shortened.

```markdown
## Jane Doe: CEO, Acme Inventory
**Best email:** jane.doe@acmeinventory.com (95%, not verified)
**Contact type:** funded_tech

### Identity (95%)
- Evidence: acmeinventory.com/about links her exact LinkedIn profile

### Domain
| Domain | Owner | MX | Health |
| --- | --- | --- | --- |
| acmeinventory.com | hidden; MX named for the company | Microsoft 365 (acmeinventory-com.mail.protection.outlook.com) | pass |

### Pattern evidence
| Address | Person | Source URL |
| --- | --- | --- |
| jane.doe@acmeinventory.com | Jane Doe | acmeinventory.com/join-the-team |
| tom.reed@acmeinventory.com | Thomas Reed | acmeinventory.com/join-the-team |

### Email candidates
1. jane.doe@acmeinventory.com: 95%. Published by the company on its careers page (Step 3 exit).

### Source log
| Technique | Result | Yield |
| --- | --- | --- |
| Sitemap crawl | hit | 2 named addresses on /join-the-team |
| Verification | skipped | no method available; Microsoft 365 would return unknown anyway |

### Learnings
- none
```
