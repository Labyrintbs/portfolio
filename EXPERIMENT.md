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

## 2026-12-16: Stage 1 Astro static site build (Cool Daylight White + Charter Serif)
- Change: built the bilingual (`EN` default at `/`, `FR` at `/fr/`) Astro 5 static site from `content/projects.yaml` and `content/updates.yaml` with Split-Screen Studio (`v2. Compact + Secondary Index`), Cool Daylight White palette (`#FFFFFF` / `#F8FAFC`), relaxed Charter Serif typography, Recruiter/Tech Lead toggle, interactive synthetic 3D point cloud in left rail, 4 cleared PRAT figures (`public/images/prat/`), 2-page public-safe `public/cv.pdf` (phone, raw email, and residence status stripped), `scripts/check_repo.py`, and GitHub Actions CI + Pages deploy workflows.
- Why: ship a fast, zero-cookie, public-safe static portfolio independent of the VPS before building the MCP server (Stage 2) and Portfolio Agent (Stage 3–4).
- Measured effect:
  - `npm run build` (`ASTRO_TELEMETRY_DISABLED=1`): 20 static HTML pages built in `4.05 s` (10 EN + 10 FR: Home, About, Updates, Privacy, and 6 project case studies).
  - `python3 scripts/check_repo.py`: `0` privacy violations, all required assets present (`public/cv.pdf` 2 pages / 131 KB, 4 PRAT PNGs totaling 325 KB).
- Commit: pending Stage 1 review gate.

## 2026-12-26: Automated 1-page CV sync script and local git hook
- Change: added `scripts/sync_cv.py` (regex-based privacy scrubbing, 1-page `pdflatex` verification with automatic gentle tightening retry for FR, `check_repo.py` gate, and safe git commit/push), `tests/test_sync_cv.py` (added to `.github/workflows/ci.yml`), and installed local `post-commit` hook in `job-hunter` (Option 1A).
- Why: keep `https://hongmingfang.fr/cv.pdf` and `cv_fr.pdf` automatically synced whenever `cv_base_1page*.tex` is committed in `job-hunter`, without exposing personal contact details or work-permit status.
- Measured effect: `python3 -m unittest discover -s tests` (2/2 pass), `scripts/check_repo.py` (0 violations), dry-run compiled both EN (`106,138 B`) and FR (`107,023 B`) cleanly to 1 page.
- Commit: Stage 1 CV auto-sync commit.

## 2026-12-16: Stage 0 scaffold (`CLAUDE.md`, `.gitignore`, `content/projects.yaml`)
- Change: locked D1 (GitHub Pages, public repo `Labyrintbs/portfolio`), D2 (Astro + `FR/EN`), D3 (Option 1 tiered, 3 flagship + 3 secondary + 3 CV-level internships; `CIORL` and `french-learn` excluded), and D4 (single bilingual `content/projects.yaml`). Created `CLAUDE.md`, `.gitignore`, and `content/projects.yaml` with zero personal contact info, third-party names, or NDA data.
- Why: establish a single public-safe source of truth before initializing Astro (Stage 1) and MCP ingestion (Stage 2).
- Measured effect: 6 projects + 3 experience entries structured in `content/projects.yaml` (FR + EN); 0 third-party names or secrets present.
- Commit: Stage 0 initial commit.

## 2026-12-16: Stage 1 Astro static site build (Cool Daylight White + Charter Serif)
- Change: built the bilingual (`EN` default at `/`, `FR` at `/fr/`) Astro 5 static site from `content/projects.yaml` and `content/updates.yaml` with Split-Screen Studio (`v2. Compact + Secondary Index`), Cool Daylight White palette (`#FFFFFF` / `#F8FAFC`), relaxed Charter Serif typography, Recruiter/Tech Lead toggle, interactive synthetic 3D point cloud in left rail, 4 cleared PRAT figures (`public/images/prat/`), 2-page public-safe `public/cv.pdf` (phone, raw email, and residence status stripped), `scripts/check_repo.py`, and GitHub Actions CI + Pages deploy workflows.
- Why: ship a fast, zero-cookie, public-safe static portfolio independent of the VPS before building the MCP server (Stage 2) and Portfolio Agent (Stage 3–4).
- Measured effect:
  - `npm run build` (`ASTRO_TELEMETRY_DISABLED=1`): 20 static HTML pages built in `4.05 s` (10 EN + 10 FR: Home, About, Updates, Privacy, and 6 project case studies).
  - `python3 scripts/check_repo.py`: `0` privacy violations, all required assets present (`public/cv.pdf` 2 pages / 131 KB, 4 PRAT PNGs totaling 325 KB).
- Commit: pending Stage 1 review gate.

## 2026-12-26: Automated 1-page CV sync script and local git hook
- Change: added `scripts/sync_cv.py` (regex-based privacy scrubbing, 1-page `pdflatex` verification with automatic gentle tightening retry for FR, `check_repo.py` gate, and safe git commit/push), `tests/test_sync_cv.py` (added to `.github/workflows/ci.yml`), and installed local `post-commit` hook in `job-hunter` (Option 1A).
- Why: keep `https://hongmingfang.fr/cv.pdf` and `cv_fr.pdf` automatically synced whenever `cv_base_1page*.tex` is committed in `job-hunter`, without exposing personal contact details or work-permit status.
- Measured effect: `python3 -m unittest discover -s tests` (2/2 pass), `scripts/check_repo.py` (0 violations), dry-run compiled both EN (`106,138 B`) and FR (`107,023 B`) cleanly to 1 page.
- Commit: Stage 1 CV auto-sync commit.

