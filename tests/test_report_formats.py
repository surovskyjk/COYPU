import os
import pytest
import report_formats

SAMPLE_LINES = [
    "=== Geometry Report ===",
    "",
    "--- Curve | station: 1.234 ---",
    "D: 100 mm & I: 50%",
    "",
    "=== Limiting Factors Statistics ===",
    "Total: 3",
]


def testLinesToPlainTextJoinsWithNewlines():
    assert report_formats.linesToPlainText(SAMPLE_LINES) == "\n".join(SAMPLE_LINES)


def testLinesToMarkdownConvertsHeaders():
    md = report_formats.linesToMarkdown(SAMPLE_LINES, "My Report")
    assert md.startswith("# My Report")
    assert "## Geometry Report" in md
    assert "### Curve | station: 1.234" in md
    assert "    D: 100 mm & I: 50%" in md


def testLinesToHtmlEscapesSpecialCharacters():
    htmlText = report_formats.linesToHtml(SAMPLE_LINES, "My Report")
    assert "<title>My Report</title>" in htmlText
    assert "&amp;" in htmlText  # the "&" in "D: 100 mm & I: 50%" must be escaped


def testEscapeTexHandlesSpecialCharacters():
    assert report_formats.escapeTex("50% & $5_x #1") == r"50\% \& \$5\_x \#1"
    assert report_formats.escapeTex("a\\b") == r"a\textbackslash{}b"


def testLinesToTexProducesValidLatexSkeleton():
    tex = report_formats.linesToTex(SAMPLE_LINES, "My Report")
    assert tex.startswith(r"\documentclass{article}")
    assert r"\begin{document}" in tex
    assert r"\end{document}" in tex
    assert r"\%" in tex  # the "%" from the sample lines must be escaped, not left as a LaTeX comment


def testRowsToCsvWritesHeaderAndRows(tmp_path):
    filePath = tmp_path / "out.csv"
    report_formats.rowsToCsv(str(filePath), ["a", "b"], [[1, 2], [3, 4]])
    content = filePath.read_text(encoding="utf-8")
    assert "a,b" in content
    assert "1,2" in content
    assert "3,4" in content


def testWriteReportFileDispatchesByExtension(tmp_path):
    txtPath = tmp_path / "report.txt"
    mdPath = tmp_path / "report.md"
    texPath = tmp_path / "report.tex"
    report_formats.writeReportFile(SAMPLE_LINES, str(txtPath), "Title")
    report_formats.writeReportFile(SAMPLE_LINES, str(mdPath), "Title")
    report_formats.writeReportFile(SAMPLE_LINES, str(texPath), "Title")
    assert txtPath.read_text(encoding="utf-8") == report_formats.linesToPlainText(SAMPLE_LINES)
    assert mdPath.read_text(encoding="utf-8").startswith("# Title")
    assert texPath.read_text(encoding="utf-8").startswith(r"\documentclass")
