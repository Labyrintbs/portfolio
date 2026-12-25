# Portfolio — `hongmingfang.fr`

Source repository for [hongmingfang.fr](https://hongmingfang.fr) — a bilingual (`EN` / `FR`) static portfolio built with **Astro** (GitHub Pages) and, in upcoming stages, an interactive multi-project **Portfolio Agent + read-only MCP Server** (`api.hongmingfang.fr`).

## Architecture
- **Single source of truth:** `content/projects.yaml` and `content/updates.yaml` feed both the Astro static site and the upcoming SQLite FTS5 index for `mcp_server`.
- **Design system:** Cool Daylight White (`#FFFFFF` canvas, `#F8FAFC` left rail), relaxed `Charter` serif typography, Split-Screen Studio (`v2. Compact + Secondary Index`), zero cookies, zero trackers.
- **Public-repo hygiene:** Verified by `scripts/check_repo.py` and `gitleaks` in GitHub Actions (`.github/workflows/ci.yml`).
- **Decision & experiment logs:** Tracked in `docs/decisions/` and `EXPERIMENT.md`.

## Local Development

```bash
npm install
npm run dev      # http://localhost:4321
npm run build    # outputs static HTML to dist/
python3 scripts/check_repo.py
```

## Updating Personal Media
- **Featured left-rail clip:** Place a compressed MP4 in `public/media/clip.mp4` and set `featured_slot.mode: "video"` + `video_src: "/media/clip.mp4"` in `content/updates.yaml`.
- **Photos / Updates:** Place images in `public/media/` and add entries to `content/updates.yaml`.
