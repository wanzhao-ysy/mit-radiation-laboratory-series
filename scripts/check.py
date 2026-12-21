from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMMON_DIR = ROOT / "common"
VOLUMES_DIR = ROOT / "volumes"
BUILD_DIR = ROOT / "build"

COMMENT_RE = re.compile(r"(?<!\\)%.*")
LEGACY_MATH_RE = re.compile(r"\\math(rm|it|bf|sf|tt|bb|cal|scr|frak)\b")
FLOAT_BEGIN_RE = re.compile(r"\\begin\{(figure|table)\*?\}")
FLOAT_END_RE = re.compile(r"\\end\{(figure|table)\*?\}")
TERM_SORTKEY_RE = re.compile(
    r"\\newrad(?:term|base)(?:\[[^\]]*\])?\{[^}]+\}\{[^}]+\}\{[^}]+\}\[([^\]]+)\]"
)
FORBIDDEN_SOURCE_EXTS = {
    ".aux",
    ".bbl",
    ".blg",
    ".fdb_latexmk",
    ".fls",
    ".glg",
    ".glo",
    ".gls",
    ".idx",
    ".ilg",
    ".ind",
    ".lof",
    ".log",
    ".lot",
    ".out",
    ".toc",
}


def strip_comment(line: str) -> str:
    return COMMENT_RE.sub("", line)


def resolve_targets(arg: str) -> list[Path]:
    if arg == "all":
        return sorted(p.parent for p in VOLUMES_DIR.glob("vol*/main.tex"))
    num = re.sub(r"^vol", "", arg).zfill(2)
    return [VOLUMES_DIR / f"vol{num}"]


def check_tex_file(tex_path: Path, *, check_raw_index: bool) -> list[str]:
    errors: list[str] = []
    rel = tex_path.relative_to(ROOT)
    text = tex_path.read_text(encoding="utf-8")
    in_float = False

    for lineno, raw_line in enumerate(text.splitlines(), 1):
        line = strip_comment(raw_line)
        if "。" in line:
            errors.append(f"{rel}:{lineno}: found hollow period '。' (use '．')")
        if LEGACY_MATH_RE.search(line):
            errors.append(
                f"{rel}:{lineno}: legacy \\math** command found (use \\sym** from unicode-math)"
            )
        if check_raw_index and r"\index{" in line:
            errors.append(
                f"{rel}:{lineno}: raw \\index{{...}} found (use \\gls / registered term)"
            )

        if FLOAT_BEGIN_RE.search(line):
            in_float = True
        if in_float and r"\origpage{" in line:
            errors.append(
                f"{rel}:{lineno}: \\origpage{{...}} inside float (must be in outer par mode)"
            )
        if r"\caption" in line:
            if r"\gls{" in line:
                errors.append(
                    f"{rel}:{lineno}: \\gls{{...}} inside \\caption (use \\glstext{{...}})"
                )
            if r"\footnote{" in line or r"\transnote{" in line:
                errors.append(
                    f"{rel}:{lineno}: footnote inside \\caption (place table/figure notes outside)"
                )
        if FLOAT_END_RE.search(line):
            in_float = False

    return errors


def check_source_cleanliness() -> list[str]:
    errors: list[str] = []
    for base in (COMMON_DIR, VOLUMES_DIR):
        for p in sorted(base.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(ROOT)
            if p.name == ".latexmkrc" or p.name.endswith(".synctex.gz"):
                errors.append(f"{rel}: stray build file in source directory")
            elif p.suffix in FORBIDDEN_SOURCE_EXTS:
                errors.append(
                    f"{rel}: stray intermediate '{p.suffix}' in source directory"
                )
            elif p.suffix.lower() == ".pdf" and p.parent.name != "figures":
                errors.append(
                    f"{rel}: compiled PDF in source directory (must live in build/)"
                )

    for p in sorted(COMMON_DIR.rglob("*.tex")) + sorted(COMMON_DIR.rglob("*.sty")):
        check_idx = p.suffix == ".tex"
        errors.extend(check_tex_file(p, check_raw_index=check_idx))

    terms_path = COMMON_DIR / "terms.tex"
    if terms_path.exists():
        for lineno, raw_line in enumerate(
            terms_path.read_text(encoding="utf-8").splitlines(), 1
        ):
            line = strip_comment(raw_line)
            for m in TERM_SORTKEY_RE.finditer(line):
                key = m.group(1)
                if re.search(r"[A-Za-z]", key):
                    errors.append(
                        f"common/terms.tex:{lineno}: sort key '[{key}]' contains Latin letters "
                        "(use pure homophone Chinese characters)"
                    )
    return errors


def check_volume(vol_dir: Path) -> list[str]:
    errors: list[str] = []
    name = vol_dir.name
    if not (vol_dir / "main.tex").exists():
        return [f"{name}: main.tex not found"]

    pdf_path = BUILD_DIR / f"{name}.pdf"
    aux_dir = BUILD_DIR / "tmp" / name
    if not pdf_path.exists():
        errors.append(f"{name}: build/{name}.pdf not found (run `just build {name}`)")

    log_path = aux_dir / "main.log"
    if log_path.exists():
        log_text = log_path.read_text(encoding="utf-8", errors="replace")
        if "! LaTeX Error:" in log_text or "LaTeX Error:" in log_text:
            errors.append(f"{name}: LaTeX Error found in main.log")
        if (
            "There were undefined references" in log_text
            or "There were multiply-defined labels" in log_text
        ):
            errors.append(
                f"{name}: undefined or multiply-defined references in main.log"
            )
        if "Rerun to get cross-references right" in log_text:
            errors.append(f"{name}: unconverged cross-references in main.log")
        overfull = re.findall(r"Overfull \\[hv]box .*", log_text)
        if overfull:
            errors.append(
                f"{name}: {len(overfull)} Overfull box(es) in main.log (first: {overfull[0]})"
            )

    ilg_path = aux_dir / "main.ilg"
    idx_path = aux_dir / "main.idx"
    ind_path = aux_dir / "main.ind"
    if ilg_path.exists():
        ilg_text = ilg_path.read_text(encoding="utf-8", errors="replace")
        if "0 rejected" not in ilg_text or "0 warnings" not in ilg_text:
            errors.append(f"{name}: index warnings or rejections in main.ilg")
        if idx_path.exists():
            idx_count = sum(
                1
                for line in idx_path.read_text(encoding="utf-8").splitlines()
                if line.startswith(r"\indexentry")
            )
            m = re.search(r"\((\d+) entries accepted", ilg_text)
            if m and int(m.group(1)) != idx_count:
                errors.append(
                    f"{name}: stale index ({m.group(1)} in main.ilg vs {idx_count} in main.idx)"
                )
    if ind_path.exists():
        groups = re.findall(
            r"\\lettergroup\{([^}]+)\}", ind_path.read_text(encoding="utf-8")
        )
        seen: set[str] = set()
        for g in groups:
            if not re.fullmatch(r"[A-Z]", g):
                errors.append(f"{name}: non-Pinyin index group '{g}' in main.ind")
            if g in seen:
                errors.append(f"{name}: duplicate index group '{g}' in main.ind")
            seen.add(g)

    for tex_path in sorted(vol_dir.rglob("*.tex")):
        errors.extend(check_tex_file(tex_path, check_raw_index=True))

    return errors


def main() -> int:
    arg = sys.argv[1] if len(sys.argv) > 1 else "all"
    targets = resolve_targets(arg)
    if not targets:
        print("No volume targets found.", file=sys.stderr)
        return 1

    all_errors = check_source_cleanliness()
    for vol_dir in targets:
        errs = check_volume(vol_dir)
        if errs:
            all_errors.extend(errs)
        else:
            print(f"[OK] {vol_dir.name}")

    if all_errors:
        for e in all_errors:
            print(f"[FAIL] {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
