# Project Inventory & Portfolio Audit (Stage 0)

Written 2026-12-16 from local project folders and master CV (`job-hunter/templates/cv_base.tex`).
**Public-repo safety:** Contains no personal contact details, third-party names/emails, student IDs, residence status, secrets, server addresses, or proprietary/NDA internship details.

---

## 1. Flagship Projects (Recommended Core Showcase)

### 1.1 `legal-rag-eval-fr` — Cited French Legal QA & RAG Evaluation
- **Dates & Role:** 10/2026 – 11/2026 (ongoing) · Solo personal project (built with AI coding assistant under owner's direction and review gates).
- **What it is:** Public bilingual (FR/EN) question-answering service on French labour law (Code du travail) and GDPR. Every sentence cites a numbered legal unit from stored law text, a code check strips uncited claims, and the service refuses when the law does not answer.
- **Tech stack:** Python, FastAPI, Pydantic, PostgreSQL 16 + pgvector, LlamaIndex, `BAAI/bge-m3`, Scaleway Paris (DeepSeek flash), Docker Compose, nginx, Certbot, GitHub Actions, vanilla HTML/CSS/JS.
- **Verified artifacts:**
  - Public GitHub repo: `Labyrintbs/legal-rag-eval-fr` (~7,300 LOC, 976 tests, 302+ commits).
  - Live demo: `https://droit.hongmingfang.fr` (soft launch).
  - Documentation: `README.md`, `docs/CODE_MAP.md`, `EXPERIMENT.md`, `OPERATIONS.md`, 10 decision logs (`docs/decisions/0001`–`0010`), `docs/handoff/cv_project_story.md`.
- **Headline metrics (held-out test half, 64/65 questions):**
  - Retrieval: Hit@5 `82.8%`, Recall@10 `0.865`, nDCG@10 `0.746` (~14 retrieval ablations).
  - Answers: `50/57` answerable questions answered, `47/50` cite a gold article, `86%` of 195 claims supported (strict validated judge, kappa `0.68`).
  - Operations: ~\$0.0004 and `1.6 s` median per answer; load test `664/681` served at `1.46 s` median (20 simulated visitors).
- **Privacy / publishing red lines:** No real visitor questions, no server IP/SSH details, no API keys, no real-user counts (friends only).

### 1.2 `job-hunter` — LLM-Driven Job Search & CV Tailoring System
- **Dates & Role:** 08/2026 – 09/2026 (active) · Solo personal project.
- **What it is:** End-to-end pipeline that collects ML/AI job postings across France/EU, deduplicates across sources, scores fit with rules + an LLM-as-a-judge, auto-tailors a LaTeX CV (selecting only from existing bullets so nothing is invented), drafts cover letters, and tracks applications via a FastAPI dashboard + Streamlit funnel view. Draft-and-review by design (never auto-submits).
- **Tech stack:** Python, FastAPI, SQLite, Streamlit, Claude API, LaTeX (`latexmk`), pytest, scheduled cron + watchdog.
- **Verified artifacts:**
  - Public GitHub repo: `Labyrintbs/job-hunter` (confirmed public by owner, 2026-12-16), `README.md`, full source (`jobhunter/`), test suite (`tests/`).
- **Headline metrics (from CV):**
  - 17 sources (~120 ATS company boards, WTTJ, LinkedIn, France Travail API, HelloWork), `3,000+` postings indexed, `1,000+` judged by LLM, `200` tailored CVs generated.
- **Privacy / publishing red lines:** Do NOT publish personal `config/` (target companies, personal preferences), `data/` (SQLite DB, applied jobs, personal cover letters), or raw CV templates with contact details. Publish architecture, pipeline diagram, anonymized screenshots, and metrics only.

### 1.3 `PRAT-3D-registration` — Cross-Modality 3D Point Cloud Registration (Art History)
- **Dates & Role:** 11/2025 – 02/2026 · Solo M1 research project at Sorbonne University.
- **What it is:** Systematic benchmark comparing handcrafted (`FPFH`, 33-d), learned (`SpinNet`, 32-d pretrained on indoor 3DMatch), and naive concatenation (`Combine`, 65-d) descriptors for aligning photogrammetry and laser scans of a 12 m × 1.5 m Edo-period Japanese wooden dragon relief (Musée Cernuschi / Dra-Gones / PLEMO 3D).
- **Tech stack:** Python 3.9, PyTorch 2.5.1 (CUDA 12.1), Open3D 0.19, PointNet2 Ops, NumPy, SciPy, Pandas, scikit-learn, Matplotlib, Plotly, Conda, NVIDIA V-100 (32 GB).
- **Verified artifacts:**
  - Public GitHub repo: `Labyrintbs/PRAT-3D-registration` (confirmed public by owner, 2026-12-16), `README.md`, `src/`, `script/run.py`, `result/` JSON runs, detailed `PRAT_project_summary.md`.
  - ~68 PNG visuals in `PRAT/Img/` (distance heatmaps, alignment comparisons, `cross_modality_pipeline.png`, `computation_time.png`).
  - **iCloud note:** `PRAT_final_report.pdf` (45 pages) and `PRAT/Presentation/` (`Fang_Hongming.pdf` 28 slides, `.key`) are currently `.icloud` stubs (evicted to iCloud).
- **Headline metrics (8 fragments × 4 sampling ratios × 5 seeds = 480 runs):**
  - `SpinNet` achieved `100%` success on 5/7 alignable fragments (stable from K=5% to 40%), where `FPFH` failed completely (`0%`) on 4 of them.
  - `FPFH` led on `Tete G` (`98.6%` cov@5mm, `7.5 s`) and was ~`6.6×` faster than `SpinNet` on `B1G` (`573.5 s` vs `3,797 s`).
  - Naive `Combine` degraded accuracy on `Tete G` and increased RANSAC runtime ~`11.7×` (`6,700 s` vs `562 s`).
- **Privacy / publishing red lines:** Strip university student ID and any third-party names/emails before any file enters this repo. Never publish raw museum 3D scan files (`Data/`). Derived images from the owner's personal report (`PRAT_Report_v2.zip`) are cleared for public display (confirmed 2026-12-16).

---

## 2. Academic & Research Projects (Secondary Showcase / Agent Knowledge Base)

### 2.1 Interpretability-Based Dialog Policy Optimization for TOD (`CIORL` — Master Thesis) — *Skipped (2026-12-16)*
- **Dates & Role:** 12/2022 – 06/2024 · Master Thesis, Beihang University.
- **What it is:** Modeled task-oriented dialogue (TOD) with structural causal models and counterfactual belief states to mitigate spurious correlations, then trained an offline RL policy (`BCQ`) with causal rewards on MultiWOZ 2.0.
- **Tech stack:** Python, PyTorch, offline RL (BCQ), causal modeling, MultiWOZ 2.0.
- **Verified artifacts:** Paper draft `CIORL_COLING_2025_v2.pdf` and `fig/` directory in `2024/emnlp/`.
- **Headline metrics (from CV):** MultiWOZ 2.0 Inform `96.3%`, Success `83.4%`.
- **Privacy / publishing red lines:** Confirm whether the manuscript is under blind review or unpublished before linking/quoting figures publicly.

### 2.2 NeRF Reproduction in PyTorch (Sorbonne M1 — IG3D)
- **Dates & Role:** 04/2025 – 05/2025 · Course project, Sorbonne University.
- **What it is:** Reproduced NeRF in PyTorch, ran ablations on standard datasets, and applied it to a custom Blender-generated dataset by tuning sampling bounds to fix geometric distortions.
- **Tech stack:** Python, PyTorch, Blender (BlenderNeRF), Jupyter/Colab.
- **Verified artifacts:** `2024/M2/IG3D/` (`Project/`, `Animation/` with renders, `nerf-pytorch/`, notebooks, LaTeX). *(Some archives are `.icloud` stubs.)*
- **Privacy / publishing red lines:** Confirm if group project (credit teammates if applicable).

### 2.3 Deep Learning for Classification of Colorectal Polyps (Sorbonne M1 — Projet DIGIT)
- **Dates & Role:** 02/2025 – 05/2025 · Course project, Sorbonne University.
- **What it is:** Binary classification of colorectal polyps (adenomatous vs. hyperplastic) using CNNs (`VGG-19` transfer learning + data augmentation) on the clinical POLAR dataset to address severe class imbalance.
- **Tech stack:** Python, PyTorch, VGG-19, data augmentation.
- **Verified artifacts:** `2024/M2/IMA_Project/` (`IMA_Project (5).pdf`, `IMG/`, `PolypClassification/`, `train.py`, `preprocessing.py`, `augmentation.py`).
- **Headline metrics (from CV):** Improved hyperplastic polyp F1 from `0.148` to `0.351`.
- **Privacy / publishing red lines:** Do NOT publish clinical POLAR dataset images or patient data (`polar_dataset_combined.csv`). Publish methodology, metrics, and non-clinical plots only.

### 2.4 What Makes a Great City to Live in France (Sorbonne M1 — DALAS)
- **Dates & Role:** 02/2025 – 05/2025 · Course project (pair project), Sorbonne University.
- **What it is:** Multi-source French urban data analysis (20 major cities) combining web scraping, APIs, per-capita normalization, PCA, hierarchical clustering, and SHAP feature contribution analysis.
- **Tech stack:** Python, pandas, scikit-learn, SHAP, web scraping, APIs.
- **Verified artifacts:** `2024/M2/DALAS/DALAS_Project/`. *(Project archive is currently evicted to iCloud.)*
- **Privacy / publishing red lines:** Do not publish teammate names or emails; public urban datasets only.

---

## 3. Optional / Bonus Personal Project (Not Currently on CV)

### 3.1 `french-learn` — Personal French Fluency App (B2 → Professional)
- **Dates & Role:** 09/2026 · Solo personal project.
- **What it is:** Full-stack reading, listening, and speaking study tool built from native French press/Reddit/podcasts with automated exercise generation and monthly budget tracking.
- **Tech stack:** Next.js 16 (App Router), TypeScript, Prisma 6, Postgres (Neon), Python (`uv`), Groq Whisper API, Claude API, Docker/k8s manifests.
- **Verified artifacts:** `2026/french-learn/` (`README.md`, `app/`, `ingest/`, `prisma/`, `k8s/`).
- **Privacy / publishing red lines:** Contains `.env` locally (never copy); decide whether to keep out of the ML portfolio to stay focused, or include as a small full-stack/engineering side project.

---

## 4. Industry Experience (CV-Level Summaries Only — Strict NDA Boundary)

These belong on the About / Experience timeline and in the Portfolio Agent's `portfolio://cv` resource **strictly at CV-bullet level** — never ingest internal company reports, code, or proprietary data:

1. **DiliTrust (03/2026 – 08/2026, Paris — ML Engineer Intern):** Qwen3.5-4B legal entity extraction, LangGraph LLM-as-judge critic-refiner loop (`96.8%` context accuracy, `-40.8%` inference time), SFT overfitting diagnosis → GRPO RL fine-tuning (`+8 pts` in-distribution, best OOD generalization), metadata-generation pipeline with regression gate. *(Local `intern_report/` exists on disk — treat as strictly confidential / never ingest or commit.)*
2. **DeepWise (03/2023 – 09/2023, Beijing — AI Algorithm Intern, Medical Imaging):** Full-body CT/CTA segmentation (300+ manual head CTA annotations, 1,000+ pre-annotated non-enhanced CTs at `<5%` manual correction), unified model Dice `0.93/0.76`, vessel/calcification post-processing.
3. **Orange Labs International Center Beijing (06/2022 – 09/2022, Beijing — AI Algorithm Intern, Speech):** Textless speech generation (GSLM), HuBERT DDP training on 30 GB bilingual corpus (CommonVoice + LibriSpeech), FR/EN cross-lingual error analysis.

---

## 5. Impact on Website & Portfolio Agent Design

1. **Strong multi-domain story:** Your portfolio naturally covers **4 distinct tracks** that match the JD Matcher workflow:
   - **LLM / RAG / Agents:** `legal-rag-eval-fr`, `job-hunter`, DiliTrust experience.
   - **3D Vision & Computer Graphics:** `PRAT-3D-registration`, NeRF reproduction.
   - **Medical Imaging & Classical ML / Data Science:** DeepWise, Colorectal Polyps (`DIGIT`), French Cities (`DALAS`).
   - **RL & Causal NLP:** Master Thesis (`CIORL`), Orange Labs speech.
2. **Tiered display keeps the site clean for HR:** Show **3–4 flagship projects** prominently on the home page (`legal-rag-eval-fr`, `job-hunter`, `PRAT-3D-registration`, plus optionally `CIORL` or `NeRF`), while indexing all approved projects + CV experience in `projects.yaml` so the Portfolio Agent and JD Matcher can pull deep evidence for any job description.
3. **iCloud & NDA isolation:** Never point build scripts at `~/Documents` directly (evicted `.icloud` stubs break builds, and folders like `intern_report/` or `PRAT/Data/` contain confidential files). Every public artifact must be explicitly curated into `content/` inside this repo, and large generated caches/indices stored outside iCloud (`~/Downloads/hongmingfang-site-cache/`).
