#!/usr/bin/env python
"""从用户提供的递交版 DOCX 提取无案件内容的四件套排版模板。"""

from __future__ import annotations

import argparse
from copy import deepcopy
from pathlib import Path

from docx import Document
from docx.oxml import OxmlElement
from docx.oxml.ns import qn


def donor(source, index: int, marker: str):
    """保留样本段落及首个文字 run 的段落属性与字体属性。"""
    original = source.paragraphs[index]
    p = OxmlElement("w:p")
    if original._p.pPr is not None:
        p.append(deepcopy(original._p.pPr))
    r = OxmlElement("w:r")
    exemplar = next((run for run in original.runs if run.text.strip()), None)
    if exemplar is not None and exemplar._r.rPr is not None:
        r.append(deepcopy(exemplar._r.rPr))
    t = OxmlElement("w:t")
    t.text = marker
    r.append(t)
    p.append(r)
    return p


def clear_body(doc):
    body = doc._element.body
    for child in list(body):
        if child.tag != qn("w:sectPr"):
            body.remove(child)
    return body


def write_template(source_path: Path, dest: Path, parts: list[tuple[int, str]], section_number: int):
    source = Document(source_path)
    doc = Document()
    body = clear_body(doc)
    sect = body.sectPr
    sample = source.sections[section_number]
    page = doc.sections[0]
    for attr in ("page_width", "page_height", "top_margin", "bottom_margin", "left_margin", "right_margin", "header_distance", "footer_distance"):
        setattr(page, attr, getattr(sample, attr))
    header = page.header.paragraphs[0]._p
    original_header = sample.header.paragraphs[0]._p
    header.getparent().replace(header, deepcopy(original_header))
    footer = page.footer.paragraphs[0]
    footer.alignment = 2  # right-aligned page number; no source case identifier
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    footer._p.append(field)
    for index, marker in parts:
        body.insert(len(body) - (1 if sect is not None else 0), donor(source, index, marker))
    props = doc.core_properties
    props.title = ""
    props.subject = ""
    props.keywords = ""
    props.comments = ""
    props.author = ""
    props.last_modified_by = ""
    dest.parent.mkdir(parents=True, exist_ok=True)
    doc.save(dest)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source-757", type=Path, required=True)
    ap.add_argument("--source-759", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    profiles = {
        "caict-20261218-songti": (args.source_757, {"abstract": (0, 6), "claims": (10, 11), "spec": (55, 56, 57), "figures": (216, 217)}),
        "caict-20261218-kaiti": (args.source_759, {"abstract": (0, 291), "claims": (12, 13), "spec": (60, 61, 62), "figures": (290, 291)}),
    }
    for profile, (source, indices) in profiles.items():
        if not source.is_file():
            raise FileNotFoundError(source)
        root = args.output / profile
        write_template(source, root / "说明书摘要.docx", [(indices["abstract"][0], "{{ABSTRACT_BODY}}"), (indices["abstract"][1], "{{ABSTRACT_FIGURE}}")], 0)
        write_template(source, root / "权利要求书.docx", [(indices["claims"][0], "{{CLAIM_FIRST}}"), (indices["claims"][1], "{{CLAIM_BODY}}")], 2)
        write_template(source, root / "说明书.docx", [(indices["spec"][0], "{{TITLE}}"), (indices["spec"][1], "{{SECTION}}"), (indices["spec"][2], "{{BODY}}")], 3)
        write_template(source, root / "说明书附图.docx", [(indices["figures"][0], "{{IMAGE}}"), (indices["figures"][1], "{{CAPTION}}")], 4)
        print(profile, "templates=4")


if __name__ == "__main__":
    main()
