from __future__ import annotations

import argparse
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
ORIGPAGE_CALL_RE = re.compile(r"\\origpage(?:\[[^\]]*\])?\{")
TERM_SORTKEY_RE = re.compile(
    r"\\newrad(?:term|base)(?:\[[^\]]*\])?\{[^}]+\}\{[^}]+\}\{[^}]+\}\[([^\]]+)\]"
)
FWDREF_CALL_RE = re.compile(r"\\fwdref\{([^}]*)\}\{")
VALID_FWDREF_KEY_RE = re.compile(
    r"^(?:ch:\d+|app:[A-Z]|sec:(?:\d+|[A-Z])\.\d+"
    r"|subsec:(?:\d+|[A-Z])\.\d+\.\d+"
    r"|(?:fig|tab|eq):(?:\d+|[A-Z])\.\d+[a-z]?)$"
)
BARE_INTERNAL_REF_RE = re.compile(
    r"第\s*(?:\d+(?:\.\d+)*|[一二三四五六七八九十百]+)\s*[章节]"
    r"|(?:图|表)\s*\d+\.\d+"
    r"|(?:公)?式\s*[\(（]\d+\.\d+[\)）]"
)
CROSS_VOL_PREFIX_RE = re.compile(r"第\s*\d+\s*卷")
CHAPTER_INPUT_RE = re.compile(r"\\input\{chapters/ch(\d+)(?:\.tex)?\}")
PENDING_FWDREF_LOG_RE = re.compile(r"radlab-fwdref: pending '([^']+)'")
FWDREF_CHAPTER_NUM_RE = re.compile(r"^(?:ch|sec|subsec|fig|tab|eq):(\d+)(?:$|\.)")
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


def strip_macro_calls(text: str, macro_arities: dict[str, int]) -> str:
    """Replace \\macro{...} calls with spaces while preserving line breaks."""
    out = list(text)
    n = len(text)
    i = 0
    while i < n:
        if text[i] != "\\":
            i += 1
            continue
        matched_name = None
        for name in macro_arities:
            token = f"\\{name}"
            end = i + len(token)
            if text.startswith(token, i) and (end == n or not text[end].isalpha()):
                matched_name = name
                break
        if matched_name is None:
            i += 1
            continue
        j = i + 1 + len(matched_name)
        arity = macro_arities[matched_name]
        ok = True
        for _ in range(arity):
            while j < n and text[j] in " \t\r\n":
                j += 1
            if j >= n or text[j] != "{":
                ok = False
                break
            depth = 0
            while j < n:
                ch = text[j]
                if ch == "\\" and j + 1 < n:
                    j += 2
                    continue
                if ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    if depth == 0:
                        j += 1
                        break
                j += 1
            else:
                ok = False
                break
        if ok:
            for k in range(i, j):
                if out[k] != "\n":
                    out[k] = " "
            i = j
        else:
            i += 1
    return "".join(out)


def strip_comments_doc(text: str) -> str:
    return "\n".join(strip_comment(line) for line in text.splitlines())


def resolve_targets(arg: str) -> list[Path]:
    if arg == "all":
        return sorted(p.parent for p in VOLUMES_DIR.glob("vol*/main.tex"))
    num = re.sub(r"^vol", "", arg).zfill(2)
    return [VOLUMES_DIR / f"vol{num}"]


def check_tex_file(
    tex_path: Path,
    *,
    check_raw_index: bool,
    check_bare_refs: bool = False,
) -> list[str]:
    errors: list[str] = []
    resolved = tex_path.resolve()
    try:
        rel = resolved.relative_to(ROOT)
    except ValueError:
        rel = resolved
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
        for m in FWDREF_CALL_RE.finditer(line):
            key = m.group(1)
            if not VALID_FWDREF_KEY_RE.fullmatch(key):
                errors.append(
                    f"{rel}:{lineno}: invalid \\fwdref key '{key}' "
                    "(expected ch:N, app:A, sec:N.M, subsec:N.M.K, fig:N.M, tab:N.M, or eq:N.M)"
                )

        if FLOAT_BEGIN_RE.search(line):
            in_float = True
        if in_float and ORIGPAGE_CALL_RE.search(line):
            errors.append(
                f"{rel}:{lineno}: \\origpage inside float (must be in outer par mode)"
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

    if check_bare_refs:
        cleaned = strip_macro_calls(
            strip_comments_doc(text),
            {"transnote": 1, "fwdref": 2},
        )
        for lineno, line in enumerate(cleaned.splitlines(), 1):
            for m in BARE_INTERNAL_REF_RE.finditer(line):
                clause_start = max(
                    line.rfind("．", 0, m.start()),
                    line.rfind("；", 0, m.start()),
                    line.rfind(";", 0, m.start()),
                )
                clause_prefix = line[clause_start + 1 : m.start()]
                if CROSS_VOL_PREFIX_RE.search(clause_prefix):
                    continue
                errors.append(
                    f"{rel}:{lineno}: bare internal reference '{m.group(0)}' "
                    r"(use \zcref{...} or \fwdref{...}{...})"
                )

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


def check_volume(vol_dir: Path, *, strict: bool = False) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    infos: list[str] = []
    name = vol_dir.name
    main_tex = vol_dir / "main.tex"
    if not main_tex.exists():
        return [f"{name}: main.tex not found"], infos

    main_clean = strip_comments_doc(main_tex.read_text(encoding="utf-8"))
    built_chapters = {int(m.group(1)) for m in CHAPTER_INPUT_RE.finditer(main_clean)}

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
        marginpar_moved = re.findall(
            r"LaTeX Warning: Marginpar .* moved\.",
            log_text,
        )
        if marginpar_moved:
            errors.append(
                f"{name}: {len(marginpar_moved)} Marginpar moved warning(s) in main.log "
                f"(first: {marginpar_moved[0]})"
            )

        pending_fwdrefs = sorted(set(PENDING_FWDREF_LOG_RE.findall(log_text)))
        future_pending: list[str] = []
        for label in pending_fwdrefs:
            m_ch = FWDREF_CHAPTER_NUM_RE.match(label)
            if m_ch and int(m_ch.group(1)) in built_chapters:
                errors.append(
                    f"{name}: unresolved \\fwdref '{label}' targets already-built chapter {int(m_ch.group(1))}"
                )
            elif strict:
                errors.append(
                    f"{name}: unresolved \\fwdref '{label}' remains under --strict mode"
                )
            else:
                future_pending.append(label)
        if future_pending:
            infos.append(
                f"{name}: {len(future_pending)} pending forward ref(s) -> "
                + ", ".join(future_pending)
            )

    ilg_path = aux_dir / "main.ilg"
    idx_path = aux_dir / "main.idx"
    ind_path = aux_dir / "main.ind"
    idx_count = 0
    if idx_path.exists():
        idx_count = sum(
            1
            for line in idx_path.read_text(encoding="utf-8").splitlines()
            if line.startswith(r"\indexentry")
        )
    if ilg_path.exists():
        ilg_text = ilg_path.read_text(encoding="utf-8", errors="replace")
        if "0 rejected" not in ilg_text or "0 warnings" not in ilg_text:
            errors.append(f"{name}: index warnings or rejections in main.ilg")
        if idx_path.exists():
            m = re.search(r"\((\d+) entries accepted", ilg_text)
            if m and int(m.group(1)) != idx_count:
                errors.append(
                    f"{name}: stale index ({m.group(1)} in main.ilg vs {idx_count} in main.idx)"
                )
    if ind_path.exists():
        groups = re.findall(
            r"^\\item\\textbf\{([^}]+)\}",
            ind_path.read_text(encoding="utf-8"),
            flags=re.MULTILINE,
        )
        if idx_count > 0 and not groups:
            errors.append(
                f"{name}: no index letter groups matched in main.ind "
                r"(expected \item\textbf{A-Z}; check radlab.ist format)"
            )
        seen: set[str] = set()
        for g in groups:
            if not re.fullmatch(r"[A-Z]", g):
                errors.append(f"{name}: non-Pinyin index group '{g}' in main.ind")
            if g in seen:
                errors.append(f"{name}: duplicate index group '{g}' in main.ind")
            seen.add(g)

    for tex_path in sorted(vol_dir.rglob("*.tex")):
        rel_parts = tex_path.relative_to(vol_dir).parts
        check_bare = name != "vol00" and (
            rel_parts[0] in {"chapters", "frontmatter"}
            or (rel_parts[0] == "figures" and tex_path.name.startswith("fig"))
        )
        errors.extend(
            check_tex_file(
                tex_path,
                check_raw_index=True,
                check_bare_refs=check_bare,
            )
        )

    return errors, infos


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate MIT RadLab LaTeX volumes.")
    parser.add_argument("vol", nargs="?", default="all", help="Target volume or 'all'")
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Fail if any pending \\fwdref forward references remain unresolved.",
    )
    args = parser.parse_args()

    targets = resolve_targets(args.vol)
    if not targets:
        print("No volume targets found.", file=sys.stderr)
        return 1

    all_errors = check_source_cleanliness()
    for vol_dir in targets:
        errs, infos = check_volume(vol_dir, strict=args.strict)
        if errs:
            all_errors.extend(errs)
        else:
            print(f"[OK] {vol_dir.name}")
            for info in infos:
                print(f"[INFO] {info}")

    if all_errors:
        for e in all_errors:
            print(f"[FAIL] {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
