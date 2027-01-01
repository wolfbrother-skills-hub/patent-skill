# -*- coding: utf-8 -*-
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1] / "tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from audit_application_math import _source_report, audit_dir
from emit_application_docx import emit_one


class ApplicationMathAuditTests(unittest.TestCase):
    def test_split_suffix_and_function_arguments_are_errors(self) -> None:
        source = (
            "片段序号\\(i\\)，摘要\\(h_i\\)'。\n"
            "谓词Complete(\\(P_s\\),\\(a_now\\))。\n"
            "水位\\(w\\)+1。\n"
        )
        _, errors, _ = _source_report(source)
        self.assertGreaterEqual(len(errors), 3)

    def test_bare_symbols_are_reviewed_without_rewriting_code(self) -> None:
        source = '片段 i 的摘要 hE，输入 JSON 为 {"a":1}，接口 `BuildSnapshot`。\n'
        _, errors, candidates = _source_report(source)
        self.assertFalse(errors)
        self.assertIn("i", candidates)
        self.assertIn("hE", candidates)
        self.assertNotIn("BuildSnapshot", candidates)
        self.assertIn('{"a":1}', source)

    def test_source_formula_must_have_word_math_object(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            for stem in ("权利要求书", "说明书", "说明书摘要", "说明书附图"):
                md = directory / f"{stem}.md"
                md.write_text(f"# {stem}\n\n记 \\(h_i\\)。\n", encoding="utf-8")
                emit_one(md)
            errors, count, _ = audit_dir(directory)
            self.assertEqual(errors, 0)
            self.assertEqual(count, 4)
            md = directory / "说明书.md"
            md.write_text(md.read_text(encoding="utf-8") + "另记 \\(d_i\\)。\n", encoding="utf-8")
            errors, _, _ = audit_dir(directory)
            self.assertGreater(errors, 0)


if __name__ == "__main__":
    unittest.main()
