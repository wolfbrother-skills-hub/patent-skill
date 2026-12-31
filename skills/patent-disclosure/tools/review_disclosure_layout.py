"""Open a disclosure in Word and render every page for visual layout review.

Requires desktop Word and PyMuPDF on Windows. It does not modify the DOCX.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def render(source: Path, output_dir: Path, *, scale: float = 1.5) -> Path:
    import pymupdf
    import win32com.client

    source = source.resolve()
    if not source.is_file() or source.suffix.lower() != ".docx":
        raise FileNotFoundError(source)
    if scale <= 0:
        raise ValueError("scale must be positive")
    output_dir.mkdir(parents=True, exist_ok=True)
    pdf = output_dir / (source.stem + ".pdf")
    word = win32com.client.DispatchEx("Word.Application")
    word.Visible = False
    document = None
    try:
        document = word.Documents.Open(str(source), ReadOnly=True)
        document.ExportAsFixedFormat(str(pdf), 17)
    finally:
        if document is not None:
            document.Close(False)
        word.Quit()

    pages = []
    with pymupdf.open(pdf) as rendered:
        for index, page in enumerate(rendered, start=1):
            screenshot = output_dir / f"page-{index:02d}.png"
            page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), alpha=False).save(screenshot)
            pages.append({
                "page": index,
                "screenshot": screenshot.name,
                "has_raster_image": bool(page.get_images(full=True)),
            })
    manifest = output_dir / "layout-review.json"
    manifest.write_text(json.dumps({"source": str(source), "pdf": pdf.name, "pages": pages},
                                   ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Export Word disclosure to PDF and page screenshots")
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--scale", type=float, default=1.5)
    args = parser.parse_args()
    print(render(args.input, args.output_dir, scale=args.scale))


if __name__ == "__main__":
    main()
