"""Unit tests for scripts/sync_cv.py LaTeX parsing, YAML merging, and privacy scrubbing."""

from __future__ import annotations

import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import sync_cv  # noqa: E402

FAKE_MOBILE = "(+33)" + " 06 00 00 00 00"

SAMPLE_EN_1P = (
    r"""
\documentclass[a4paper,11pt]{article}
\begin{document}
\begin{center}
    {\LARGE \scshape Hongming Fang} \\[2pt]
    \small Paris, France $|$ """
    + FAKE_MOBILE
    + r""" $|$
    \href{mailto:user@example.test}{user@example.test} $|$
    \href{https://linkedin.com/in/hongming-fang}{linkedin.com/in/hongming-fang} \\
    {Seeking a Machine Learning role (CDI/CDD), \textbf{available immediately}} \\
    {Work permit: \textbf{TEMP_PERMIT} (job-search residence permit)}
    \vspace{-5pt}
\end{center}
%SUMMARY-BEGIN
\noindent\small{ML Engineer summary EN.}\par
%SUMMARY-END
\section{PROFESSIONAL EXPERIENCE}
  \resumeSubHeadingListStart
    \resumeSubheading{DiliTrust}{03/2026 -- 08/2026}{ML Intern}{Paris, France}
      \resumeItemListStart
        \resumeItem{Short exp bullet 96.8\%.}
      \resumeItemListEnd
  \resumeSubHeadingListEnd
\section{PROJECTS \& RESEARCH EXPERIENCE}
  \resumeSubHeadingListStart
    \resumeProjectHeadingFourItemResearch{\textbf{Job Hunter: New Title}}{08/2026 -- 09/2026}{Personal}{Paris}
    \resumeItemListStart
      \resumeItem{Brief 1-page summary indexing 14,000+ postings.}
    \resumeItemListEnd
    \resumeProjectHeadingFourItemResearch{\textbf{Interpretability Based Dialog Policy Optimization of TOD}}{12/2022 -- 06/2024}{Uni}{Thesis}
    \resumeItemListStart
      \resumeItem{Skipped thesis.}
    \resumeItemListEnd
  \resumeSubHeadingListEnd
\end{document}
"""
)

SAMPLE_EN_2P = r"""
\section{PROFESSIONAL EXPERIENCE}
  \resumeSubHeadingListStart
    \resumeSubheading{DiliTrust}{03/2026 -- 08/2026}{ML Engineer Intern}{Paris, France}
      \resumeItemListStart
        \resumeItem{Detailed exp bullet 1 (96.8\%).}
        \resumeItem{Detailed exp bullet 2.}
      \resumeItemListEnd
  \resumeSubHeadingListEnd
\section{PROJECTS \& RESEARCH EXPERIENCE}
  \resumeSubHeadingListStart
    \resumeProjectHeadingFourItemResearch{\textbf{Job Hunter: New Title}}{08/2026 -- 09/2026}{Personal}{Paris}
    \projectdesc{Detailed project description with \href{https://example.com}{link text}.}
    \resumeItemListStart
      \resumeItem{Detailed bullet A.}
      \resumeItem{Detailed bullet B.}
    \resumeItemListEnd
  \resumeSubHeadingListEnd
"""


class SyncCvTests(unittest.TestCase):
    def test_scrub_removes_private_fields_and_ciorl(self) -> None:
        cleaned = sync_cv.scrub_tex(SAMPLE_EN_1P)
        self.assertIn(r"\documentclass[a4paper,10pt]{article}", cleaned)
        self.assertIn("hongmingfang.fr", cleaned)
        self.assertIn("github.com/Labyrintbs", cleaned)
        self.assertNotIn(FAKE_MOBILE, cleaned)
        self.assertNotIn("user@example.test", cleaned)
        self.assertNotIn("Work permit", cleaned)
        self.assertNotIn("ML Engineer summary EN.", cleaned)
        self.assertNotIn("Interpretability Based Dialog Policy Optimization of TOD", cleaned)

    def test_parse_and_merge_preserves_site_fields(self) -> None:
        p1 = sync_cv.parse_cv_tex(SAMPLE_EN_1P)
        p2 = sync_cv.parse_cv_tex(SAMPLE_EN_2P)
        self.assertEqual(p1["summary"], "ML Engineer summary EN.")
        self.assertEqual(p1["projects"]["job-hunter"]["bullets"], ["Brief 1-page summary indexing 14,000+ postings."])
        self.assertEqual(p2["projects"]["job-hunter"]["desc"], "Detailed project description with link text.")
        self.assertEqual(p2["projects"]["job-hunter"]["bullets"], ["Detailed bullet A.", "Detailed bullet B."])
        self.assertEqual(len(p2["experience"]["dilitrust-2026"]["highlights"]), 2)

        catalog = {
            "profile": {"summary": {"en": "old", "fr": "old"}},
            "projects": [
                {
                    "slug": "job-hunter",
                    "tier": "flagship",
                    "title": {"en": "old", "fr": "old"},
                    "summary_hr": {"en": "old", "fr": "old"},
                    "summary_tech": {"en": "old", "fr": "old"},
                    "details": {"en": ["old"], "fr": ["old"]},
                    "metrics": [{"label": {"en": "Scale", "fr": "Volume"}, "value": "14,000+"}],
                }
            ],
            "experience": [
                {
                    "slug": "dilitrust-2026",
                    "company": "DiliTrust",
                    "role": {"en": "old", "fr": "old"},
                    "highlights": {"en": ["old"], "fr": ["old"]},
                }
            ],
        }
        merged = sync_cv.merge_cvs_into_catalog(
            catalog,
            {"en": p1, "fr": {"summary": "", "projects": {}, "experience": {}}},
            {"en": p2, "fr": {"summary": "", "projects": {}, "experience": {}}},
        )
        proj = merged["projects"][0]
        self.assertEqual(proj["tier"], "flagship")
        self.assertEqual(proj["metrics"][0]["value"], "14,000+")
        self.assertEqual(proj["summary_hr"]["en"], "Brief 1-page summary indexing 14,000+ postings.")
        self.assertEqual(proj["details"]["en"], ["Detailed bullet A.", "Detailed bullet B."])
        self.assertEqual(merged["experience"][0]["role"]["en"], "ML Engineer Intern")
        self.assertEqual(merged["experience"][0]["highlights_brief"]["en"], ["Short exp bullet 96.8%."])
        self.assertEqual(len(merged["experience"][0]["highlights"]["en"]), 2)


if __name__ == "__main__":
    unittest.main()
