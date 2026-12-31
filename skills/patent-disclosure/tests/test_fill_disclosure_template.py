"""The filled disclosure must retain the bundled Word form."""

from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import BadZipFile

from docx import Document
from docx.image.exceptions import UnrecognizedImageError
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from lxml import etree

TOOLS = Path(__file__).resolve().parents[1] / "tools"
sys.path.insert(0, str(TOOLS))
from fill_disclosure_template import FIELDS, TEMPLATE, fill, table_geometry  # noqa: E402


PNG = bytes.fromhex(
    "89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c489"
    "0000000b49444154789c636000020000050001a5f645400000000049454e44ae426082"
)


def xml_or_none(element):
    return etree.tostring(element) if element is not None else None


class FillDisclosureTemplateTests(unittest.TestCase):
    def prepare(self, case: Path) -> Path:
        example = TEMPLATE.parent / "disclosure_fields.example.json"
        data = json.loads(example.read_text(encoding="utf-8"))
        path = case / "内容.json"
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return path

    def prepare_images(self, case: Path) -> Path:
        (case / "图1.png").write_bytes(PNG)
        example = TEMPLATE.parent / "disclosure_fields.example.json"
        data = json.loads(example.read_text(encoding="utf-8"))
        del data["native_figures"]
        data["representative_image"] = "图1.png"
        data["figure_images"] = [{"path": "图1.png", "caption": "图1 技术流程"}]
        path = case / "内容.json"
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        return path

    def test_preserves_form_and_backs_up_prior_version(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            case = Path(directory)
            data = self.prepare(case)
            target = fill(case, data)
            source, result = Document(TEMPLATE), Document(target)
            self.assertEqual(target.name, "技术交底书-一种示例技术方法及系统.docx")
            trpr = source.tables[0].rows[21]._tr.get_or_add_trPr()
            trpr.append(OxmlElement("w:cantSplit"))
            self.assertEqual(table_geometry(source), table_geometry(result))
            self.assertEqual(source.styles.element.xml, result.styles.element.xml)
            self.assertEqual(
                [(s.page_width, s.page_height, s.top_margin, s.bottom_margin, s.left_margin, s.right_margin)
                 for s in source.sections],
                [(s.page_width, s.page_height, s.top_margin, s.bottom_margin, s.left_margin, s.right_margin)
                 for s in result.sections],
            )
            self.assertEqual(len(source.tables), len(result.tables))
            for key, (ti, ri, ci) in FIELDS.items():
                before = source.tables[ti].cell(ri, ci).paragraphs[0]
                after = result.tables[ti].cell(ri, ci).paragraphs[0]
                self.assertEqual(before.style.name, after.style.name, key)
                self.assertEqual(
                    xml_or_none(before._p.find(qn("w:pPr"))),
                    xml_or_none(after._p.find(qn("w:pPr"))), key
                )
                if before.runs:
                    self.assertEqual(
                        xml_or_none(before.runs[0]._r.find(qn("w:rPr"))),
                        xml_or_none(after.runs[0]._r.find(qn("w:rPr"))),
                        key,
                    )
            self.assertEqual(result.tables[0].cell(4, 3).text, "一种示例技术方法及系统")
            self.assertEqual(result.tables[0].cell(0, 3).text, "许金良")
            self.assertEqual(len(result.inline_shapes), 0)
            self.assertEqual(len(result.tables[0].cell(11, 3).tables), 1)
            self.assertEqual(len(result.tables[0].cell(21, 0).tables), 2)
            for diagram in (result.tables[0].cell(11, 3).tables[0],
                            *result.tables[0].cell(21, 0).tables):
                for row in diagram.rows:
                    for cell in row.cells:
                        tcpr = cell._tc.get_or_add_tcPr()
                        self.assertIsNone(tcpr.find(qn("w:shd")))
                        borders = tcpr.find(qn("w:tcBorders"))
                        for edge in ("top", "left", "bottom", "right"):
                            line = borders.find(qn("w:" + edge))
                            if line.get(qn("w:val")) == "single":
                                self.assertEqual(line.get(qn("w:color")), "000000")
            first = target.read_bytes()
            fill(case, data)
            backups = list((case / "versions").glob("*.docx"))
            self.assertEqual(len(backups), 1)
            self.assertEqual(backups[0].read_bytes(), first)

    def test_missing_image_does_not_create_output(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            case = Path(directory)
            data = self.prepare_images(case)
            (case / "图1.png").unlink()
            with self.assertRaises(FileNotFoundError):
                fill(case, data)
            self.assertEqual(list(case.glob("*.docx")), [])

    def test_invalid_revision_keeps_existing_document(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            case = Path(directory)
            data = self.prepare_images(case)
            target = fill(case, data)
            original = target.read_bytes()
            (case / "图1.png").write_bytes(b"not an image")
            with self.assertRaises(UnrecognizedImageError):
                fill(case, data)
            self.assertEqual(target.read_bytes(), original)
            self.assertFalse((case / "versions").exists())
            self.assertEqual(list(case.glob(".disclosure-*")), [])

    def test_failure_after_staging_cleans_temporary_copy(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            case = Path(directory)
            data = self.prepare(case)
            bad_template = case / "broken-template.docx"
            bad_template.write_bytes(b"not a docx")
            with self.assertRaises(BadZipFile):
                fill(case, data, template=bad_template)
            self.assertEqual(list(case.glob(".disclosure-*")), [])
            self.assertEqual(list(case.glob("技术交底书-*.docx")), [])

    def test_invalid_native_diagram_does_not_create_output(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            case = Path(directory)
            data = self.prepare(case)
            payload = json.loads(data.read_text(encoding="utf-8"))
            payload["native_figures"]["diagrams"][0]["steps"] = ["只有一步"]
            data.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            with self.assertRaises(ValueError):
                fill(case, data)
            self.assertFalse(list(case.glob("*.docx")))

    def test_figure_width_can_be_adjusted_within_cell(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            case = Path(directory)
            data = self.prepare(case)
            payload = json.loads(data.read_text(encoding="utf-8"))
            payload["native_figures"]["representative_width"] = 2.2
            payload["native_figures"]["diagrams"][0]["box_width"] = 1.4
            payload["native_figures"]["diagrams"][0]["gap_width"] = .3
            data.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            result = Document(fill(case, data))
            self.assertEqual(len(result.tables[0].cell(21, 0).tables), 2)


if __name__ == "__main__":
    unittest.main()
