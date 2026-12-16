# CLAUDE.md — Portfolio Website, Agent & MCP Server (`Labyrintbs/portfolio`)

Public repository for `hongmingfang.fr` (Astro static site on GitHub Pages) and `api.hongmingfang.fr` (Portfolio Agent + read-only FastMCP server on OVHcloud VPS).

## Public-Repo Privacy Red Lines (Strict — Zero Exceptions)
This repository is **public**. Never commit or stage:
- Any email address (owner's or third-party), phone number, postal address, residence permit status, or university student ID
- Any third-party personal names (supervisors, professors, teammates, colleagues, reviewers)
- Any secrets, API keys, `.env` files, server IPs, or SSH host/user details
- Any NDA/confidential internship material (`intern_report/`), raw partner/clinical datasets (`PRAT/Data/`, clinical POLAR data), or personal job-search files (`job-hunter/config/`, `data/`)
- Any local machine paths containing OS usernames, or raw visitor questions / pasted job descriptions

## Working Rules
- **Plain words first:** Explain unfamiliar concepts with plain words and a small concrete example before jargon; briefly name common system-design alternatives and when each is preferred.
- **One decision at a time:** Present 2–4 options with trade-offs and a recommendation in dependency order.
- **Review gates:** End every stage with a review gate before starting the next. Ask before anything that spends money, deletes/overwrites, or is outward-facing.
- **Evidence & logs:** Record every design decision in `docs/decisions/` and every ingestion, indexing, routing, prompt, or evaluation change in `EXPERIMENT.md` with measured effects.
- **Single source of truth:** `content/projects.yaml` + `content/projects/<slug>/overview.{en,fr}.md` feed both the Astro static site and the MCP SQLite FTS5 index.
- **Environments & caches:** Use `conda` (never `.venv`) for Python; keep large generated caches/indices outside iCloud (`~/Downloads/portfolio-cache/`).
- **Commits & tests:** Add tests for behavior changes and run the full test suite before finishing. Keep commit messages short and concise with no AI tool attribution.
