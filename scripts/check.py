from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VOLUMES_DIR = ROOT / "volumes"
BUILD_DIR = ROOT / "build"


def resolve_targets(arg: str) -> list[Path]:
    if arg == "all":
        return sorted(p.parent for p in VOLUMES_DIR.glob("vol*/main.tex"))
    num = re.sub(r"^vol", "", arg).zfill(2)
    target = VOLUMES_DIR / f"vol{num}"
    return [target]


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

    ilg_path = aux_dir / "main.ilg"
    idx_path = aux_dir / "main.idx"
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

    for tex_path in sorted(vol_dir.rglob("*.tex")):
        rel = tex_path.relative_to(ROOT)
        text = tex_path.read_text(encoding="utf-8")
        for lineno, line in enumerate(text.splitlines(), 1):
            stripped = line.split("%", 1)[0]
            if "。" in stripped:
                errors.append(f"{rel}:{lineno}: found hollow period '。' (use '．')")
            if re.search(r"\\math(rm|it|bf|sf|tt|bb|cal|scr|frak)\b", stripped):
                errors.append(
                    f"{rel}:{lineno}: legacy \\math** command found (use \\sym** from unicode-math)"
                )
            if tex_path.parent.name == "chapters" and r"\index{" in stripped:
                errors.append(
                    f"{rel}:{lineno}: raw \\index{{...}} in chapter (use \\gls / registered term)"
                )
    return errors


def main() -> int:
    arg = sys.argv[1] if len(sys.argv) > 1 else "all"
    targets = resolve_targets(arg)
    if not targets:
        print("No volume targets found.", file=sys.stderr)
        return 1

    all_errors: list[str] = []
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
