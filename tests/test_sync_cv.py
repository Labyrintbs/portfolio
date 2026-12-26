"""Unit tests for scripts/sync_cv.py privacy scrubbing."""

from __future__ import annotations

import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import sync_cv  # noqa: E402


FAKE_MOBILE = "(+33)" + " 06 00 00 00 00"

SAMPLE_EN_TEX = (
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
    \resumeProjectHeadingFourItemResearch
     {\textbf{Interpretability Based Dialog Policy Optimization of TOD}}{12/2022 -- 06/2024}{Uni}{Thesis}
    \resumeItemListStart
        \resumeItem{Details.}
    \resumeItemListEnd
\end{document}
"""
)

SAMPLE_FR_TEX = (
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
    {Ingénieur Machine Learning (CDI/CDD), \textbf{disponible immédiatement}} \\
    {Autorisation de travail : \textbf{TEMP_PERMIT}}
    \vspace{-5pt}
\end{center}
\end{document}
"""
)


class SyncCvScrubTests(unittest.TestCase):
    def test_scrub_en_removes_private_fields_and_ciorl(self) -> None:
        cleaned = sync_cv.scrub_tex(SAMPLE_EN_TEX)
        self.assertIn(r"\documentclass[a4paper,10pt]{article}", cleaned)
        self.assertIn("hongmingfang.fr", cleaned)
        self.assertIn("github.com/Labyrintbs", cleaned)
        self.assertNotIn("06 00 00 00 00", cleaned)
        self.assertNotIn("user@example.test", cleaned)
        self.assertNotIn("Work permit", cleaned)
        self.assertNotIn("Interpretability Based Dialog Policy Optimization of TOD", cleaned)

    def test_scrub_fr_removes_private_fields(self) -> None:
        cleaned = sync_cv.scrub_tex(SAMPLE_FR_TEX)
        self.assertIn("hongmingfang.fr", cleaned)
        self.assertNotIn(FAKE_MOBILE, cleaned)
        self.assertNotIn("user@example.test", cleaned)
        self.assertNotIn("Autorisation de travail", cleaned)


if __name__ == "__main__":
    unittest.main()
