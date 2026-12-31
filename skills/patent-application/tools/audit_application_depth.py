#!/usr/bin/env python
"""Screen application drafts for the short-outline failure seen in practice.

The numeric limits are editorial review triggers, not statutory requirements.
An unusually compact invention may use application_depth_exception.md with a
case-specific explanation; the reviewer still checks disclosure support.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path


def count_chars(text: str) -> int:
    return len(re.sub(r"\s+", "", text))


def audit(root: Path) -> tuple[list[str], list[str], dict[str, int]]:
    claims = (root / "权利要求书.md").read_text(encoding="utf-8")
    spec = (root / "说明书.md").read_text(encoding="utf-8")
    figures = (root / "说明书附图.md").read_text(encoding="utf-8")
    count = len(re.findall(r"(?m)^\s*\d+[.、．]\s*", claims))
    image_count = len(re.findall(r"!\[[^]]*\]\([^)]+\)", figures))
    sections = ("技术领域", "背景技术", "发明内容", "附图说明", "具体实施方式")
    missing = [s for s in sections if not re.search(rf"(?m)^#{{2,4}}\s*{s}\s*$", spec)]
    embodiment = spec.split("具体实施方式", 1)[1] if "具体实施方式" in spec else ""
    stats = {
        "spec_chars": count_chars(spec),
        "embodiment_chars": count_chars(embodiment),
        "claim_count": count,
        "figure_count": image_count,
    }
    errors = []
    length_errors = []
    warnings = []
    if missing:
        errors.append("missing sections: " + ", ".join(missing))
    if stats["spec_chars"] < 12000:
        length_errors.append("specification is below 12000 non-whitespace characters; expand disclosed mechanisms and embodiments")
    if stats["embodiment_chars"] < 7000:
        length_errors.append("detailed embodiments are below 7000 non-whitespace characters")
    if count < 8:
        warnings.append("fewer than 8 claims; check whether supported fallback positions are missing")
    if image_count < 3:
        warnings.append("fewer than 3 figures; check whether state, exception or component views would clarify the invention")
    if not re.search(r"实施例|应用示例", embodiment):
        errors.append("detailed embodiments contain no worked embodiment")
    if not re.search(r"异常|失败|冲突|撤销|超时|重试|恢复", embodiment):
        warnings.append("no explicit exception or recovery discussion detected")
    exception = root / "application_depth_exception.md"
    if exception.is_file() and count_chars(exception.read_text(encoding="utf-8")) >= 300:
        warnings.extend("documented short-case exception: " + e for e in length_errors)
    else:
        errors.extend(length_errors)
    return errors, warnings, stats


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dir", type=Path, required=True)
    args = parser.parse_args()
    try:
        errors, warnings, stats = audit(args.dir)
    except FileNotFoundError as exc:
        print(f"APPLICATION_DEPTH: ok=0 missing={exc.filename}")
        return 2
    print("APPLICATION_DEPTH: ok=" + str(int(not errors)) + " " + " ".join(f"{k}={v}" for k, v in stats.items()))
    for item in errors:
        print("ERROR: " + item)
    for item in warnings:
        print("WARNING: " + item)
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
