#!/usr/bin/env python3
"""Sync 1-page & 2-page EN/FR CVs from job-hunter into hongmingfang.fr.

- Parses templates/cv_base_1page{,_fr}.tex -> profile.summary + Brief (summary_hr)
- Parses templates/cv_base{,_fr}.tex       -> Detailed (details) + experience.highlights
- Compiles scrubbed 1-page public/cv.pdf & public/cv_fr.pdf
- Preserves all website-only fields in content/projects.yaml and saves rolling backups outside iCloud.

Public-repo safe: contains no personal contact strings or hardcoded user paths.
"""

from __future__ import annotations

import argparse
import datetime
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
from typing import Any

ROOT = pathlib.Path(__file__).resolve().parent.parent

PUBLIC_CONTACT_LINE = (
    r"    \small Paris, France $|$" "\n"
    r"    \href{https://hongmingfang.fr}{\raisebox{-0.1\height}\faGlobe\ hongmingfang.fr} $|$" "\n"
    r"    \href{https://github.com/Labyrintbs}{\raisebox{-0.15\height}\faGithub\ github.com/Labyrintbs} $|$" "\n"
    r"    \href{https://linkedin.com/in/hongming-fang}{\raisebox{-0.2\height}\faLinkedin\ linkedin.com/in/hongming-fang} \\"
)

CONTACT_BLOCK_RE = re.compile(
    r"(\{\\LARGE\s+\\scshape\s+Hongming Fang\}\s*\\\\\[[^\]]*\]\s*\n)"
    r".*?"
    r"(\n\s*\{(?:Seeking|Ingénieur))",
    re.DOTALL,
)

PERMIT_LINE_RE = re.compile(
    r"^\s*\{(?:Work permit|Autorisation de travail)\s*:[^\n]*\}\s*\n?",
    re.MULTILINE,
)

CIORL_BLOCK_RE = re.compile(
    r"\n\s*\\resumeProjectHeadingFourItemResearch\s*\n?\s*"
    r"\{\\textbf\{Interpretability Based Dialog Policy Optimization of TOD\}\}.*?"
    r"\\resumeItemListEnd\s*\n",
    re.DOTALL,
)

LEAK_CHECKS = [
    (re.compile(r"mailto:", re.IGNORECASE), "mailto link"),
    (re.compile(r"@gmail\.com", re.IGNORECASE), "Gmail address"),
    (re.compile(r"\(\+33\)\s*0?[67]"), "French mobile number"),
    (re.compile(r"Work permit|Autorisation de travail", re.IGNORECASE), "work permit line"),
]

# Deterministic mapping from CV entry titles/company names to portfolio slugs.
PROJECT_SLUG_RULES = [
    ("legal rag", "legal-rag-eval-fr"),
    ("job hunter", "job-hunter"),
    ("point cloud", "prat-3d-registration"),
    ("nuages de points", "prat-3d-registration"),
    ("nerf", "nerf-pytorch"),
    ("great city", "french-cities-dalas"),
    ("colorectal polyps", "colorectal-polyps-digit"),
    ("polypes colorectaux", "colorectal-polyps-digit"),
]

EXPERIENCE_SLUG_RULES = [
    ("dilitrust", "dilitrust-2026"),
    ("deepwise", "deepwise-2023"),
    ("orange labs", "orange-labs-2022"),
]


def _extract_brace_arg(text: str, start: int) -> tuple[str, int]:
    """Extract one balanced {...} argument starting at or after `start`."""
    i = start
    while i < len(text) and text[i].isspace():
        i += 1
    if i >= len(text) or text[i] != "{":
        raise ValueError(f"Expected '{{' at offset {i}")
    depth = 0
    buf: list[str] = []
    i += 1
    while i < len(text):
        ch = text[i]
        if ch == "\\" and i + 1 < len(text):
            buf.append(ch)
            buf.append(text[i + 1])
            i += 2
            continue
        if ch == "{":
            depth += 1
            buf.append(ch)
        elif ch == "}":
            if depth == 0:
                return "".join(buf), i + 1
            depth -= 1
            buf.append(ch)
        else:
            buf.append(ch)
        i += 1
    raise ValueError("Unclosed '{' in LaTeX input.")


def strip_latex(raw: str) -> str:
    """Convert a short LaTeX prose fragment into clean plain text."""
    s = raw
    # Replace \href{url}{label} with label.
    while True:
        m = re.search(r"\\href\s*\{", s)
        if not m:
            break
        _, after_url = _extract_brace_arg(s, m.end() - 1)
        label, after_label = _extract_brace_arg(s, after_url)
        s = s[: m.start()] + label + s[after_label:]

    # Unwrap common inline formatting macros.
    for macro in ("textbf", "textit", "emph", "small", "textnormal"):
        while True:
            m = re.search(rf"\\{macro}\s*\{{", s)
            if not m:
                break
            inner, after = _extract_brace_arg(s, m.end() - 1)
            s = s[: m.start()] + inner + s[after:]

    s = s.replace(r"\%", "%").replace(r"\&", "&").replace(r"\,", " ")
    s = s.replace("--", "–")
    s = re.sub(r"\\vspace\{[^}]*\}", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def _strip_tex_comments(tex: str) -> str:
    lines = []
    for line in tex.splitlines():
        if line.lstrip().startswith("%"):
            continue
        lines.append(line)
    return "\n".join(lines)


def _extract_resume_items(block: str) -> list[str]:
    items: list[str] = []
    pos = 0
    while True:
        m = re.search(r"\\resumeItem\s*\{", block[pos:])
        if not m:
            break
        arg, end = _extract_brace_arg(block, pos + m.end() - 1)
        cleaned = strip_latex(arg)
        if cleaned:
            items.append(cleaned)
        pos = end
    return items


def _match_slug(title: str, rules: list[tuple[str, str]]) -> str | None:
    low = title.lower()
    for needle, slug in rules:
        if needle in low:
            return slug
    return None


def parse_cv_tex(tex: str) -> dict[str, Any]:
    """Deterministically parse summary, experience, and projects from a CV .tex file."""
    summary = ""
    sm = re.search(r"%SUMMARY-BEGIN(.*?)%SUMMARY-END", tex, re.DOTALL)
    if sm:
        m_small = re.search(r"\\small\s*\{", sm.group(1))
        if m_small:
            raw_sum, _ = _extract_brace_arg(sm.group(1), m_small.end() - 1)
            summary = strip_latex(raw_sum)

    clean = _strip_tex_comments(tex)

    # Extract Experience section
    experience: dict[str, dict[str, Any]] = {}
    exp_m = re.search(
        r"\\section\{(?:PROFESSIONAL EXPERIENCE|EXPÉRIENCE PROFESSIONNELLE)\}(.*?)(?=\\section\{|\\end\{document\}|\Z)",
        clean,
        re.DOTALL,
    )
    if exp_m:
        sec = exp_m.group(1)
        matches = list(re.finditer(r"\\resumeSubheading\b", sec))
        for idx, m in enumerate(matches):
            end_slice = matches[idx + 1].start() if idx + 1 < len(matches) else len(sec)
            block = sec[m.start() : end_slice]
            company, p = _extract_brace_arg(block, len(r"\resumeSubheading"))
            _dates, p = _extract_brace_arg(block, p)
            role, p = _extract_brace_arg(block, p)
            _loc, p = _extract_brace_arg(block, p)
            slug = _match_slug(strip_latex(company), EXPERIENCE_SLUG_RULES)
            if slug:
                experience[slug] = {
                    "role": strip_latex(role),
                    "highlights": _extract_resume_items(block[p:]),
                }

    # Extract Projects section
    projects: dict[str, dict[str, Any]] = {}
    proj_m = re.search(
        r"\\section\{(?:PROJECTS \\& RESEARCH EXPERIENCE|PROJETS ET RECHERCHE)\}(.*?)(?=\\section\{|\\end\{document\}|\Z)",
        clean,
        re.DOTALL,
    )
    if proj_m:
        sec = proj_m.group(1)
        matches = list(re.finditer(r"\\resumeProjectHeadingFourItemResearch\b", sec))
        for idx, m in enumerate(matches):
            end_slice = matches[idx + 1].start() if idx + 1 < len(matches) else len(sec)
            block = sec[m.start() : end_slice]
            title_raw, p = _extract_brace_arg(block, len(r"\resumeProjectHeadingFourItemResearch"))
            _dates, p = _extract_brace_arg(block, p)
            _sub, p = _extract_brace_arg(block, p)
            _loc, p = _extract_brace_arg(block, p)
            title = strip_latex(title_raw)
            slug = _match_slug(title, PROJECT_SLUG_RULES)
            if not slug:
                continue
            rest = block[p:]
            desc = ""
            dm = re.search(r"\\projectdesc\s*\{", rest)
            if dm:
                raw_desc, _ = _extract_brace_arg(rest, dm.end() - 1)
                desc = strip_latex(raw_desc)
            bullets = _extract_resume_items(rest)
            projects[slug] = {
                "title": title,
                "desc": desc,
                "bullets": bullets,
            }

    return {"summary": summary, "experience": experience, "projects": projects}


def load_yaml_file(path: pathlib.Path) -> dict[str, Any]:
    try:
        import yaml  # type: ignore

        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except ModuleNotFoundError:
        node = shutil.which("node")
        if not node:
            nvm_nodes = sorted((pathlib.Path.home() / ".nvm" / "versions" / "node").glob("v*/bin/node"))
            if nvm_nodes:
                node = str(nvm_nodes[-1])
        if not node:
            raise RuntimeError("Neither PyYAML nor node is available to load YAML.")
        proc = subprocess.run(
            [
                node,
                "-e",
                "const fs=require('fs'),y=require('js-yaml');console.log(JSON.stringify(y.load(fs.readFileSync(process.argv[1],'utf8'))));",
                str(path),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
        return json.loads(proc.stdout)


def _yaml_scalar(val: Any) -> str:
    if val is None:
        return "null"
    if isinstance(val, bool):
        return "true" if val else "false"
    if isinstance(val, (int, float)):
        return str(val)
    return json.dumps(str(val), ensure_ascii=False)


def dump_yaml(data: Any, indent: int = 0) -> str:
    """Clean, deterministic stdlib YAML serializer for projects.yaml."""
    pad = " " * indent
    if isinstance(data, dict):
        lines: list[str] = []
        for k, v in data.items():
            if isinstance(v, dict) and v:
                lines.append(f"{pad}{k}:")
                lines.append(dump_yaml(v, indent + 2))
            elif isinstance(v, list) and v:
                lines.append(f"{pad}{k}:")
                lines.append(dump_yaml(v, indent + 2))
            elif isinstance(v, list):
                lines.append(f"{pad}{k}: []")
            elif isinstance(v, dict):
                lines.append(f"{pad}{k}: {{}}")
            else:
                lines.append(f"{pad}{k}: {_yaml_scalar(v)}")
        return "\n".join(lines)
    if isinstance(data, list):
        lines = []
        for item in data:
            if isinstance(item, dict) and item:
                first = True
                for k, v in item.items():
                    prefix = f"{pad}- " if first else f"{pad}  "
                    first = False
                    if isinstance(v, (dict, list)) and v:
                        lines.append(f"{prefix}{k}:")
                        lines.append(dump_yaml(v, indent + 4))
                    elif isinstance(v, list):
                        lines.append(f"{prefix}{k}: []")
                    elif isinstance(v, dict):
                        lines.append(f"{prefix}{k}: {{}}")
                    else:
                        lines.append(f"{prefix}{k}: {_yaml_scalar(v)}")
            else:
                lines.append(f"{pad}- {_yaml_scalar(item)}")
        return "\n".join(lines)
    return f"{pad}{_yaml_scalar(data)}"


def merge_cvs_into_catalog(
    catalog: dict[str, Any],
    parsed_1p: dict[str, dict[str, Any]],
    parsed_2p: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Merge 1-page (Brief) and 2-page (Detailed) parsed CVs into catalog in-place."""
    for lang in ("en", "fr"):
        if parsed_1p[lang]["summary"]:
            catalog["profile"]["summary"][lang] = parsed_1p[lang]["summary"]

        for proj in catalog.get("projects", []):
            slug = proj["slug"]
            p1 = parsed_1p[lang]["projects"].get(slug)
            p2 = parsed_2p[lang]["projects"].get(slug)
            if p1:
                proj["title"][lang] = p1["title"]
                if p1["bullets"]:
                    proj["summary_hr"][lang] = p1["bullets"][0]
                elif p1["desc"]:
                    proj["summary_hr"][lang] = p1["desc"]
            if p2:
                if p2["desc"]:
                    proj["summary_tech"][lang] = p2["desc"]
                elif p2["bullets"]:
                    proj["summary_tech"][lang] = p2["bullets"][0]
                # Detailed view shows all 2-page bullets (or projectdesc if no bullets, e.g. NeRF).
                if p2["bullets"]:
                    proj["details"][lang] = p2["bullets"]
                elif p2["desc"]:
                    proj["details"][lang] = [p2["desc"]]

        for exp in catalog.get("experience", []):
            slug = exp["slug"]
            e1 = parsed_1p[lang]["experience"].get(slug)
            e2 = parsed_2p[lang]["experience"].get(slug)
            if "highlights_brief" not in exp:
                exp["highlights_brief"] = {"en": [], "fr": []}
            if e1 and e1["highlights"]:
                exp["highlights_brief"][lang] = e1["highlights"]
            if e2:
                exp["role"][lang] = e2["role"]
                if e2["highlights"]:
                    exp["highlights"][lang] = e2["highlights"]

    return catalog


def backup_catalog(catalog_path: pathlib.Path) -> pathlib.Path | None:
    """Save a rolling timestamped backup outside iCloud before modifying projects.yaml."""
    backup_dir = pathlib.Path.home() / "Downloads" / "portfolio-cache" / "backups"
    try:
        backup_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
        dst = backup_dir / f"projects.{stamp}.yaml"
        shutil.copy2(catalog_path, dst)
        existing = sorted(backup_dir.glob("projects.*.yaml"))
        for old in existing[:-10]:
            old.unlink(missing_ok=True)
        return dst
    except OSError:
        return None


def scrub_tex(tex: str) -> str:
    """Strip personal contact details and work-permit lines for public PDF output."""
    out = re.sub(r"\\documentclass\[a4paper,\d+pt\]\{article\}", r"\\documentclass[a4paper,10pt]{article}", tex)
    out = out.replace("bottom=0.3in", "bottom=0.2in")

    if not CONTACT_BLOCK_RE.search(out):
        raise ValueError("Could not locate expected CV header contact block to scrub.")
    out = CONTACT_BLOCK_RE.sub(
        lambda m: m.group(1) + PUBLIC_CONTACT_LINE + m.group(2),
        out,
        count=1,
    )

    out = PERMIT_LINE_RE.sub("", out)
    out = re.sub(r"(\{(?:Seeking|Ingénieur)[^\n]*\})\s*\\\\\s*\n(\s*\\vspace)", r"\1\n\2", out)
    # Remove the 2-line summary paragraph in the public 1-page PDF so both EN and FR fit cleanly without tight spacing.
    out = re.sub(r"%SUMMARY-BEGIN.*?%SUMMARY-END(?:\s*\\vspace\{[^}]*\})?\n?", "", out, flags=re.DOTALL)
    out = re.sub(r"\\vspace\{-5pt\}(\s*\\end\{center\})", r"\\vspace{1pt}\1", out, count=1)
    out = CIORL_BLOCK_RE.sub("\n", out)

    for pattern, label in LEAK_CHECKS:
        if pattern.search(out):
            raise ValueError(f"Privacy scrub failed: {label} still present in scrubbed TeX.")

    return out


def find_pdflatex() -> str:
    for candidate in ("/Library/TeX/texbin/pdflatex", shutil.which("pdflatex")):
        if candidate and pathlib.Path(candidate).is_file():
            return candidate
    raise FileNotFoundError("pdflatex not found. Install MacTeX/TeX Live or add pdflatex to PATH.")


def _run_pdflatex(tex_content: str, stem: str, pdflatex: str) -> tuple[bytes, str]:
    with tempfile.TemporaryDirectory(prefix="cv_sync_") as tmp:
        tmp_dir = pathlib.Path(tmp)
        tex_path = tmp_dir / f"{stem}.tex"
        tex_path.write_text(tex_content, encoding="utf-8")

        proc = subprocess.run(
            [pdflatex, "-interaction=nonstopmode", f"-output-directory={tmp}", str(tex_path)],
            capture_output=True,
            text=True,
            check=False,
        )
        pdf_path = tmp_dir / f"{stem}.pdf"
        log_path = tmp_dir / f"{stem}.log"
        if proc.returncode != 0 or not pdf_path.is_file():
            raise RuntimeError(f"pdflatex failed for {stem} (exit {proc.returncode}).")

        return pdf_path.read_bytes(), log_path.read_text(encoding="utf-8", errors="replace")


def compile_one_page_pdf(tex_content: str, stem: str, pdflatex: str) -> bytes:
    # Unwrap pdflatex's 79-column log wrapping before checking the page count.
    pdf_bytes, log_text = _run_pdflatex(tex_content, stem, pdflatex)
    if "(1 page," in log_text.replace("\n", ""):
        return pdf_bytes

    # Step down font size cleanly via scrextend instead of overriding enumitem spacing,
    # which collides with the template's negative \vspace{-5pt} list endings.
    for size in ("9.6pt", "9.3pt", "9.0pt"):
        candidate = tex_content.replace(r"\needspace{8\baselineskip}", "")
        candidate = candidate.replace(r"\needspace{6\baselineskip}", "")
        candidate = candidate.replace(r"\needspace{5\baselineskip}", "")
        candidate = candidate.replace(
            r"\begin{document}",
            rf"\usepackage[fontsize={size}]{{scrextend}}" + "\n" + r"\begin{document}",
            1,
        )
        pdf_bytes, log_text = _run_pdflatex(candidate, stem, pdflatex)
        if "(1 page," in log_text.replace("\n", ""):
            return pdf_bytes

    raise RuntimeError(f"Expected 1-page PDF for {stem}, but pdflatex still exceeded 1 page.")


def sync_all(source_dir: pathlib.Path, dry_run: bool = False) -> None:
    files = {
        "1p_en": source_dir / "templates" / "cv_base_1page.tex",
        "1p_fr": source_dir / "templates" / "cv_base_1page_fr.tex",
        "2p_en": source_dir / "templates" / "cv_base.tex",
        "2p_fr": source_dir / "templates" / "cv_base_fr.tex",
    }
    for path in files.values():
        if not path.is_file():
            raise FileNotFoundError(f"Source CV not found: {path}")

    # 1. Parse all 4 LaTeX templates and merge into content/projects.yaml
    parsed_1p = {
        "en": parse_cv_tex(files["1p_en"].read_text(encoding="utf-8")),
        "fr": parse_cv_tex(files["1p_fr"].read_text(encoding="utf-8")),
    }
    parsed_2p = {
        "en": parse_cv_tex(files["2p_en"].read_text(encoding="utf-8")),
        "fr": parse_cv_tex(files["2p_fr"].read_text(encoding="utf-8")),
    }

    catalog_path = ROOT / "content" / "projects.yaml"
    catalog = load_yaml_file(catalog_path)
    merged = merge_cvs_into_catalog(catalog, parsed_1p, parsed_2p)
    header = (
        "# Single source of truth for hongmingfang.fr (Astro) and api.hongmingfang.fr (MCP + Agent).\n"
        "# Auto-synced from job-hunter 1-page (Brief) and 2-page (Detailed) EN/FR CVs via scripts/sync_cv.py.\n"
        "# Public-safe: no contact details, third-party personal names, student IDs, or NDA internals.\n\n"
    )
    yaml_out = header + dump_yaml(merged) + "\n"

    # 2. Scrub and compile 1-page EN/FR public PDFs
    pdflatex = find_pdflatex()
    pdf_en = compile_one_page_pdf(scrub_tex(files["1p_en"].read_text(encoding="utf-8")), "cv_en", pdflatex)
    pdf_fr = compile_one_page_pdf(scrub_tex(files["1p_fr"].read_text(encoding="utf-8")), "cv_fr", pdflatex)

    if not dry_run:
        backup_catalog(catalog_path)
        catalog_path.write_text(yaml_out, encoding="utf-8")
        (ROOT / "public" / "cv.pdf").write_bytes(pdf_en)
        (ROOT / "public" / "cv_fr.pdf").write_bytes(pdf_fr)

    print(f"Synced content/projects.yaml ({len(merged['projects'])} projects, {len(merged['experience'])} roles)")
    print(f"Compiled 1-page public PDFs: public/cv.pdf ({len(pdf_en):,} B), public/cv_fr.pdf ({len(pdf_fr):,} B)")


def commit_and_push(push: bool) -> None:
    check = subprocess.run([sys.executable, str(ROOT / "scripts" / "check_repo.py")], cwd=ROOT)
    if check.returncode != 0:
        raise RuntimeError("scripts/check_repo.py failed; aborting commit/push.")

    staged = subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=ROOT)
    if staged.returncode != 0:
        print("Skipped auto-commit: portfolio repo already has unrelated staged changes.")
        return

    targets = ["content/projects.yaml", "public/cv.pdf", "public/cv_fr.pdf"]
    changed = subprocess.run(["git", "diff", "--quiet", "--", *targets], cwd=ROOT)
    if changed.returncode == 0:
        print("No CV or catalog changes detected; nothing to commit.")
        return

    subprocess.run(["git", "add", *targets], cwd=ROOT, check=True)
    subprocess.run(["git", "commit", "-m", "Sync Brief/Detailed content and 1-page CVs from job-hunter"], cwd=ROOT, check=True)
    if push:
        subprocess.run(["git", "push", "origin", "main"], cwd=ROOT, check=True)
        print("Pushed synced content & CVs to origin/main.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync 1-page & 2-page EN/FR CVs from job-hunter.")
    parser.add_argument(
        "--source-dir",
        type=pathlib.Path,
        default=pathlib.Path(os.environ.get("JOBHUNTER_DIR", str(ROOT.parent / "job-hunter"))),
        help="Path to job-hunter repository (default: $JOBHUNTER_DIR or ../job-hunter).",
    )
    parser.add_argument("--dry-run", action="store_true", help="Parse and compile without writing files.")
    parser.add_argument("--commit", action="store_true", help="Commit updated files after privacy check.")
    parser.add_argument("--push", action="store_true", help="Commit and push updated files to origin/main.")
    args = parser.parse_args()

    sync_all(args.source_dir.resolve(), dry_run=args.dry_run)
    if (args.commit or args.push) and not args.dry_run:
        commit_and_push(push=args.push)
    return 0


if __name__ == "__main__":
    sys.exit(main())
