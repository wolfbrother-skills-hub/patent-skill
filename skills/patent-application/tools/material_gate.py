#!/usr/bin/env python
"""检查申请底稿所需交底材料是否齐全。缺则 exit 2，勿空写申请。

用法：
  python tools/material_gate.py --case-dir outputs/{案件}
  python tools/material_gate.py --case-dir outputs/{案件} --type invention
  python tools/material_gate.py --case-dir outputs/{案件} --disclosure 技术交底书-某案.docx
"""
from __future__ import annotations

import argparse
import re
import sys
import zipfile
from pathlib import Path
from typing import Any
from xml.etree import ElementTree

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

from stdio_utf8 import ensure_utf8_stdio

DISCLOSURE_TS = re.compile(r".+_\d{14}\.(md|docx)$", re.I)
DISCLOSURE_TEMPLATE = re.compile(r"技术交底书-.+\.docx$", re.I)
PATENT_TYPE_LINE = re.compile(r"\*{0,2}专利类型\*{0,2}\s*[：:]\s*([^\s*]+)")
EXCLUDE_NAME = re.compile(
    r"readme|skill|修订对话|申请底稿|权利要求|说明书|移交|"
    r"figure_plan|structure_schema|appearance_schema|formula_plan|iteration",
    re.I,
)
TYPE_ALIASES = {
    "发明": "invention",
    "invention": "invention",
    "实用新型": "utility_model",
    "utility_model": "utility_model",
    "外观设计": "design",
    "design": "design",
}


def _looks_like_disclosure(path: Path) -> bool:
    if path.suffix.lower() == ".docx":
        text = _read_docx_text(path)
        if not text:
            return False
        if DISCLOSURE_TEMPLATE.match(path.name):
            case_name = path.stem.removeprefix("技术交底书-")
            return bool(case_name and "【" not in case_name and case_name in text
                        and "【一种……方法／系统】" not in text)
        return bool(DISCLOSURE_TS.match(path.name) or "技术交底书" in text
                    or "交 底 书" in text)
    if path.suffix.lower() != ".md":
        return False
    try:
        head = "\n".join(path.read_text(encoding="utf-8").splitlines()[:120])
    except OSError:
        return False
    return "# 技术交底书" in head or "**专利类型**" in head


def find_disclosure(case: Path, explicit: Path | None) -> Path | None:
    if explicit is not None:
        return explicit if explicit.is_file() and _looks_like_disclosure(explicit) else None
    if not case.is_dir():
        return None
    scored: list[tuple[int, float, Path]] = []
    for path in case.iterdir():
        if not path.is_file() or EXCLUDE_NAME.search(path.name):
            continue
        if path.suffix.lower() not in {".md", ".docx"}:
            continue
        ts = 4 if DISCLOSURE_TEMPLATE.match(path.name) else (2 if DISCLOSURE_TS.match(path.name) else 0)
        looks = 1 if _looks_like_disclosure(path) else 0
        if looks:
            scored.append((ts + looks, path.stat().st_mtime, path))
    if not scored:
        return None
    scored.sort(key=lambda item: (item[0], item[1]), reverse=True)
    return scored[0][2]


def _read_docx_text(path: Path) -> str | None:
    try:
        with zipfile.ZipFile(path) as archive:
            root = ElementTree.fromstring(archive.read("word/document.xml"))
    except (OSError, KeyError, zipfile.BadZipFile, ElementTree.ParseError):
        return None
    ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    return "\n".join(
        "".join(node.text or "" for node in para.iter(ns + "t"))
        for para in root.iter(ns + "p")
    )


def detect_type_from_disclosure(path: Path | None) -> str | None:
    if path is None:
        return None
    if path.suffix.lower() == ".md":
        text = path.read_text(encoding="utf-8")
    elif path.suffix.lower() == ".docx":
        text = _read_docx_text(path)
        if text is None:
            return None
    else:
        return None
    match = PATENT_TYPE_LINE.search(text)
    if not match:
        return None
    raw = match.group(1).strip()
    return TYPE_ALIASES.get(raw, raw)


def check_case(
    case: Path,
    *,
    disclosure: Path | None = None,
    type_hint: str | None = None,
) -> dict[str, Any]:
    missing: list[str] = []
    files: dict[str, str] = {}
    found = find_disclosure(case, disclosure)
    if found is None:
        missing.append("disclosure")
    else:
        files["disclosure"] = str(found)

    detected_type = detect_type_from_disclosure(found)
    patent_type = detected_type or type_hint or ("invention" if found else "")
    if detected_type and type_hint and detected_type != type_hint:
        missing.append("type_mismatch")
    if patent_type and patent_type != "invention":
        missing.append("unsupported_type")
    if type_hint and type_hint != "invention":
        missing.append("unsupported_type")
    missing = list(dict.fromkeys(missing))

    ok = not missing
    return {
        "ok": ok,
        "type": patent_type or "",
        "missing": missing,
        "files": files,
    }


def _kv(result: dict[str, Any]) -> str:
    parts = [
        f"ok={1 if result['ok'] else 0}",
        f"type={result['type'] or '-'}",
        f"missing={','.join(result['missing']) or '-'}",
    ]
    files = result.get("files") or {}
    for key in ("disclosure",):
        if key in files:
            parts.append(f"{key}={files[key]}")
    return " ".join(parts)


def main() -> int:
    ensure_utf8_stdio()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case-dir", required=True, type=Path, help="交底产出目录")
    parser.add_argument("--disclosure", type=Path, default=None, help="指定交底 md/docx")
    parser.add_argument(
        "--type",
        dest="type_hint",
        choices=("invention",),
        default=None,
    )
    args = parser.parse_args()
    case = args.case_dir.expanduser().resolve()
    if not case.is_dir():
        print(f"APPLICATION_GATE: ok=0 type=- missing=case_dir hint=run_disclosure")
        print(f"目录不存在：{case}", file=sys.stderr)
        return 2
    disclosure = args.disclosure.expanduser().resolve() if args.disclosure else None
    if args.disclosure is not None and (disclosure is None or not disclosure.is_file()):
        print("APPLICATION_GATE: ok=0 type=- missing=disclosure hint=run_disclosure")
        print(f"交底文件不存在：{args.disclosure}", file=sys.stderr)
        return 2

    result = check_case(case, disclosure=disclosure, type_hint=args.type_hint)
    print(f"APPLICATION_GATE: {_kv(result)}")
    if result["ok"]:
        print(f"材料齐全，类型={result['type']}。继续申请底稿，勿改写交底目录凑文件。")
        return 0

    print("材料缺失，终止申请底稿。请先用交底技能补齐同一目录后再来。")
    labels = {
        "disclosure": "交底书（案件名_14位时间戳.md）",
        "unsupported_type": "仅支持发明专利",
        "type_mismatch": "--type 与交底书专利类型不一致",
        "case_dir": "交底目录",
    }
    for key in result["missing"]:
        print(f"- 缺失：{labels.get(key, key)}")
    print("hint=run_disclosure → skills/patent-disclosure/SKILL.md")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
