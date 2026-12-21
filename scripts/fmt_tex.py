from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main() -> int:
    targets = [
        *sorted((ROOT / "common").rglob("*.tex")),
        *sorted((ROOT / "common").rglob("*.sty")),
        *sorted((ROOT / "volumes").rglob("*.tex")),
    ]
    changed = 0
    for path in targets:
        text = path.read_text(encoding="utf-8")
        if "。" in text:
            path.write_text(text.replace("。", "．"), encoding="utf-8")
            changed += 1
    if changed:
        print(f"Normalized '。' -> '．' in {changed} file(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
