#!/usr/bin/env python
"""Check four delivered DOCX files against one integrated CAICT template profile."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH


STEMS = ("权利要求书", "说明书", "说明书摘要", "说明书附图")
DEFAULT_PROFILE = "caict-20261218-kaiti"
TEMPLATES = Path(__file__).resolve().parents[1] / "templates"


def _font_tuple(run):
    color = run.font.color.rgb if run.font.color else None
    return (run.font.name, run.font.size, str(color) if color else None)


def check(root: Path, profile: str = DEFAULT_PROFILE):
    errors = []
    metrics = {}
    for stem in STEMS:
        output = root / f"{stem}.docx"
        template = TEMPLATES / profile / f"{stem}.docx"
        if not output.is_file():
            errors.append(f"missing {output.name}")
            continue
        doc, model = Document(output), Document(template)
        page, expected = doc.sections[0], model.sections[0]
        if page.header.paragraphs[0].text != expected.header.paragraphs[0].text:
            errors.append(f"{stem}: section header differs from template")
        for attr in ("page_width", "page_height", "top_margin", "bottom_margin", "left_margin", "right_margin"):
            if getattr(page, attr) != getattr(expected, attr):
                errors.append(f"{stem}: {attr} differs from template")
        if not doc.paragraphs:
            errors.append(f"{stem}: no paragraphs")
            continue
        headings = set()
        markdown = root / f"{stem}.md"
        if markdown.is_file():
            headings = set(re.findall(r"(?m)^#{2,6}\s+(.+?)\s*$", markdown.read_text(encoding="utf-8")))
        for i, paragraph in enumerate(doc.paragraphs):
            if "{{" in paragraph.text or "}}" in paragraph.text:
                errors.append(f"{stem}: unresolved placeholder in paragraph {i+1}")
            run = next((r for r in paragraph.runs if r.text.strip()), None)
            if run is None:
                continue
            if stem == "说明书":
                exemplar = model.paragraphs[0] if i == 0 else model.paragraphs[1] if paragraph.text in headings else model.paragraphs[2]
            elif stem == "权利要求书":
                exemplar = model.paragraphs[0] if re.match(r"^\d+[.、．]", paragraph.text) else model.paragraphs[1]
            elif stem == "说明书摘要":
                exemplar = model.paragraphs[1] if paragraph.text.startswith("指定图") else model.paragraphs[0]
            else:
                exemplar = model.paragraphs[1]
            expected_run = next(r for r in exemplar.runs if r.text)
            if _font_tuple(run) != _font_tuple(expected_run):
                errors.append(f"{stem}: font/size/color differs in paragraph {i+1}")
            if exemplar is model.paragraphs[0] and stem == "说明书" and run.bold != expected_run.bold:
                errors.append("说明书: title weight differs from template")
            if stem == "说明书" and paragraph.text in headings and run.bold != expected_run.bold:
                errors.append(f"说明书: heading weight differs in paragraph {i+1}")
            if paragraph.paragraph_format.line_spacing != exemplar.paragraph_format.line_spacing:
                errors.append(f"{stem}: line spacing differs in paragraph {i+1}")
        if stem == "说明书" and doc.paragraphs[0].alignment != WD_ALIGN_PARAGRAPH.CENTER:
            errors.append("说明书: title is not centered")
        if stem == "说明书附图":
            if not doc.inline_shapes:
                errors.append("说明书附图: no embedded figures")
            if any(p.alignment != WD_ALIGN_PARAGRAPH.CENTER for p in doc.paragraphs):
                errors.append("说明书附图: figure or caption is not centered")
        if doc.tables:
            donor = model.paragraphs[-1]
            donor_run = next(r for r in donor.runs if r.text)
            for table_index, table in enumerate(doc.tables, 1):
                if 'w:color="000000"' not in table._tbl.xml:
                    errors.append(f"{stem}: table {table_index} lacks black borders")
                for row in table.rows:
                    for cell in row.cells:
                        for paragraph in cell.paragraphs:
                            for run in paragraph.runs:
                                if run.text.strip() and _font_tuple(run) != _font_tuple(donor_run):
                                    errors.append(f"{stem}: table {table_index} cell font differs from template")
                                    break
        metrics[stem] = {"paragraphs": len(doc.paragraphs), "images": len(doc.inline_shapes)}
    return errors, metrics


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True, type=Path)
    ap.add_argument("--template-profile", default=DEFAULT_PROFILE, choices=("caict-20261218-kaiti", "caict-20261218-songti"))
    args = ap.parse_args()
    errors, metrics = check(args.dir, args.template_profile)
    print(f"APPLICATION_FORMAT: ok={int(not errors)} files={len(metrics)} profile={args.template_profile}")
    for error in errors:
        print("ERROR: " + error)
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
