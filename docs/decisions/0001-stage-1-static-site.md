# Decisions of Stage 1 (Astro static site & visual design)

Written 2026-12-16. Mirrors `docs/decisions/` in `legal-rag-eval-fr`.

## Stage 1 decisions

| ID | Decision | Status | Details / Options |
|---|---|---|---|
| S1-D1 | Default landing language & personal warmth scope | **Approved (User, 2026-12-16)** | **English default** (`/` = EN, `/fr/` = FR) with `EN \| FR` header toggle. Distinct visual redesign (separate from `legal-rag-eval-fr`). Professional engineering tone + warm personal section/page (photography, travels, creative video clip). |
| S1-D2 | Layout structure, visual palette & typography | **Approved (User, 2026-12-16): Cool Daylight White + Relaxed Charter Serif + Split-Screen Studio (v2)** | Left rail (`#F8FAFC`) with Featured Clip/Demo above chronological **Updates**; pure `#FFFFFF` right canvas; `#E5EAF0` hairlines; `#F1F5F9` pills; regular-weight Charter headings (`#1E242B`), calm body (`#47525E`), muted metadata (`#77828F`), italic section labels, `#242B33` primary pill CTA. |
| S1-D3 | Stage 1 media & CV assets | **Approved (User, 2026-12-16)** | Extract 4 cleared figures from `PRAT_Report_v2.zip` (`cross_pipeline`, `computation_time`, `B2G_k5_SpinNet`, `B2G_k5_FPFH`); compile public-safe `public/cv.pdf` (phone, raw email, and residence status stripped); ship ready-to-fill slots in `content/updates.yaml` + synthetic 3D point cloud default in left-rail Featured slot. |
| S1-D4 | Reading-depth toggle & CV auto-sync hook | **Approved (User, 2026-12-25 & 2026-12-26)** | Switched toggle to `Brief \| Detailed` (`Court \| Détaillé`) synced with updated 1-page EN/FR CVs; installed local `job-hunter/.git/hooks/post-commit` hook (Option 1A) calling `scripts/sync_cv.py --push` with automated privacy scrubbing, 1-page verification, and `check_repo.py` gate. |

## Result of Stage 1

- All 20 bilingual static pages (10 EN + 10 FR) build cleanly in `4.05 s` via `npm run build` (`ASTRO_TELEMETRY_DISABLED=1`).
- `python3 scripts/check_repo.py` passes with 0 privacy violations and verifies all required assets (`public/cv.pdf`, `public/CNAME`, 4 PRAT figures).
- GitHub Actions CI (`.github/workflows/ci.yml`) and GitHub Pages deploy (`.github/workflows/deploy.yml`) are ready for push once approved at the Stage 1 review gate.
