#!/usr/bin/env python
"""Check the four invention application DOCX files against reference page ranges.

Uses Microsoft Word's layout engine. DOCX metadata and python-docx cannot
reliably determine rendered page counts.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from docx import Document

from stdio_utf8 import ensure_utf8_stdio


PAGE_LIMITS = {
    "说明书摘要": (2, 2),  # one text page, then one abstract-figure page
    "权利要求书": (4, 4),
    "说明书": (25, 35),
    "说明书附图": (3, 5),
}


def check_counts(counts: dict[str, int]) -> list[str]:
    errors = []
    for stem, (minimum, maximum) in PAGE_LIMITS.items():
        count = counts.get(stem)
        if count is None:
            errors.append(f"{stem}: missing page count")
        elif not minimum <= count <= maximum:
            errors.append(f"{stem}: {count} pages; expected {minimum}–{maximum}")
    return errors


def check_abstract_structure(path: Path) -> list[str]:
    doc = Document(path)
    paragraphs = doc.paragraphs
    breaks = [i for i, p in enumerate(paragraphs) if p._p.xpath('.//w:br[@w:type="page"]')]
    figures = [i for i, p in enumerate(paragraphs) if p._p.xpath('.//w:drawing')]
    markers = [i for i, p in enumerate(paragraphs) if p.text.startswith("指定图")]
    body = [i for i, p in enumerate(paragraphs) if p.text.strip() and not p.text.startswith("指定图")]
    errors = []
    if len(breaks) != 1:
        errors.append(f"说明书摘要: expected one explicit page break before the abstract figure, found {len(breaks)}")
    if len(figures) != 1 or len(doc.inline_shapes) != 1:
        errors.append(f"说明书摘要: expected one embedded abstract figure, found {len(doc.inline_shapes)}")
    if len(markers) != 1:
        errors.append("说明书摘要: missing specified figure number")
    if not body:
        errors.append("说明书摘要: missing abstract text")
    if len(breaks) == len(figures) == len(markers) == 1 and body:
        if not max(body) < breaks[0] < markers[0] < figures[0]:
            errors.append("说明书摘要: text, page break, figure number and image are in the wrong order")
    return errors


def word_page_counts(root: Path) -> tuple[dict[str, int], dict[str, int]]:
    if sys.platform != "win32":
        raise RuntimeError("Microsoft Word page layout is required on Windows")
    try:
        import win32com.client
    except ImportError as exc:
        raise RuntimeError("pywin32 is required to count Word pages") from exc

    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    counts = {}
    abstract_pages = {}
    try:
        for stem in PAGE_LIMITS:
            path = (root / f"{stem}.docx").resolve()
            if not path.is_file():
                raise FileNotFoundError(path)
            doc = word.Documents.Open(str(path), ReadOnly=True, AddToRecentFiles=False)
            try:
                doc.Repaginate()
                counts[stem] = int(doc.ComputeStatistics(2))  # wdStatisticPages
                if stem == "说明书摘要":
                    for paragraph in doc.Paragraphs:
                        content = paragraph.Range.Text.strip()
                        if content.startswith("指定图"):
                            abstract_pages["marker"] = int(paragraph.Range.Information(3))
                        elif content and "text" not in abstract_pages:
                            abstract_pages["text"] = int(paragraph.Range.Information(3))
                    if doc.InlineShapes.Count == 1:
                        abstract_pages["figure"] = int(doc.InlineShapes.Item(1).Range.Information(3))
            finally:
                doc.Close(SaveChanges=False)
    finally:
        word.Quit()
    return counts, abstract_pages


def main(argv: list[str] | None = None) -> int:
    ensure_utf8_stdio()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", type=Path, required=True)
    args = parser.parse_args(argv)
    root = args.dir.expanduser().resolve()
    try:
        counts, abstract_pages = word_page_counts(root)
        errors = check_counts(counts)
        errors.extend(check_abstract_structure(root / "说明书摘要.docx"))
        if abstract_pages != {"text": 1, "marker": 2, "figure": 2}:
            errors.append(f"说明书摘要: wrong rendered page placement: {abstract_pages}")
    except Exception as exc:
        print(f"APPLICATION_PAGES: ok=0 reason={exc}")
        return 1
    print("APPLICATION_PAGES: ok={} {}".format(
        int(not errors), " ".join(f"{stem}={count}" for stem, count in counts.items())
    ))
    for error in errors:
        print("ERROR: " + error)
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
