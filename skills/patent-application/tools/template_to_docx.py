#!/usr/bin/env python
"""Copy an application DOCX template first, then fill its preserved paragraph formats."""

from __future__ import annotations

import re
import os
import shutil
from copy import deepcopy
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches
from PIL import Image, ImageChops


_IMAGE = re.compile(r"^!\[([^]]*)\]\(([^)]+)\)$")
_HEADING = re.compile(r"^(#{1,6})\s+(.+)$")
_CLAIM = re.compile(r"^\d+[.、．]\s*")
_INLINE = re.compile(r"(\\\(.+?\\\)|(?<!\$)\$(?!\$).+?(?<!\$)\$(?!\$)|\*\*.+?\*\*|`[^`]+`)")


def _append_text(p, donor, text: str):
    example = next((r for r in donor.runs if r.text), None)
    for part in _INLINE.split(text):
        if not part:
            continue
        if (part.startswith(r"\(") and part.endswith(r"\)")) or (part.startswith("$") and part.endswith("$")):
            from math_to_omml import try_latex_to_omml

            expression = part[2:-2] if part.startswith(r"\(") else part[1:-1]
            formula = try_latex_to_omml(expression, display=False)
            if formula is None:
                raise ValueError(f"cannot convert inline formula to Word equation: {part}")
            p._p.append(formula)
            continue
        bold = part.startswith("**") and part.endswith("**")
        if bold:
            part = part[2:-2]
        elif part.startswith("`") and part.endswith("`"):
            part = part[1:-1]
        run = p.add_run(part)
        if example is not None and example._r.rPr is not None:
            run._r.insert(0, deepcopy(example._r.rPr))
        if bold:
            run.bold = True


def _donors(template_doc: Document) -> dict[str, object]:
    result = {}
    for paragraph in template_doc.paragraphs:
        name = paragraph.text.strip()
        if name.startswith("{{") and name.endswith("}}"):
            result[name.strip("{} ")] = paragraph
    return result


def _empty_body(doc: Document):
    body = doc._element.body
    for element in list(body):
        if element.tag != qn("w:sectPr"):
            body.remove(element)


def _paragraph(doc: Document, donor, text: str = ""):
    p = doc.add_paragraph()
    if donor._p.pPr is not None:
        p._p.insert(0, deepcopy(donor._p.pPr))
    if text:
        _append_text(p, donor, text)
    return p


def _append_image(doc: Document, donor, path: Path):
    if not path.is_file():
        raise FileNotFoundError(path)
    p = _paragraph(doc, donor)
    p.alignment = donor.alignment or WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    # The submitted examples center figures without colored backgrounds.
    with Image.open(path) as image:
        pixel_w, pixel_h = image.size
        red, green, blue = image.convert("RGB").split()
        if ImageChops.difference(red, green).getbbox() or ImageChops.difference(green, blue).getbbox():
            raise ValueError(f"application figure must be black/white or grayscale: {path}")
    width = min(5.85, 8.2 * pixel_w / pixel_h)
    run.add_picture(str(path), width=Inches(width))
    return p


def _abstract_figure_path(base: Path, number: str) -> Path:
    candidates = (
        base / "figures" / f"图{number}.png",
        base / f"图{number}.png",
    )
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    raise FileNotFoundError(f"missing abstract figure: {', '.join(str(p) for p in candidates)}")


def _table(doc: Document, rows: list[list[str]], donor):
    if not rows:
        return
    table = doc.add_table(rows=0, cols=len(rows[0]))
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        line = OxmlElement(f"w:{edge}")
        line.set(qn("w:val"), "single")
        line.set(qn("w:sz"), "6")
        line.set(qn("w:color"), "000000")
        borders.append(line)
    table._tbl.tblPr.append(borders)
    for values in rows:
        cells = table.add_row().cells
        for cell, value in zip(cells, values):
            p = cell.paragraphs[0]
            if donor._p.pPr is not None:
                if p._p.pPr is not None:
                    p._p.remove(p._p.pPr)
                p._p.insert(0, deepcopy(donor._p.pPr))
            _append_text(p, donor, value.strip())


def _rows(lines: list[str], start: int) -> tuple[list[list[str]], int]:
    out = []
    i = start
    while i < len(lines) and lines[i].strip().startswith("|"):
        row = [x.strip() for x in lines[i].strip().strip("|").split("|")]
        if not all(re.fullmatch(r":?-{3,}:?", x or "") for x in row):
            out.append(row)
        i += 1
    return out, i


def fill(template: Path, markdown: Path, output: Path, kind: str):
    if kind not in {"权利要求书", "说明书", "说明书摘要", "说明书附图"}:
        raise ValueError(kind)
    output.parent.mkdir(parents=True, exist_ok=True)
    staged = output.with_name(output.name + ".template-staging")
    shutil.copyfile(template, staged)
    try:
        return _fill_staged(staged, markdown, output, kind)
    finally:
        if staged.exists():
            staged.unlink()


def _fill_staged(staged: Path, markdown: Path, output: Path, kind: str):
    doc = Document(staged)
    donors = _donors(doc)
    _empty_body(doc)
    lines = markdown.read_text(encoding="utf-8").splitlines()
    base = markdown.parent
    abstract_figure_written = False
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        i += 1
        if not line:
            continue
        if line in ("$$", r"\["):
            closing = "$$" if line == "$$" else r"\]"
            parts = []
            while i < len(lines) and lines[i].strip() != closing:
                parts.append(lines[i])
                i += 1
            if i >= len(lines):
                raise ValueError(f"unclosed display equation in {markdown}")
            i += 1
            from math_to_omml import try_latex_to_omml

            formula = try_latex_to_omml("\n".join(parts), display=True)
            if formula is None:
                raise ValueError(f"cannot convert display formula to Word equation in {markdown}")
            donor = donors.get("BODY") or donors.get("CLAIM_BODY") or donors.get("ABSTRACT_BODY")
            paragraph = _paragraph(doc, donor)
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            paragraph._p.append(formula)
            continue
        if line.startswith("<!--") and line.endswith("-->"):
            continue
        match = _IMAGE.fullmatch(line)
        if match:
            _append_image(doc, donors.get("IMAGE") or donors.get("BODY"), (base / match.group(2)).resolve())
            continue
        if line.startswith("|"):
            rows, i = _rows(lines, i - 1)
            _table(doc, rows, donors.get("BODY") or donors.get("CLAIM_BODY"))
            continue
        heading = _HEADING.fullmatch(line)
        if kind == "权利要求书":
            if heading:
                continue
            donor = donors["CLAIM_FIRST"] if _CLAIM.match(line) else donors["CLAIM_BODY"]
            _paragraph(doc, donor, line)
            continue
        if kind == "说明书摘要":
            if heading:
                continue
            if line.startswith("摘要附图") or line.startswith("指定图"):
                number = re.fullmatch(r"(?:摘要附图指定图|指定图)\s*(\d+)[。.]?", line)
                if number is None or abstract_figure_written:
                    raise ValueError(f"invalid or repeated abstract figure designation: {line}")
                figure_number = number.group(1)
                doc.add_page_break()
                _paragraph(doc, donors["ABSTRACT_FIGURE"], f"指定图{figure_number}")
                _append_image(doc, donors["ABSTRACT_FIGURE"], _abstract_figure_path(base, figure_number))
                abstract_figure_written = True
            else:
                _paragraph(doc, donors["ABSTRACT_BODY"], line)
            continue
        if kind == "说明书":
            if heading:
                depth, label = len(heading.group(1)), heading.group(2)
                if depth == 1 and label == "说明书":
                    continue
                if depth == 2:
                    _paragraph(doc, donors["TITLE"], label)
                else:
                    _paragraph(doc, donors["SECTION"], label)
            else:
                _paragraph(doc, donors["BODY"], line)
            continue
        if kind == "说明书附图":
            if heading:
                continue
            figure_number = re.match(r"^(图\s*\d+)", line)
            _paragraph(doc, donors["CAPTION"], figure_number.group(1).replace(" ", "") if figure_number else line)
    doc.save(staged)
    os.replace(staged, output)
    return output
