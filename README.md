# 麻省理工学院辐射实验室丛书

中文 | [English](./README.en.md)

《麻省理工学院辐射实验室丛书》（*MIT Radiation Laboratory Series*，共 28 卷，Louis N. Ridenour 总主编，McGraw-Hill，1947–1953）的中文全文译校、国际单位制（SI）改写与 `LuaLaTeX` 矢量重排项目．

## 当前进度

| 卷次 | 书名 | 状态 | 交付概况 |
| :---: | :--- | :---: | :--- |
| 第零册 | 丛书编委会、总目与总序 | 已完成 | 5 页（`vol00.pdf`） |
| 第 1 卷 | **雷达系统工程**（*Radar System Engineering*） | **已完成** | 全 17 章 536 页：300+ 幅纯黑白矢量重绘、165 张精修历史照、33 张 SI 数表、573 条拼音索引（`vol01.pdf`） |
| 第 2 卷 | 雷达助航设备（*Radar Aids to Navigation*） | 下一目标 | 筹备中 |

<details>
<summary>展开查看全套 28 卷规划目录（1 / 28 已完成）</summary>

1. **雷达系统工程** — *Radar System Engineering*（已完成）
2. 雷达助航设备 — *Radar Aids to Navigation*
3. 雷达信标 — *Radar Beacons*
4. 罗兰远距导航系统 — *LORAN: Long Range Navigation*
5. 脉冲发生器 — *Pulse Generators*
6. 微波磁控管 — *Microwave Magnetrons*
7. 速调管与微波三极管 — *Klystrons and Microwave Triodes*
8. 微波电路原理 — *Principles of Microwave Circuits*
9. 微波传输电路 — *Microwave Transmission Circuits*
10. 波导手册 — *Waveguide Handbook*
11. 微波测量技术 — *Technique of Microwave Measurements*
12. 微波天线理论与设计 — *Microwave Antenna Theory and Design*
13. 短无线电波的传播 — *Propagation of Short Radio Waves*
14. 微波双工器 — *Microwave Duplexers*
15. 晶体整流器 — *Crystal Rectifiers*
16. 微波混频器 — *Microwave Mixers*
17. 元器件手册 — *Components Handbook*
18. 真空管放大器 — *Vacuum Tube Amplifiers*
19. 波形电路 — *Waveforms*
20. 电子时间测量 — *Electronic Time Measurements*
21. 电子仪器 — *Electronic Instruments*
22. 阴极射线管显示器 — *Cathode Ray Tube Displays*
23. 微波接收机 — *Microwave Receivers*
24. 阈信号 — *Threshold Signals*
25. 伺服机构理论 — *Theory of Servomechanisms*
26. 雷达扫描器与雷达罩 — *Radar Scanners and Radomes*
27. 计算机构与连杆机构 — *Computing Mechanisms and Linkages*
28. 总索引 — *Index*

</details>

## 重排体例

- **忠实底本**：逐页对照 1947–1953 年原版影印底本 1:1 译校，页边标注原书页码（`[p. N]` / `[pp. M–N]`），原书印刷与公式勘误以独立译注交代．
- **全面 SI 化**：高斯制电磁方程改写为有理化国际单位制（SI），公式系数、数表、算例、坐标曲线及照片随拍英制标尺均统一换算为 SI（`siunitx`）．
- **纯黑白矢量重绘**：框图、电路图、数据曲线与工程线图全部以纯黑白原生 `TikZ` 重绘；雷达荧光屏与历史器材实拍照片保留单通道灰度裁图并中文化标注．
- **原生学术排印**：基于 `LuaLaTeX` 与 `ctexbook`（饮水字体 `yinshui` + `New Computer Modern` + `unicode-math`），内置完整章/分部/节目录与 PDF 书签、`zref-clever` 交叉引用及 `upmendex` 汉语拼音索引．

## 本地构建

环境依赖：`TeX Live`（含 `LuaLaTeX`、`latexmk`、`upmendex` 及 `yinshui` 字体）、`just`、`uv`（Python ≥ 3.13）及 `badness`（LaTeX 格式化工具）．

```bash
uv sync                 # 安装辅助脚本依赖
just build 01           # 编译第 1 卷 -> build/vol01.pdf
just build-all          # 编译全部已建分册 -> build/volXX.pdf
just bundle             # 合并生成合集总本 -> build/mit-radiation-laboratory-series.pdf
just check 01 --strict  # 校验格式、编译日志、索引分组与交叉引用门禁
```

## 仓库结构

```text
common/    共享样式 radlab.sty、全局术语库 terms.tex、丛书总序与徽章
volumes/   各分册纯源码（vol00/、vol01/ ...）及矢量/灰度插图资产
scripts/   标点归一化 (fmt_tex.py)、质量门禁 (check.py) 与总集合并 (bundle.py)
build/     编译产物目录（git 忽略，输出各独立分册与全集总本 PDF）
```

> 1947–1953 年原版影印底本仅供本地对照校勘，不纳入仓库版本控制．

## 许可协议

本仓库中文译文、LaTeX 源码与构建脚本采用 [MIT License](./LICENSE) 开源．
