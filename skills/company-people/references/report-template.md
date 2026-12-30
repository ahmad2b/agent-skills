# Report template

Use this layout for each company. Leave a field empty rather than filling it with a guess.

```markdown
# <Company> — people

## Company
- Legal name / trading name:
- Domain:
- LinkedIn company page:
- HQ, size band:
- Registry: <country, number, link>
- Namesakes to exclude:

## Picked
| Priority | Role | Name | Title | Current confidence | Why |
| --- | --- | --- | --- | --- | --- |

## People found
| Name | Title | LinkedIn | Current confidence | Sources (URL, date) |
| --- | --- | --- | --- | --- |

## Not current
| Name | Last title | Evidence they left |
| --- | --- | --- |

## Handoff to contact-enrichment
- <LinkedIn URL, or full name, title, company, domain>

## Source log
| Source | Query or URL | Result (hit, miss, blocked) |
| --- | --- | --- |

## Learnings
- <anything that behaved differently from the skill>
```

## Worked example (anonymised)

Input: "Acme Inventory, find the CEO and CTO."

- Step 1: acme-inventory.com and linkedin.com/company/acme-inventory link each other. Size band 11–50. Registry lists two directors.
- Step 2: CEO titles plus CTO, Head of Engineering, Technical Director.
- Step 3: `site:linkedin.com/in "Acme Inventory" "CTO"` returned no one; `"Head of Engineering"` returned Tom Reed. The team page lists Jane Doe as CEO and Tom Reed as Head of Engineering. The registry lists Jane Doe and Sam Lee as directors.
- Step 4: Jane Doe 95% (team page plus LinkedIn snippet). Tom Reed 95% (team page plus LinkedIn snippet). Sam Lee: the registry shows an active director (90%), but a 2025 press piece calls Sam Lee an investor, so Sam stays in the people table as a board member and is not matched to an operating role.
- Step 5: CEO → Jane Doe. CTO → no exact match; nearest, not exact: Tom Reed, Head of Engineering.
- Step 6: two handoff lines, sent to contact-enrichment after the operator picked both.
