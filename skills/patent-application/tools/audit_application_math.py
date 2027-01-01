#!/usr/bin/env python
"""核对申请文件的数学记号与 Word 原生公式，列出需要人工分类的英文记号。"""

from __future__ import annotations

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile

from stdio_utf8 import ensure_utf8_stdio


STEMS = ("权利要求书", "说明书", "说明书摘要", "说明书附图")
MATH_NS = "{http://schemas.openxmlformats.org/officeDocument/2006/math}"
WORD_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
INLINE_MATH = re.compile(r"\\\(.+?\\\)|(?<!\$)\$(?!\$).+?(?<!\$)\$(?!\$)")
PAREN_MATH = re.compile(r"\\\((.+?)\\\)")
CODE = re.compile(r"`[^`\n]*`")
IMAGE = re.compile(r"!\[[^\]\n]*\]\([^\n)]*\)")
URL = re.compile(r"https?://[^\s)]+")
TOKEN = re.compile(r"(?<![A-Za-z0-9])(?:[A-Za-z][A-Za-z0-9_]*|[α-ω](?:_[A-Za-z0-9]+)?)(?![A-Za-z0-9])")


def _split_errors(line: str) -> list[str]:
    errors: list[str] = []
    for match in PAREN_MATH.finditer(line):
        before = line[max(0, match.start() - 32) : match.start()]
        after = line[match.end() : match.end() + 48]
        if re.match(r"['’]|[+−-]\d|_[A-Za-z{]|\*", after):
            errors.append(f"公式后缀留在外部：{match.group(0)}{after[:10]}")
        if re.match(r"\(\\\(", after):
            errors.append(f"函数参数拆成多个公式：{match.group(0)}{after[:14]}")
        if re.match(r"[=<>≤≥]\\\(", after):
            errors.append(f"比较式拆成多个公式：{match.group(0)}{after[:14]}")
        if re.search(r"[A-Za-z_][A-Za-z0-9_]*\($", before):
            errors.append(f"函数名留在公式外部：{before[-20:]}{match.group(0)}")
    return errors


def _source_report(source: str) -> tuple[int, list[str], dict[str, list[int]]]:
    formulas = 0
    errors: list[str] = []
    candidates: dict[str, list[int]] = defaultdict(list)
    display_end: str | None = None
    in_fence = False
    for number, raw in enumerate(source.splitlines(), 1):
        line = raw.strip()
        if line.startswith(("```", "~~~")):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if display_end:
            if line == display_end:
                display_end = None
            continue
        if line in ("$$", r"\["):
            formulas += 1
            display_end = "$$" if line == "$$" else r"\]"
            continue
        if line.startswith("<!--") and line.endswith("-->"):
            continue
        for error in _split_errors(raw):
            errors.append(f"L{number}: {error}")
        formulas += len(INLINE_MATH.findall(raw))
        # Review candidates, not automatic replacements: quoted JSON keys, API
        # names and paths must never be mechanically rewritten as equations.
        masked = IMAGE.sub(" ", raw)
        masked = URL.sub(" ", masked)
        masked = CODE.sub(" ", masked)
        masked = INLINE_MATH.sub(" ", masked)
        if masked.lstrip().startswith("#"):
            continue
        for match in TOKEN.finditer(masked):
            token = match.group()
            if len(token) == 1 or "_" in token or re.fullmatch(r"[a-z]{1,3}\d*", token) or re.search(r"[a-z][A-Z]", token) or re.match(r"[A-Za-z]+\(", masked[match.start() :]):
                if number not in candidates[token]:
                    candidates[token].append(number)
    if display_end:
        errors.append("块级公式未闭合")
    return formulas, errors, dict(candidates)


def _word_report(path: Path) -> tuple[int, list[str]]:
    with ZipFile(path) as archive:
        root = ElementTree.fromstring(archive.read("word/document.xml"))
    count = len(root.findall(f".//{MATH_NS}oMath"))
    plain = "".join(node.text or "" for node in root.findall(f".//{WORD_NS}t"))
    residue = re.findall(r"\\\(|\\\)|[A-Za-z]+_\{[^}]+\}", plain)
    return count, residue


def audit_dir(directory: Path, *, show_all: bool = False) -> tuple[int, int, int]:
    errors = 0
    total_formulas = 0
    total_candidates = 0
    for stem in STEMS:
        md = directory / f"{stem}.md"
        docx = directory / f"{stem}.docx"
        if not md.is_file() or not docx.is_file():
            print(f"ERROR {stem}: 缺少 Markdown 或 DOCX")
            errors += 1
            continue
        source = md.read_text(encoding="utf-8")
        expected, splits, candidates = _source_report(source)
        try:
            actual, residue = _word_report(docx)
        except (BadZipFile, KeyError, ElementTree.ParseError) as exc:
            print(f"ERROR {stem}: 无法读取 Word 正文 XML：{exc}")
            errors += 1
            continue
        total_formulas += expected
        total_candidates += len(candidates)
        if expected != actual:
            print(f"ERROR {stem}: Markdown 公式 {expected} 处，Word 原生公式 {actual} 处")
            errors += 1
        if residue:
            print(f"ERROR {stem}: Word 普通正文残留公式源记法 {residue[:8]}")
            errors += 1
        for item in splits:
            print(f"ERROR {stem}: {item}")
            errors += 1
        print(f"{stem}: source={expected} omml={actual} review_tokens={len(candidates)}")
        items = sorted(candidates.items(), key=lambda item: item[0].lower())
        limit = len(items) if show_all else 20
        for token, lines in items[:limit]:
            print(f"  REVIEW {token}: L{','.join(map(str, lines[:5]))}")
        if len(items) > limit:
            print(f"  ... 另有 {len(items) - limit} 种；用 --all-candidates 查看")
    print(f"APPLICATION_MATH: ok={int(errors == 0)} errors={errors} formulas={total_formulas} review_tokens={total_candidates}")
    return errors, total_formulas, total_candidates


def main(argv: list[str] | None = None) -> int:
    ensure_utf8_stdio()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir", required=True, type=Path)
    parser.add_argument("--all-candidates", action="store_true")
    args = parser.parse_args(argv)
    directory = args.dir.expanduser().resolve()
    if not directory.is_dir():
        print(f"APPLICATION_MATH: ok=0 reason=missing_dir path={directory}")
        return 1
    errors, _, _ = audit_dir(directory, show_all=args.all_candidates)
    return 0 if errors == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
