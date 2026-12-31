# -*- coding: utf-8 -*-
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from docx import Document
from PIL import Image

PKG = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PKG / "tools"))

from emit_application_docx import emit_one
from audit_application_depth import audit
from audit_application_format import check as check_format
from audit_application_pages import check_abstract_structure, check_counts, word_page_counts


class TemplateFidelityTests(unittest.TestCase):
    def test_templates_contain_no_original_case_text_or_media(self):
        for template in (PKG / "templates").glob("*/*.docx"):
            with self.subTest(template=template.name):
                doc = Document(template)
                text = " ".join(p.text for p in doc.paragraphs)
                self.assertIn("{{", text)
                self.assertNotIn("智能体互联网节点能力测试方法", text)
                self.assertNotIn("智能体的注册方法", text)
                with ZipFile(template) as package:
                    self.assertFalse(any(name.startswith("word/media/") for name in package.namelist()))
                    self.assertFalse(any(name.startswith("word/embeddings/") for name in package.namelist()))
                expected_header = {
                    "权利要求书.docx": "权  利  要  求  书",
                    "说明书.docx": "说   明   书",
                    "说明书摘要.docx": "说  明  书  摘  要",
                    "说明书附图.docx": "说  明  书  附  图",
                }[template.name]
                self.assertEqual(doc.sections[0].header.paragraphs[0].text, expected_header)
                self.assertNotIn("P2610267", doc.sections[0].footer.paragraphs[0].text)
                self.assertNotIn("P2610268", doc.sections[0].footer.paragraphs[0].text)

    @unittest.skipUnless(sys.platform == "win32", "Microsoft Word is required")
    def test_all_templates_open_in_word(self):
        try:
            import win32com.client
        except ImportError:
            self.skipTest("pywin32 is unavailable")
        word = win32com.client.DispatchEx("Word.Application")
        word.Visible = False
        word.DisplayAlerts = 0
        try:
            for template in (PKG / "templates").glob("*/*.docx"):
                with self.subTest(template=str(template)):
                    document = word.Documents.Open(str(template), ReadOnly=True, AddToRecentFiles=False)
                    document.Close(SaveChanges=False)
        finally:
            word.Quit()

    def test_emitter_preserves_selected_page_and_paragraph_format(self):
        profile = "caict-20261218-kaiti"
        source = PKG / "templates" / profile
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "说明书.md").write_text(
                "# 说明书\n\n## 一种示例方法\n\n### 技术领域\n\n本发明涉及示例技术。\n",
                encoding="utf-8",
            )
            (root / "说明书附图.md").write_text(
                "# 说明书附图\n\n![示意图](图1.png)\n\n图1 示例流程图\n",
                encoding="utf-8",
            )
            Image.new("RGB", (800, 600), "white").save(root / "图1.png")
            emit_one(root / "说明书.md")
            emit_one(root / "说明书附图.md")
            template = Document(source / "说明书.docx")
            output = Document(root / "说明书.docx")
            self.assertEqual(output.sections[0].page_width, template.sections[0].page_width)
            self.assertEqual(output.sections[0].left_margin, template.sections[0].left_margin)
            self.assertEqual(output.paragraphs[0].alignment, template.paragraphs[0].alignment)
            self.assertEqual(output.paragraphs[0].runs[0].font.size, template.paragraphs[0].runs[0].font.size)
            self.assertEqual(output.paragraphs[0].runs[0].font.name, template.paragraphs[0].runs[0].font.name)
            self.assertEqual(output.paragraphs[1].runs[0].font.bold, template.paragraphs[1].runs[0].font.bold)
            self.assertEqual(output.paragraphs[2].runs[0].font.size, template.paragraphs[2].runs[0].font.size)
            drawing = Document(root / "说明书附图.docx")
            self.assertEqual(len(drawing.inline_shapes), 1)
            self.assertEqual(drawing.paragraphs[1].text, "图1")
            self.assertEqual(drawing.paragraphs[1].alignment, Document(source / "说明书附图.docx").paragraphs[1].alignment)

    def test_four_files_pass_format_audit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for stem, text in {
                "权利要求书": "# 权利要求书\n\n1. 一种示例方法，其特征在于，包括：\n步骤一，接收输入。\n",
                "说明书": "# 说明书\n\n## 一种示例方法\n\n### 技术领域\n\n本发明涉及示例技术。\n",
                "说明书摘要": "# 说明书摘要\n\n本发明提供一种示例方法。\n\n摘要附图指定图1。\n",
                "说明书附图": "# 说明书附图\n\n![示意图](图1.png)\n\n图1 示例流程图\n",
            }.items():
                (root / f"{stem}.md").write_text(text, encoding="utf-8")
            Image.new("RGB", (800, 600), "white").save(root / "图1.png")
            for stem in ("权利要求书", "说明书", "说明书摘要", "说明书附图"):
                emit_one(root / f"{stem}.md")
            errors, metrics = check_format(root)
            self.assertEqual(errors, [])
            self.assertEqual(len(metrics), 4)
            self.assertEqual(check_abstract_structure(root / "说明书摘要.docx"), [])

    def test_application_page_limits(self):
        expected = {"说明书摘要": 2, "权利要求书": 4, "说明书": 27, "说明书附图": 5}
        self.assertEqual(check_counts(expected), [])
        expected["说明书"] = 24
        self.assertTrue(any("说明书: 24 pages" in item for item in check_counts(expected)))

    def test_abstract_requires_the_designated_numbered_figure(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "说明书摘要.md").write_text(
                "# 说明书摘要\n\n本发明提供一种方法。\n\n摘要附图指定图2。\n",
                encoding="utf-8",
            )
            (root / "figures").mkdir()
            Image.new("RGB", (800, 600), "white").save(root / "figures" / "摘要附图.png")
            with self.assertRaises(FileNotFoundError):
                emit_one(root / "说明书摘要.md")
            self.assertFalse((root / "说明书摘要.docx").exists())

    @unittest.skipUnless(sys.platform == "win32", "Microsoft Word page layout requires Windows")
    def test_abstract_renders_text_and_figure_on_two_pages(self):
        try:
            import win32com.client
        except ImportError:
            self.skipTest("pywin32 is unavailable")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "说明书摘要.md").write_text(
                "# 说明书摘要\n\n本发明提供一种智能体状态更新方法。\n\n摘要附图指定图1。\n",
                encoding="utf-8",
            )
            (root / "figures").mkdir()
            Image.new("RGB", (800, 600), "white").save(root / "figures" / "图1.png")
            Image.new("RGB", (800, 600), "black").save(root / "figures" / "摘要附图.png")
            output = emit_one(root / "说明书摘要.md")
            for stem, text in {
                "权利要求书": "1. 一种方法，其特征在于接收请求。\n",
                "说明书": "# 说明书\n\n## 一种方法\n\n### 技术领域\n\n本发明涉及数据处理。\n",
                "说明书附图": "# 说明书附图\n\n![图1](figures/图1.png)\n\n图1 示例图\n",
            }.items():
                (root / f"{stem}.md").write_text(text, encoding="utf-8")
                emit_one(root / f"{stem}.md")
            with ZipFile(output) as package:
                self.assertEqual(package.read("word/media/image1.png"), (root / "figures" / "图1.png").read_bytes())
            counts, placement = word_page_counts(root)
            self.assertEqual(counts["说明书摘要"], 2)
            self.assertEqual(placement, {"text": 1, "marker": 2, "figure": 2})

    def test_short_outline_triggers_depth_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "权利要求书.md").write_text("1. 一种方法。\n", encoding="utf-8")
            (root / "说明书.md").write_text(
                "# 说明书\n### 技术领域\n甲\n### 背景技术\n乙\n### 发明内容\n丙\n### 附图说明\n丁\n### 具体实施方式\n实施例一，失败后恢复。\n",
                encoding="utf-8",
            )
            (root / "说明书附图.md").write_text("![图1](图1.png)\n", encoding="utf-8")
            errors, warnings, stats = audit(root)
            self.assertTrue(any("below 12000" in x for x in errors))
            self.assertEqual(stats["claim_count"], 1)

    def test_short_case_exception_cannot_hide_missing_sections(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "权利要求书.md").write_text("1. 一种方法。\n", encoding="utf-8")
            (root / "说明书.md").write_text("# 说明书\n\n只有概述。\n", encoding="utf-8")
            (root / "说明书附图.md").write_text("![图1](图1.png)\n", encoding="utf-8")
            (root / "application_depth_exception.md").write_text("本案的短案说明。" * 60, encoding="utf-8")
            errors, _, _ = audit(root)
            self.assertTrue(any("missing sections" in x for x in errors))

    def test_colored_figure_does_not_leave_template_placeholder(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            md = root / "说明书附图.md"
            md.write_text("# 说明书附图\n\n![图1](图1.png)\n\n图1 示例图\n", encoding="utf-8")
            Image.new("RGB", (80, 60), "red").save(root / "图1.png")
            with self.assertRaises(ValueError):
                emit_one(md)
            self.assertFalse((root / "说明书附图.docx").exists())

    def test_table_inherits_body_font_and_has_black_borders(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            md = root / "说明书.md"
            md.write_text(
                "# 说明书\n\n## 一种方法\n\n### 具体实施方式\n\n表1 参数\n\n| 字段 | 含义 |\n| --- | --- |\n| 修订 | 当前版本 |\n",
                encoding="utf-8",
            )
            doc = Document(emit_one(md))
            self.assertEqual(len(doc.tables), 1)
            self.assertEqual(doc.tables[0].cell(1, 1).text, "当前版本")
            self.assertEqual(doc.tables[0].cell(1, 1).paragraphs[0].runs[0].font.name, "楷体")
            self.assertIn('w:color="000000"', doc.tables[0]._tbl.xml)


if __name__ == "__main__":
    unittest.main()
