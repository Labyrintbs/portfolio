#!/usr/bin/env python3
"""Scrub and compile 1-page EN/FR CVs from job-hunter into public/cv*.pdf.

Designed to be called manually or from job-hunter's .git/hooks/post-commit.
Public-repo safe: contains no personal contact strings or hardcoded user paths.
"""

from __future__ import annotations

import argparse
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent

PUBLIC_CONTACT_LINE = (
    r"    \small Paris, France $|$" "\n"
    r"    \href{https://hongmingfang.fr}{hongmingfang.fr} $|$" "\n"
    r"    \href{https://github.com/Labyrintbs}{\raisebox{-0.15\height}\faGithub\ github.com/Labyrintbs} $|$" "\n"
    r"    \href{https://linkedin.com/in/hongming-fang}{\raisebox{-0.2\height}\faLinkedin\ linkedin.com/in/hongming-fang} \\"
)

# Matches the contact block between the name line and the seeking/role line.
CONTACT_BLOCK_RE = re.compile(
    r"(\{\\LARGE\s+\\scshape\s+Hongming Fang\}\s*\\\\\[[^\]]*\]\s*\n)"
    r".*?"
    r"(\n\s*\{(?:Seeking|Ingénieur))",
    re.DOTALL,
)

# Strips any work-permit / residence-status line regardless of specific permit wording.
PERMIT_LINE_RE = re.compile(
    r"^\s*\{(?:Work permit|Autorisation de travail)\s*:[^\n]*\}\s*\n?",
    re.MULTILINE,
)

# Removes the skipped Master Thesis block so the public CV matches the portfolio catalog.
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

    # Remove trailing \\ on the seeking line if the permit line directly followed it.
    out = PERMIT_LINE_RE.sub("", out)
    out = re.sub(r"(\{(?:Seeking|Ingénieur)[^\n]*\})\s*\\\\\s*\n(\s*\\vspace)", r"\1\n\2", out)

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

    tighter = tex_content.replace(r"\needspace{8\baselineskip}", "")
    tighter = tighter.replace(r"\needspace{6\baselineskip}", "")
    tighter = tighter.replace(r"\needspace{5\baselineskip}", "")
    tighter = tighter.replace(r"\begin{document}", r"\setlist{itemsep=0pt,parsep=0pt}\linespread{0.95}\begin{document}", 1)
    tighter = tighter.replace("bottom=0.2in", "bottom=0.15in")
    pdf_bytes, log_text = _run_pdflatex(tighter, stem, pdflatex)
    if "(1 page," in log_text.replace("\n", ""):
        return pdf_bytes

    raise RuntimeError(f"Expected 1-page PDF for {stem}, but pdflatex still exceeded 1 page.")


def sync_cvs(source_dir: pathlib.Path, dry_run: bool = False) -> list[pathlib.Path]:
    mapping = [
        (source_dir / "templates" / "cv_base_1page.tex", ROOT / "public" / "cv.pdf", "cv_en"),
        (source_dir / "templates" / "cv_base_1page_fr.tex", ROOT / "public" / "cv_fr.pdf", "cv_fr"),
    ]
    pdflatex = find_pdflatex()
    updated: list[pathlib.Path] = []

    for src, dst, stem in mapping:
        if not src.is_file():
            raise FileNotFoundError(f"Source CV not found: {src}")
        scrubbed = scrub_tex(src.read_text(encoding="utf-8"))
        pdf_bytes = compile_one_page_pdf(scrubbed, stem, pdflatex)
        if not dry_run:
            dst.write_bytes(pdf_bytes)
        updated.append(dst)
        print(f"Compiled 1-page public PDF: {dst.relative_to(ROOT)} ({len(pdf_bytes):,} bytes)")

    return updated


def commit_and_push(push: bool) -> None:
    check = subprocess.run([sys.executable, str(ROOT / "scripts" / "check_repo.py")], cwd=ROOT)
    if check.returncode != 0:
        raise RuntimeError("scripts/check_repo.py failed; aborting commit/push.")

    # Do not piggyback unrelated staged edits in the portfolio repo.
    staged = subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=ROOT)
    if staged.returncode != 0:
        print("Skipped auto-commit: portfolio repo already has unrelated staged changes.")
        return

    changed = subprocess.run(["git", "diff", "--quiet", "--", "public/cv.pdf", "public/cv_fr.pdf"], cwd=ROOT)
    if changed.returncode == 0:
        print("CV PDFs unchanged; nothing to commit.")
        return

    subprocess.run(["git", "add", "public/cv.pdf", "public/cv_fr.pdf"], cwd=ROOT, check=True)
    subprocess.run(["git", "commit", "-m", "Sync public 1-page CVs"], cwd=ROOT, check=True)
    if push:
        subprocess.run(["git", "push", "origin", "main"], cwd=ROOT, check=True)
        print("Pushed updated CVs to origin/main.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync scrubbed 1-page CVs from job-hunter.")
    parser.add_argument(
        "--source-dir",
        type=pathlib.Path,
        default=pathlib.Path(os.environ.get("JOBHUNTER_DIR", str(ROOT.parent / "job-hunter"))),
        help="Path to job-hunter repository (default: $JOBHUNTER_DIR or ../job-hunter).",
    )
    parser.add_argument("--dry-run", action="store_true", help="Scrub and compile without writing public/cv*.pdf.")
    parser.add_argument("--commit", action="store_true", help="Commit updated public/cv*.pdf after privacy check.")
    parser.add_argument("--push", action="store_true", help="Commit and push updated public/cv*.pdf to origin/main.")
    args = parser.parse_args()

    sync_cvs(args.source_dir.resolve(), dry_run=args.dry_run)
    if (args.commit or args.push) and not args.dry_run:
        commit_and_push(push=args.push)
    return 0


if __name__ == "__main__":
    sys.exit(main())
