# Decisions of Stage 0 (audit, hosting, and initial architecture)

Written 2026-12-16. Mirrors the decision-log discipline from `legal-rag-eval-fr/docs/decisions/`: each row records what was decided, by whom, when, and where the evidence lives.

## Carried-over principles (from `legal-rag-eval-fr` handoff)

| Decision | Who, when | Evidence |
|---|---|---|
| One personal domain (`hongmingfang.fr`); project demos and APIs live on subdomains (`droit.hongmingfang.fr`, `api.hongmingfang.fr`) | User, 2026-11-28 | `personal_website_context.md` |
| Static portfolio site stays independent of the OVHcloud VPS so `hongmingfang.fr` stays online during VPS deploys/reboots | Draft v1 (pending hosting confirmation) | `personal_site_agent_mcp_plan.md` §2.1 |
| Zero cookies, zero trackers, zero analytics by default; click-to-build email link (no raw address in HTML) | User, 2026-11-28 | `personal_website_context.md` |
| No secrets, personal contact details, student IDs, raw private data, or NDA internship materials in git | User rule, 2026-12-16 | `docs/project_inventory.md` |
| Every design decision logged in `docs/decisions/`; every ingestion/agent/eval change logged in `EXPERIMENT.md` with measured effects | User, 2026-12-16 | `EXPERIMENT.md` |
| Large generated caches/indices stored outside iCloud (`~/Downloads/hongmingfang-site-cache/`) | User rule, 2026-12-16 | macOS iCloud eviction observed on `PRAT/Presentation/` |

## Benchmark of similar public repos (2026-12-16)

Reviewed real-world portfolio + MCP + recruiter-agent repositories on GitHub/web before locking D1–D4:
- **Static site + Edge MCP (`taylortreece.dev`, `Mrinank-Bhowmick/MCV`):** Compiles Markdown into a single `content.json` at build time and serves a read-only MCP server on Cloudflare Workers (zero DB, low latency, no auth needed for public data).
- **Personal Context Graph + MCP (`nlwhittemore/personal-context-portfolio`):** Curated Markdown files (`identity.md`, `current-projects.md`, `decision-log.md`) exposed as MCP Resources so any AI client reads structured context instead of scraping HTML.
- **Full-stack Portfolio + Built-in FastAPI MCP (`shlokbam/Portfolio`, `syshin0116.dev`, `shriyashsharma.com`):** Static/JS frontend calling a Python FastAPI backend that hosts both the recruiter Q&A agent and an MCP endpoint (`mcp_server.py`).
- **JD Matcher portfolios (`mash021/ai-job-assistant`, `TalentBot`):** Dedicated "Paste a JD" mode returning structured match breakdown + missing skill gaps (validates our fixed JD workflow + honest gaps design).
- **Astro vs. Eleventy:** Astro's "UI Islands" lets a mostly static HTML site embed a small interactive chat/JD drawer cleanly without shipping a full SPA framework; Eleventy stays pure HTML + vanilla JS (like `legal-rag-eval-fr`).

## Stage 0 decisions (pending approval — one at a time, in dependency order)

| ID | Decision | Status | Options |
|---|---|---|---|
| D1 | Static site hosting for `hongmingfang.fr` | **Approved (User, 2026-12-16): GitHub Pages (public repo `Labyrintbs/portfolio`)** | Neutral repo name without owner's name; strict public-safe policy (no emails, phone numbers, third-party/supervisor/teammate names, student IDs, NDA content, raw private data, or local paths in git) |
| D2 | Static site tooling & languages | **Approved (User, 2026-12-16): Astro + FR & EN** | Static HTML output with islands for HR/Tech toggle & AI drawer; bilingual `FR + EN` referencing `legal-rag-eval-fr` design |
| D3 | Project selection, tiering & public/private clearances | **Approved (User, 2026-12-16): Option 1 (Tiered, ML-focused), `CIORL` skipped** | Home (3 flagship): `legal-rag-eval-fr`, `job-hunter` (public), `PRAT-3D-registration` (public, report images cleared from `PRAT_Report_v2.zip`). Secondary/Agent: `NeRF`, `Colorectal Polyps`, `French Cities` + 3 internships (CV-level only). Skipped: `CIORL`, `french-learn`. |
| D4 | `projects.yaml` schema & Stage 0 repo skeleton (`CLAUDE.md`, `.gitignore`) | **Approved (User, 2026-12-16): Option 1** | Single bilingual `content/projects.yaml` + per-project `overview.{en,fr}.md`; created `CLAUDE.md`, `.gitignore`, `content/projects.yaml` |
| D5 | Legal notices (LCEN publisher/host) & privacy page scope | **Approved (User, 2026-12-16): Option 1** | Show owner name (`Hongming Fang`), click-to-build contact link, GitHub Pages host (`GitHub, Inc.`), zero-cookie statement, and (Stage 4) honest DeepSeek API disclosure |
| D6 | LLM provider for Portfolio Agent (`api.hongmingfang.fr`) | **Approved (User, 2026-12-16): DeepSeek Official API** | Lowest cost; our VPS stores zero visitor text/JDs; local PII masking runs before sending to DeepSeek; UI + Privacy page clearly state DeepSeek processes inputs in China and warn visitors not to paste confidential/personal data |

## Result of Stage 0

All Stage 0 decisions (D1–D6) are approved by the owner:
- Public repo `Labyrintbs/portfolio` on GitHub Pages (`hongmingfang.fr`), Astro + `FR/EN`, tiered ML portfolio (3 flagship + 3 secondary + 3 CV-level internships), single bilingual `content/projects.yaml`, Option 1 LCEN/privacy notice, and DeepSeek Official API with zero VPS text storage + local PII masking + clear UI disclosure.
- Stage 0 scaffold (`CLAUDE.md`, `.gitignore`, `EXPERIMENT.md`, `docs/project_inventory.md`, `docs/decisions/0000-stage-0-audit-and-plan.md`, `content/projects.yaml`) verified public-safe and committed. Ready for Stage 1.
