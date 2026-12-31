"""Extract disclosure content and embedded figures for application drafting.

This creates UTF-8 working material. It never changes the original DOCX.
"""

from __future__ import annotations

import argparse
from pathlib import Path

from docx import Document
from docx.oxml.ns import qn


TEMPLATE_FIELDS = (
    ("发明名称", 0, 4, 3),
    ("中文关键词", 0, 5, 3),
    ("英文关键词", 0, 6, 3),
    ("相关论文", 0, 7, 3),
    ("相关专利", 0, 8, 3),
    ("相关开源技术", 0, 9, 3),
    ("摘要", 0, 11, 1),
    ("技术领域", 0, 13, 0),
    ("背景技术", 0, 15, 0),
    ("技术问题与有益效果", 0, 17, 2),
    ("实施方式", 0, 18, 2),
    ("替代方案", 0, 19, 2),
    ("附图说明", 0, 21, 0),
    ("着重保护的技术创新点", 1, 1, 0),
)


def extract(source: Path, output_dir: Path) -> Path:
    doc = Document(source)
    output_dir.mkdir(parents=True, exist_ok=True)
    lines = ["# 交底书内容提取", "", f"来源：{source.resolve()}", ""]
    is_template = (len(doc.tables) >= 2 and len(doc.tables[0].rows) >= 22
                   and len(doc.tables[1].rows) >= 2)
    if is_template:
        for title, ti, ri, ci in TEMPLATE_FIELDS:
            lines.extend((f"## {title}", "", doc.tables[ti].cell(ri, ci).text.strip(), ""))
    else:
        lines.extend(("## 正文", ""))
        lines.extend(paragraph.text for paragraph in doc.paragraphs if paragraph.text.strip())
        for index, table in enumerate(doc.tables, start=1):
            lines.extend(("", f"## 表格 {index}", ""))
            for row in table.rows:
                seen = set()
                values = []
                for cell in row.cells:
                    if cell._tc not in seen:
                        values.append(cell.text.strip())
                        seen.add(cell._tc)
                lines.append(" | ".join(values))

    lines.extend(("", "## 嵌入附图", ""))
    if is_template:
        native = [("摘要代表图", table) for table in doc.tables[0].cell(11, 3).tables]
        native.extend((f"附图{index}", table)
                      for index, table in enumerate(doc.tables[0].cell(21, 0).tables, start=1))
        for title, table in native:
            lines.extend((f"### {title}（Word 原生线框图）", ""))
            for row in table.rows:
                values = [cell.text.strip() for cell in row.cells]
                if any(values):
                    lines.append(" | ".join(values))
            lines.append("")
    figures = output_dir / "附图"
    for number, shape in enumerate(doc.inline_shapes, start=1):
        blip = shape._inline.xpath(".//a:blip")
        if not blip:
            continue
        rid = blip[0].get(qn("r:embed"))
        part = doc.part.related_parts.get(rid)
        if part is None:
            continue
        figures.mkdir(exist_ok=True)
        suffix = Path(str(part.partname)).suffix or ".png"
        image = figures / f"附图{number}{suffix}"
        image.write_bytes(part.blob)
        lines.append(f"![嵌入附图{number}](附图/{image.name})")
    target = output_dir / "交底书内容提取.md"
    target.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract DOCX disclosure for application drafting")
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    print(extract(args.input, args.output_dir))


if __name__ == "__main__":
    main()
