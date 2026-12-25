#!/usr/bin/env python3
"""Repository hygiene and public-safety check for hongmingfang.fr."""

from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

SKIP_DIRS = {".git", "node_modules", "dist", ".astro", "__pycache__"}
TEXT_EXTS = {
    ".md", ".yaml", ".yml", ".json", ".astro", ".ts", ".js", ".css",
    ".html", ".py", ".txt", ".sh",
}

FORBIDDEN_PATTERNS = [
    (re.compile(r"@gmail\.com", re.IGNORECASE), "Personal Gmail address"),
    (re.compile(r"\(\+33\)\s*0?[67]"), "French mobile phone number"),
    (re.compile(r"/Users/[A-Za-z0-9._-]+/"), "Local macOS user path"),
    (re.compile(r"\b21400500\b"), "University student ID"),
    (re.compile(r"\bRECE\b"), "Residence permit status"),
]

FORBIDDEN_EXTENSIONS = {".env", ".pem", ".key", ".obj", ".sqlite", ".db"}


def check_files() -> list[str]:
    errors: list[str] = []
    for path in ROOT.rglob("*"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT)

        if path.name.startswith(".env") and path.name != ".env.example":
            errors.append(f"Forbidden env file: {rel}")
        if path.suffix.lower() in FORBIDDEN_EXTENSIONS:
            errors.append(f"Forbidden file extension ({path.suffix}): {rel}")

        if path.suffix.lower() not in TEXT_EXTS or rel.as_posix() == "scripts/check_repo.py":
            continue

        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue

        for pattern, label in FORBIDDEN_PATTERNS:
            if pattern.search(text):
                errors.append(f"{label} found in {rel}")

    return errors


def check_required_assets() -> list[str]:
    required = [
        "content/projects.yaml",
        "content/updates.yaml",
        "public/cv.pdf",
        "public/cv_fr.pdf",
        "public/CNAME",
        "public/images/prat/cross_pipeline.png",
        "public/images/prat/computation_time.png",
        "public/images/prat/b2g_spinnet.png",
        "public/images/prat/b2g_fpfh.png",
    ]
    return [f"Missing required asset: {p}" for p in required if not (ROOT / p).is_file()]


def main() -> int:
    errors = check_files() + check_required_assets()
    if errors:
        print("REPO CHECK FAILED:")
        for err in errors:
            print(f"  - {err}")
        return 1
    print("REPO CHECK PASSED: 0 privacy violations, all required assets present.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
