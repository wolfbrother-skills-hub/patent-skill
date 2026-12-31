# -*- coding: utf-8 -*-
from __future__ import annotations

import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from docx import Document

PKG = Path(__file__).resolve().parents[1]
if str(PKG / "tools") not in sys.path:
    sys.path.insert(0, str(PKG / "tools"))

from material_gate import check_case
from material_gate import find_disclosure


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


class MaterialGateTests(unittest.TestCase):
    def test_template_docx_is_preferred_to_legacy_draft(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            case = Path(td)
            _write(case / "旧案_20260101120000.md", "# 技术交底书\n**专利类型**：发明\n")
            template_docx = case / "技术交底书-一种示例方法.docx"
            doc = Document()
            doc.add_paragraph("技术交底书-一种示例方法")
            doc.save(template_docx)
            self.assertEqual(find_disclosure(case, None), template_docx)
            result = check_case(case)
            self.assertTrue(result["ok"])
            self.assertEqual(result["files"]["disclosure"], str(template_docx))

    def test_corrupt_or_unfilled_docx_is_not_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            case = Path(td)
            path = case / "技术交底书-一种示例方法.docx"
            path.write_bytes(b"not a docx")
            self.assertIn("disclosure", check_case(case)["missing"])
            self.assertIn("disclosure", check_case(case, disclosure=path)["missing"])
            doc = Document()
            doc.add_paragraph("技术交底书-【一种……方法／系统】")
            doc.save(path)
            self.assertIn("disclosure", check_case(case)["missing"])

    def test_empty_dir_missing_disclosure(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            result = check_case(Path(td))
        self.assertFalse(result["ok"])
        self.assertIn("disclosure", result["missing"])

    def test_invention_disclosure_only(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            case = Path(td)
            _write(
                case / "一种示例方法_20260101120000.md",
                "# 技术交底书\n\n**专利类型**：发明\n\n第三章方案。\n",
            )
            result = check_case(case)
        self.assertTrue(result["ok"])
        self.assertEqual(result["type"], "invention")
        self.assertEqual(result["missing"], [])

    def test_utility_disclosure_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            case = Path(td)
            _write(
                case / "一种示例装置_20260101120000.md",
                "# 技术交底书\n\n**专利类型**：实用新型\n",
            )
            result = check_case(case)
        self.assertFalse(result["ok"])
        self.assertEqual(result["type"], "utility_model")
        self.assertIn("unsupported_type", result["missing"])

    def test_design_disclosure_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            case = Path(td)
            _write(
                case / "一种灯具_20260101120000.md",
                "# 技术交底书\n\n**专利类型**：外观设计\n",
            )
            result = check_case(case)
        self.assertFalse(result["ok"])
        self.assertEqual(result["type"], "design")
        self.assertIn("unsupported_type", result["missing"])

    def test_non_invention_docx_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            case = Path(td)
            path = case / "一种示例装置_20260101120000.docx"
            xml = ('<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                   '<w:body><w:p><w:r><w:t>专利类型：实用新型</w:t></w:r></w:p></w:body></w:document>')
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("word/document.xml", xml.encode("utf-8"))
            result = check_case(case, type_hint="invention")
        self.assertFalse(result["ok"])
        self.assertIn("unsupported_type", result["missing"])
        self.assertIn("type_mismatch", result["missing"])

    def test_structure_schema_does_not_change_invention_type(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            case = Path(td)
            _write(
                case / "一种装置_20260101120000.md",
                "# 技术交底书\n\n**专利类型**：发明\n",
            )
            _write(
                case / "structure_schema.yaml",
                "parts:\n  - id: '1'\n    name: 壳体\n",
            )
            result = check_case(case)
        self.assertTrue(result["ok"])
        self.assertEqual(result["type"], "invention")

    def test_type_hint_cannot_override_header(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            case = Path(td)
            _write(
                case / "一种示例方法_20260101120000.md",
                "# 技术交底书\n\n**专利类型**：发明\n",
            )
            result = check_case(case, type_hint="utility_model")
        self.assertFalse(result["ok"])
        self.assertIn("unsupported_type", result["missing"])
        self.assertIn("type_mismatch", result["missing"])


if __name__ == "__main__":
    unittest.main()
