"""Application drafting can consume the new disclosure template DOCX."""

from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest

APP = Path(__file__).resolve().parents[1]
ROOT = APP.parents[1]
sys.path.insert(0, str(APP / "tools"))
sys.path.insert(0, str(ROOT / "skills" / "patent-disclosure" / "tools"))

from extract_disclosure_docx import extract  # noqa: E402
from fill_disclosure_template import TEMPLATE, fill  # noqa: E402
from material_gate import check_case  # noqa: E402


PNG = bytes.fromhex(
    "89504e470d0a1a0a0000000d49484452000000010000000108060000001f15c489"
    "0000000b49444154789c636000020000050001a5f645400000000049454e44ae426082"
)


class ExtractDisclosureTests(unittest.TestCase):
    def test_filled_template_text_and_images_are_available(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            case = Path(directory)
            (case / "图1.png").write_bytes(PNG)
            data = json.loads((TEMPLATE.parent / "disclosure_fields.example.json").read_text(encoding="utf-8"))
            data["representative_image"] = "图1.png"
            data["figure_images"][0]["path"] = "图1.png"
            payload = case / "fields.json"
            payload.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            disclosure = fill(case, payload)
            self.assertEqual(check_case(case)["files"]["disclosure"], str(disclosure))
            output = extract(disclosure, case / "application-working")
            text = output.read_text(encoding="utf-8")
            self.assertIn("## 发明名称\n\n一种示例技术方法及系统", text)
            self.assertIn("## 实施方式", text)
            self.assertIn("## 着重保护的技术创新点", text)
            self.assertIn("![嵌入附图1]", text)
            self.assertEqual(len(list((output.parent / "附图").iterdir())), 2)


if __name__ == "__main__":
    unittest.main()
