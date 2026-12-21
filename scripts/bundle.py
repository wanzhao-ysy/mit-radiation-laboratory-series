from __future__ import annotations

import re
import sys
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parent.parent
BUILD_DIR = ROOT / "build"
OUT_PDF = BUILD_DIR / "mit-radiation-laboratory-series.pdf"


def volume_label(stem: str, doc: pymupdf.Document) -> str:
    m = re.fullmatch(r"vol(\d{2})", stem)
    num = int(m.group(1)) if m else -1
    title = (doc.metadata or {}).get("title", "").strip()
    if num == 0:
        return title or "丛书编委会、总目与总序"
    if num > 0 and title:
        return f"第 {num} 卷  {title}"
    return title or stem


def main() -> int:
    pdfs = sorted(BUILD_DIR.glob("vol[0-9][0-9].pdf"))
    if not pdfs:
        print(
            "No compiled volume PDFs found under build/volXX.pdf.",
            file=sys.stderr,
        )
        return 1

    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    merged = pymupdf.open()
    combined_toc: list[list[object]] = []

    for pdf_path in pdfs:
        start_page = merged.page_count
        with pymupdf.open(pdf_path) as doc:
            label = volume_label(pdf_path.stem, doc)
            sub_toc = doc.get_toc(simple=True)
            merged.insert_pdf(doc, links=True)

        combined_toc.append([1, label, start_page + 1])
        for lvl, item_title, page_no in sub_toc:
            combined_toc.append([lvl + 1, item_title, start_page + max(1, page_no)])

    merged.set_toc(combined_toc)
    merged.set_metadata(
        {
            "title": "麻省理工学院辐射实验室丛书（合集）",
            "author": "路易斯·里德努尔（Louis N. Ridenour）总主编",
        }
    )
    merged.save(OUT_PDF, garbage=3, deflate=True)
    total_pages = merged.page_count
    merged.close()
    print(f"Bundled {len(pdfs)} volume PDF(s) -> {OUT_PDF} ({total_pages} pages)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
