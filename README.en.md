# MIT Radiation Laboratory Series

[中文](./README.md) | English

A Chinese translation, full SI-unit conversion, and modern `LuaLaTeX` vector re-typesetting of the 28-volume *MIT Radiation Laboratory Series* (Louis N. Ridenour, Editor-in-Chief, McGraw-Hill, 1947–1953).

## Progress

| Vol. | Title | Status | Highlights |
| :---: | :--- | :---: | :--- |
| 00 | Board of Editors, Series Contents & Foreword | Completed | 5 pp. (`vol00.pdf`) |
| 01 | **Radar System Engineering** (*雷达系统工程*) | **Completed** | 17 chapters, 536 pp.: 300+ pure B&W TikZ vectors, 165 cleaned grayscale photos, 33 SI tables, 573 indexed terms (`vol01.pdf`) |
| 02 | Radar Aids to Navigation (*雷达助航设备*) | Up Next | Planned |

<details>
<summary>Show all 28 planned volumes (1 / 28 completed)</summary>

1. **Radar System Engineering** — 雷达系统工程 *(Completed)*
2. Radar Aids to Navigation — 雷达助航设备
3. Radar Beacons — 雷达信标
4. LORAN: Long Range Navigation — 罗兰远距导航系统
5. Pulse Generators — 脉冲发生器
6. Microwave Magnetrons — 微波磁控管
7. Klystrons and Microwave Triodes — 速调管与微波三极管
8. Principles of Microwave Circuits — 微波电路原理
9. Microwave Transmission Circuits — 微波传输电路
10. Waveguide Handbook — 波导手册
11. Technique of Microwave Measurements — 微波测量技术
12. Microwave Antenna Theory and Design — 微波天线理论与设计
13. Propagation of Short Radio Waves — 短无线电波的传播
14. Microwave Duplexers — 微波双工器
15. Crystal Rectifiers — 晶体整流器
16. Microwave Mixers — 微波混频器
17. Components Handbook — 元器件手册
18. Vacuum Tube Amplifiers — 真空管放大器
19. Waveforms — 波形电路
20. Electronic Time Measurements — 电子时间测量
21. Electronic Instruments — 电子仪器
22. Cathode Ray Tube Displays — 阴极射线管显示器
23. Microwave Receivers — 微波接收机
24. Threshold Signals — 阈信号
25. Theory of Servomechanisms — 伺服机构理论
26. Radar Scanners and Radomes — 雷达扫描器与雷达罩
27. Computing Mechanisms and Linkages — 计算机构与连杆机构
28. Index — 总索引

</details>

## Editorial & Typesetting Standards

- **1:1 Source Fidelity**: Translated page-by-page from the 1947–1953 originals with margin page anchors (`[p. N]` / `[pp. M–N]`) and separate translator notes for verified original errata.
- **Full SI Conversion**: CGS/Gaussian electromagnetic equations are rewritten in rationalized SI; numerical tables, worked examples, data curves, and photographed inch scales are consistently converted to SI (`siunitx`).
- **Crisp B&W Vector Graphics**: Schematics, block diagrams, data plots, and technical line drawings are redrawn in pure black-and-white native `TikZ`; historical scope and hardware photographs are preserved as cleaned single-channel grayscale plates with localized Chinese callouts.
- **Native Academic Typography**: Built with `LuaLaTeX` and `ctexbook` (`yinshui` CJK fonts + `New Computer Modern` + `unicode-math`), featuring full chapter/part/section TOC and PDF bookmarks, `zref-clever` cross-references, and automated `upmendex` Pinyin indexing.

## Building Locally

Prerequisites: `TeX Live` (`LuaLaTeX`, `latexmk`, `upmendex`, and CTeX `yinshui` fonts), `just`, `uv` (Python ≥ 3.13), and `badness` (LaTeX formatter).

```bash
uv sync                 # Install helper script dependencies
just build 01           # Build Volume 01 -> build/vol01.pdf
just build-all          # Build all available volumes -> build/volXX.pdf
just bundle             # Merge into omnibus PDF -> build/mit-radiation-laboratory-series.pdf
just check 01 --strict  # Run format, log, index, and cross-reference checks
```

## Repository Layout

```text
common/    Shared style (radlab.sty), global glossary (terms.tex), foreword & emblem
volumes/   Per-volume LaTeX sources (vol00/, vol01/, ...) and vector/grayscale figures
scripts/   Punctuation normalizer (fmt_tex.py), gate checker (check.py), bundler (bundle.py)
build/     Compiled PDFs and isolated intermediates (gitignored)
```

> Original 1947–1953 reference scans are kept strictly local for verification and are not tracked in this repository.

## License

The Chinese translation, LaTeX sources, and build scripts are released under the [MIT License](./LICENSE).
