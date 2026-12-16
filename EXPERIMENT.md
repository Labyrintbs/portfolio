# Experiment log

Every change to content ingestion, indexing, agent routing, prompts, retrieval, or evaluation gets one entry, newest last. Each entry is committed together with the change it describes.

Entry template:

```
## YYYY-MM-DD: short title
- Change:
- Why:
- Measured effect (counts, latency, eval scores, checks):
- Commit:
```

## 2026-12-16: Stage 0 project inventory and local audit
- Change: audited existing handoff docs (`personal_website_context.md`, `personal_site_agent_mcp_plan.md`, `cv_project_story.md`), master CV (`job-hunter/templates/cv_base.tex`), and local project folders across the Mac; wrote `docs/project_inventory.md` and `docs/decisions/0000-stage-0-audit-and-plan.md`. No application code yet.
- Why: confirm real artifacts, metrics, visuals, iCloud stub status, and privacy/NDA boundaries before locking `projects.yaml` and hosting architecture.
- Measured effect:
  - 3 flagship projects verified (`legal-rag-eval-fr`, `job-hunter`, `PRAT-3D-registration`), 4 academic/research projects (`CIORL` thesis, `NeRF`, `Colorectal Polyps`, `French Cities`), 1 optional personal app (`french-learn`), and 3 industry internships (CV-level only).
  - Found evicted `.icloud` stubs in `PRAT/Presentation/`, `PRAT_final_report.pdf`, and course archives — confirms build scripts must read curated repo `content/`, not live `~/Documents` paths.
  - Identified privacy red lines to exclude from git: personal contact details, student ID, residence permit status, `intern_report/` (DiliTrust NDA), `PRAT/Data/` (museum scans), `IMA_Project` clinical POLAR data, and `job-hunter/config/` + `data/`.
- Commit: Stage 0 initial commit.

## 2026-12-16: Stage 0 scaffold (`CLAUDE.md`, `.gitignore`, `content/projects.yaml`)
- Change: locked D1 (GitHub Pages, public repo `Labyrintbs/portfolio`), D2 (Astro + `FR/EN`), D3 (Option 1 tiered, 3 flagship + 3 secondary + 3 CV-level internships; `CIORL` and `french-learn` excluded), and D4 (single bilingual `content/projects.yaml`). Created `CLAUDE.md`, `.gitignore`, and `content/projects.yaml` with zero personal contact info, third-party names, or NDA data.
- Why: establish a single public-safe source of truth before initializing Astro (Stage 1) and MCP ingestion (Stage 2).
- Measured effect: 6 projects + 3 experience entries structured in `content/projects.yaml` (FR + EN); 0 third-party names or secrets present.
- Commit: Stage 0 initial commit.

