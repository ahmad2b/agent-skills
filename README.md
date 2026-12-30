# Agent Skills

[![skills.sh](https://skills.sh/b/ahmad2b/agent-skills)](https://skills.sh/ahmad2b/agent-skills)

Reusable skills for AI agents.

## Skills

- `visual-creator` — create polished editorial visuals, article featured images, blog covers, and social graphics for publishing.
- `contact-enrichment` — find a person's work email, phones and warm-intro routes from a LinkedIn URL or name plus company, using free public sources.
- `company-people` — for a company, find who works there now and pick the people in the roles you want (CEO, CTO, founders), then hand them to `contact-enrichment`.

## Install

List available skills:

```bash
npx skills add ahmad2b/agent-skills --list
```

Install `visual-creator`:

```bash
npx skills add ahmad2b/agent-skills --skill visual-creator
```

Install `contact-enrichment`:

```bash
npx skills add ahmad2b/agent-skills --skill contact-enrichment
```

Install `company-people`:

```bash
npx skills add ahmad2b/agent-skills --skill company-people
```

Install all skills:

```bash
npx skills add ahmad2b/agent-skills --all
```
