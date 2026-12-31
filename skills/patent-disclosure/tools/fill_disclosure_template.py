"""Fill the bundled invention disclosure DOCX without rebuilding its tables.

Input JSON is UTF-8. The bundled DOCX is copied into the case directory first;
only the designated answer cells are edited. Existing table geometry and labels
are checked again before the completed file replaces the copied template.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
from datetime import datetime
import json
import os
from pathlib import Path
import shutil
from tempfile import TemporaryDirectory

from docx import Document
from docx.image.image import Image
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches
from lxml import etree

from native_word_figures import add_native_figures, validate_spec


TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "技术交底书模板.docx"

# Table index, row, column. The other cells are template labels and explanations.
FIELDS = {
    "invention_name": (0, 4, 3),
    "keywords_zh": (0, 5, 3),
    "keywords_en": (0, 6, 3),
    "references_papers": (0, 7, 3),
    "references_patents": (0, 8, 3),
    "references_open_source": (0, 9, 3),
    "abstract": (0, 11, 1),
    "technical_field": (0, 13, 0),
    "background": (0, 15, 0),
    "problem_and_effects": (0, 17, 2),
    "embodiments": (0, 18, 2),
    "alternatives": (0, 19, 2),
    "figures_text": (0, 21, 0),
    "protection_points": (1, 1, 0),
}

CONTACT_FIELDS = {
    "inventor_name": ((0, 0, 3), (0, 1, 3)),
    "inventor_mobile": ((0, 0, 5),),
    "inventor_landline": ((0, 1, 5),),
    "inventor_email": ((0, 0, 7), (0, 1, 7)),
    "contact_name": ((0, 2, 3), (0, 3, 3)),
    "contact_mobile": ((0, 2, 5),),
    "contact_landline": ((0, 3, 5),),
    "contact_email": ((0, 2, 7), (0, 3, 7)),
}

IMAGE_CELLS = ((0, 11, 3), (0, 21, 0))


def cell_at(doc, address):
    table, row, column = address
    return doc.tables[table].cell(row, column)


def format_xml(element):
    return etree.tostring(element) if element is not None else None


def table_geometry(doc):
    result = []
    for table in doc.tables:
        rows = []
        for row in table.rows:
            cells = row._tr.findall(qn("w:tc"))
            rows.append(
                (
                    format_xml(row._tr.find(qn("w:trPr"))),
                    tuple(format_xml(cell.find(qn("w:tcPr"))) for cell in cells),
                )
            )
        result.append(
            (
                format_xml(table._tbl.tblPr),
                format_xml(table._tbl.tblGrid),
                tuple(rows),
            )
        )
    return tuple(result)


def set_cell_text(cell, value: str) -> None:
    """Replace answer text inside existing paragraph and run formatting."""
    paragraphs = cell.paragraphs
    paragraph = paragraphs[0]
    runs = paragraph.runs
    first = runs[0] if runs else paragraph.add_run()
    first.text = value
    for run in runs[1:]:
        run.text = ""
    # Preserve the paragraph structure, styles and properties of the template.
    for extra in paragraphs[1:]:
        for run in extra.runs:
            run.text = ""


def clear_cell_text(cell) -> None:
    set_cell_text(cell, "")


def picture_extent(file_path: Path, *, max_width: float, max_height: float):
    image = Image.from_file(str(file_path))
    factor = min(1.0, Inches(max_width) / image.width, Inches(max_height) / image.height)
    return int(image.width * factor), int(image.height * factor)


def add_picture(cell, file_path: Path, *, max_width: float, max_height: float) -> None:
    if not file_path.is_file():
        raise FileNotFoundError(file_path)
    paragraph = cell.paragraphs[0]
    width, height = picture_extent(file_path, max_width=max_width, max_height=max_height)
    paragraph.add_run().add_picture(str(file_path), width=width, height=height)


def add_figure(cell, file_path: Path, caption: str) -> None:
    paragraph = cell.add_paragraph()
    paragraph.style = cell.paragraphs[0].style
    original_run = cell.paragraphs[0].runs[0] if cell.paragraphs[0].runs else None
    caption_run = paragraph.add_run(caption)
    if original_run is not None:
        rpr = original_run._r.find(qn("w:rPr"))
        if rpr is not None:
            caption_run._r.insert(0, deepcopy(rpr))
    width, height = picture_extent(file_path, max_width=6.6, max_height=7.0)
    paragraph.add_run().add_picture(str(file_path), width=width, height=height)


def image_path(value: str, data_file: Path) -> Path:
    candidate = Path(value)
    return candidate if candidate.is_absolute() else data_file.parent / candidate


def fill(case_dir: Path, data_file: Path, template: Path = TEMPLATE) -> Path:
    payload = json.loads(data_file.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError("JSON root must be an object")
    for key in FIELDS:
        if not isinstance(payload.get(key), str) or not payload[key].strip():
            raise ValueError(f"Missing nonempty field: {key}")
    name = payload["invention_name"].strip()
    if any(char in name for char in '\\/:*?"<>|') or any(ord(char) < 32 for char in name):
        raise ValueError("invention_name contains a Windows filename character")
    if "【" in name or "】" in name:
        raise ValueError("invention_name must contain the actual case name")
    native = payload.get("native_figures")
    if native is not None:
        validate_spec(native)
        images = None
        representative = None
    else:
        # Legacy image input remains readable; new disclosures use native_figures.
        images = payload.get("figure_images")
        representative = payload.get("representative_image")
        if not isinstance(representative, str) or not representative.strip():
            raise ValueError("native_figures or representative_image is required")
        if not isinstance(images, list) or not images:
            raise ValueError("figure_images requires at least one image")
        for entry in images:
            if (not isinstance(entry, dict) or not isinstance(entry.get("path"), str)
                    or not entry["path"].strip() or not isinstance(entry.get("caption"), str)
                    or not entry["caption"].strip()):
                raise ValueError("Each figure_images entry needs path and caption")
        for path in [representative, *(entry["path"] for entry in images)]:
            if not image_path(path, data_file).is_file():
                raise FileNotFoundError(image_path(path, data_file))
            Image.from_file(str(image_path(path, data_file)))
    for key in CONTACT_FIELDS:
        if key in payload and not isinstance(payload[key], str):
            raise ValueError(f"{key} must be a string")

    case_dir.mkdir(parents=True, exist_ok=True)
    target = case_dir / f"技术交底书-{name}.docx"
    with TemporaryDirectory(prefix=".disclosure-", dir=case_dir) as stage:
        temporary = Path(stage) / target.name
        shutil.copy2(template, temporary)
        source = Document(template)
        doc = Document(temporary)
        expected_geometry = table_geometry(source)

        for key, address in FIELDS.items():
            set_cell_text(cell_at(doc, address), payload[key].strip())
        for key, addresses in CONTACT_FIELDS.items():
            if key in payload:
                value = payload[key]
                for address in addresses:
                    set_cell_text(cell_at(doc, address), value.strip())

        picture_cell = cell_at(doc, IMAGE_CELLS[0])
        clear_cell_text(picture_cell)
        if native is not None:
            add_native_figures(doc, native)
            # Only the answer row's no-split pagination property differs from the template.
            trpr = source.tables[0].rows[21]._tr.get_or_add_trPr()
            if trpr.find(qn("w:cantSplit")) is None:
                trpr.append(OxmlElement("w:cantSplit"))
            expected_geometry = table_geometry(source)
        else:
            add_picture(picture_cell, image_path(representative, data_file), max_width=3.4, max_height=3.2)
            figure_cell = cell_at(doc, IMAGE_CELLS[1])
            for entry in images:
                add_figure(figure_cell, image_path(entry["path"], data_file), entry["caption"])
            # The figure cell's first paragraph is the filled figure explanation;
            # additional caption/image paragraphs retain the same paragraph style.

        if table_geometry(doc) != expected_geometry:
            raise RuntimeError("Template table geometry or cell properties changed")
        filled_addresses = set(FIELDS.values()) | set(IMAGE_CELLS)
        filled_addresses.update(addr for addrs in CONTACT_FIELDS.values() for addr in addrs)
        filled_cells = {cell_at(source, address)._tc for address in filled_addresses}
        for ti, table in enumerate(source.tables):
            for ri, row in enumerate(table.rows):
                for ci, original in enumerate(row.cells):
                    address = (ti, ri, ci)
                    if original._tc not in filled_cells:
                        if original.text != doc.tables[ti].cell(ri, ci).text:
                            raise RuntimeError(f"Template label changed at {address}")
        doc.core_properties.title = f"技术交底书-{name}"
        doc.save(temporary)
        checked = Document(temporary)
        if table_geometry(checked) != expected_geometry:
            raise RuntimeError("Saved DOCX changed table geometry")
        if checked.tables[0].cell(4, 3).text != name:
            raise RuntimeError("Saved DOCX case name mismatch")
        if native is not None:
            if checked.inline_shapes or len(checked.tables[0].cell(11, 3).tables) != 1:
                raise RuntimeError("Native figures were not preserved")
            if len(checked.tables[0].cell(21, 0).tables) != len(native["diagrams"]):
                raise RuntimeError("Native diagram count mismatch")
        if target.exists():
            versions = case_dir / "versions"
            versions.mkdir(exist_ok=True)
            backup = versions / f"技术交底书-{name}_{datetime.now():%Y%m%d%H%M%S%f}.docx"
            shutil.copy2(target, backup)
        os.replace(temporary, target)
        return target


def main() -> None:
    parser = argparse.ArgumentParser(description="Fill the bundled DOCX disclosure template")
    parser.add_argument("--case-dir", type=Path, required=True)
    parser.add_argument("--data", type=Path, required=True, help="UTF-8 JSON field data")
    args = parser.parse_args()
    print(fill(args.case_dir, args.data))


if __name__ == "__main__":
    main()
