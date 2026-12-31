"""Editable monochrome box diagrams inside the disclosure template's figure cells."""

from __future__ import annotations

from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_ROW_HEIGHT_RULE, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


def validate_spec(spec: object) -> dict:
    if not isinstance(spec, dict):
        raise ValueError("native_figures must be an object")
    representative = spec.get("representative")
    diagrams = spec.get("diagrams")
    if not isinstance(representative, list) or not 2 <= len(representative) <= 5:
        raise ValueError("native_figures.representative requires 2–5 labels")
    if not isinstance(diagrams, list) or not diagrams:
        raise ValueError("native_figures.diagrams requires at least one diagram")
    if any(not isinstance(x, str) or not x.strip() for x in representative):
        raise ValueError("representative labels must be nonempty strings")
    _dimension(spec.get("representative_width", 2.45), 1.8, 3.0, "representative_width")
    for item in diagrams:
        if not isinstance(item, dict) or not isinstance(item.get("caption"), str) or not item["caption"].strip():
            raise ValueError("each native diagram needs a caption")
        steps = item.get("steps")
        layout = item.get("layout")
        expected = {"snake": (6, 6), "horizontal": (2, 3), "vertical": (2, 5)}.get(layout)
        if expected is None or not isinstance(steps, list) or not expected[0] <= len(steps) <= expected[1]:
            raise ValueError("diagram layout/step count must be snake=6, horizontal=2–3 or vertical=2–5")
        if any(not isinstance(x, str) or not x.strip() for x in steps):
            raise ValueError("diagram steps must be nonempty strings")
        box = _dimension(item.get("box_width", 1.56), 1.0, 1.9, "box_width")
        gap = _dimension(item.get("gap_width", .39), .2, .7, "gap_width")
        if (3 if layout == "snake" else len(steps) if layout == "horizontal" else 1) * box + (2 if layout == "snake" else len(steps) - 1 if layout == "horizontal" else 0) * gap > 6.4:
            raise ValueError("native diagram is wider than the figure cell")
    return spec


def _dimension(value: object, minimum: float, maximum: float, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not minimum <= value <= maximum:
        raise ValueError(f"{name} must be between {minimum} and {maximum} inches")
    return float(value)


def _border(cell, enabled: bool) -> None:
    tcpr = cell._tc.get_or_add_tcPr()
    borders = tcpr.find(qn("w:tcBorders"))
    if borders is None:
        borders = OxmlElement("w:tcBorders")
        tcpr.append(borders)
    for edge in ("top", "left", "bottom", "right"):
        element = borders.find(qn("w:" + edge))
        if element is None:
            element = OxmlElement("w:" + edge)
            borders.append(element)
        element.set(qn("w:val"), "single" if enabled else "nil")
        if enabled:
            element.set(qn("w:sz"), "8")
            element.set(qn("w:color"), "000000")
    shading = tcpr.find(qn("w:shd"))
    if shading is not None:
        tcpr.remove(shading)


def _write(cell, label: str, *, boxed: bool) -> None:
    _border(cell, boxed)
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    cell.text = ""
    paragraph = cell.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(0)
    paragraph.paragraph_format.space_after = Pt(0)
    run = paragraph.add_run(label)
    run.font.name = "Microsoft YaHei"
    run.font.size = Pt(8.5 if boxed else 11)
    run.font.color.rgb = RGBColor(0, 0, 0)
    run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")


def _vertical(parent, labels: list[str], *, width: float) -> None:
    table = parent.add_table(rows=len(labels) * 2 - 1, cols=1)
    table.autofit = False
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.columns[0].width = Inches(width)
    for index, row in enumerate(table.rows):
        row.cells[0].width = Inches(width)
        _write(row.cells[0], labels[index // 2] if index % 2 == 0 else "↓", boxed=index % 2 == 0)
        row.height = Inches(.28 if index % 2 == 0 else .13)
        row.height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST


def _horizontal(parent, labels: list[str], *, box_width: float, gap_width: float) -> None:
    columns = len(labels) * 2 - 1
    table = parent.add_table(rows=1, cols=columns)
    table.autofit = False
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    widths = [box_width if index % 2 == 0 else gap_width for index in range(columns)]
    for index, (cell, width) in enumerate(zip(table.rows[0].cells, widths)):
        table.columns[index].width = Inches(width)
        cell.width = Inches(width)
        _write(cell, labels[index // 2] if index % 2 == 0 else "→", boxed=index % 2 == 0)


def _snake(parent, labels: list[str], *, box_width: float, gap_width: float) -> None:
    table = parent.add_table(rows=3, cols=5)
    table.autofit = False
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    widths = [box_width, gap_width, box_width, gap_width, box_width]
    entries = {(0, 0): "S1 " + labels[0], (0, 1): "→", (0, 2): "S2 " + labels[1],
               (0, 3): "→", (0, 4): "S3 " + labels[2], (1, 4): "↓",
               (2, 0): "S6 " + labels[5], (2, 1): "←", (2, 2): "S5 " + labels[4],
               (2, 3): "←", (2, 4): "S4 " + labels[3]}
    for col, width in enumerate(widths):
        table.columns[col].width = Inches(width)
        for row in table.rows:
            row.cells[col].width = Inches(width)
    for row in range(3):
        for col in range(5):
            label = entries.get((row, col), "")
            _write(table.cell(row, col), label, boxed=bool(label) and label not in {"→", "←", "↓"})
    table.rows[1].height = Inches(.13)
    table.rows[1].height_rule = WD_ROW_HEIGHT_RULE.AT_LEAST


def add_native_figures(doc, spec: dict) -> None:
    """Add diagrams to answer cells; keep template labels and outer table cells intact."""
    spec = validate_spec(spec)
    _vertical(doc.tables[0].cell(11, 3), spec["representative"], width=spec.get("representative_width", 2.45))
    figure_cell = doc.tables[0].cell(21, 0)
    for item in spec["diagrams"]:
        figure_cell.add_paragraph(item["caption"].strip())
        layout = item["layout"]
        if layout == "snake":
            _snake(figure_cell, item["steps"], box_width=item.get("box_width", 1.56), gap_width=item.get("gap_width", .39))
        elif layout == "horizontal":
            _horizontal(figure_cell, item["steps"], box_width=item.get("box_width", 1.56), gap_width=item.get("gap_width", .39))
        else:
            _vertical(figure_cell, item["steps"], width=item.get("box_width", 1.56))
    # A large figure row must move intact to the next page instead of clipping.
    trpr = doc.tables[0].rows[21]._tr.get_or_add_trPr()
    if trpr.find(qn("w:cantSplit")) is None:
        trpr.append(OxmlElement("w:cantSplit"))
