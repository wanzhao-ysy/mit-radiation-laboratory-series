from __future__ import annotations

import re
import sys
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parent.parent
BUILD_DIR = ROOT / "build"
OUT_PDF = BUILD_DIR / "mit-radiation-laboratory-series.pdf"


LINK_STYLE_KEYS = ("BS", "C", "H", "Border")
XREF_REF_RE = re.compile(r"(\d+)\s+0\s+R")


def last_annot_xref(doc: pymupdf.Document, page_xref: int) -> int | None:
    kind, val = doc.xref_get_key(page_xref, "Annots")
    if kind == "xref":
        m = XREF_REF_RE.search(val)
        if not m:
            return None
        val = doc.xref_object(int(m.group(1)))
    elif kind != "array":
        return None
    refs = XREF_REF_RE.findall(val)
    return int(refs[-1]) if refs else None


def resolve_topdown_point(
    doc: pymupdf.Document,
    target_page: int,
    kind: int,
    pt: pymupdf.Point | None,
) -> pymupdf.Point:
    if pt is None:
        return pymupdf.Point(0, 0)
    page = doc[target_page]
    if kind == pymupdf.LINK_NAMED:
        return pymupdf.Point(pt.x, page.mediabox.height - pt.y)
    return pt * page.derotation_matrix if page.rotation else pt


def copy_volume_links(
    src_doc: pymupdf.Document,
    merged: pymupdf.Document,
    start_page: int,
) -> int:
    copied = 0
    for page_idx in range(src_doc.page_count):
        src_page = src_doc[page_idx]
        src_links = src_page.get_links()
        if not src_links:
            continue
        dst_page = merged[start_page + page_idx]
        for link in src_links:
            kind = link.get("kind")
            from_rect = (
                link["from"] * src_page.derotation_matrix
                if src_page.rotation
                else link["from"]
            )
            new_link: dict[str, object] | None = None
            if kind in (pymupdf.LINK_NAMED, pymupdf.LINK_GOTO):
                tgt = link.get("page", -1)
                if not isinstance(tgt, int) or not (0 <= tgt < src_doc.page_count):
                    continue
                to_pt = resolve_topdown_point(src_doc, tgt, kind, link.get("to"))
                new_link = {
                    "kind": pymupdf.LINK_GOTO,
                    "from": from_rect,
                    "page": start_page + tgt,
                    "to": to_pt,
                    "zoom": link.get("zoom", 0.0),
                }
            elif kind == pymupdf.LINK_URI and link.get("uri"):
                new_link = {
                    "kind": pymupdf.LINK_URI,
                    "from": from_rect,
                    "uri": link["uri"],
                }

            if new_link is None:
                continue

            dst_page.insert_link(new_link)
            copied += 1

            src_xref = link.get("xref")
            dst_xref = last_annot_xref(merged, dst_page.xref)
            if isinstance(src_xref, int) and src_xref > 0 and dst_xref is not None:
                for key in LINK_STYLE_KEYS:
                    s_kind, s_val = src_doc.xref_get_key(src_xref, key)
                    if s_kind != "null":
                        merged.xref_set_key(dst_xref, key, s_val)
    return copied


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
    total_links = 0

    for pdf_path in pdfs:
        start_page = merged.page_count
        with pymupdf.open(pdf_path) as doc:
            label = volume_label(pdf_path.stem, doc)
            sub_toc = doc.get_toc(simple=False)
            merged.insert_pdf(doc, links=False)
            total_links += copy_volume_links(doc, merged, start_page)

            combined_toc.append([1, label, start_page + 1])
            for lvl, item_title, page_no, dest in sub_toc:
                target_p = start_page + max(1, page_no)
                if (
                    isinstance(dest, dict)
                    and dest.get("kind") in (pymupdf.LINK_NAMED, pymupdf.LINK_GOTO)
                    and isinstance(dest.get("page"), int)
                    and 0 <= dest["page"] < doc.page_count
                ):
                    to_pt = resolve_topdown_point(
                        doc,
                        dest["page"],
                        dest["kind"],
                        dest.get("to"),
                    )
                    combined_toc.append(
                        [
                            lvl + 1,
                            item_title,
                            target_p,
                            {
                                "kind": pymupdf.LINK_GOTO,
                                "page": target_p - 1,
                                "to": to_pt,
                                "zoom": 0.0,
                            },
                        ]
                    )
                else:
                    combined_toc.append([lvl + 1, item_title, target_p])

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
    print(
        f"Bundled {len(pdfs)} volume PDF(s) -> {OUT_PDF} "
        f"({total_pages} pages, {total_links} links preserved)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
