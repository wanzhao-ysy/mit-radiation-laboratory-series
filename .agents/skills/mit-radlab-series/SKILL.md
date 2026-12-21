---
name: mit-radlab-series
description: >-
  Workflow, typesetting, SI-conversion, and editorial specification for
  translating and re-typesetting the 28-volume MIT Radiation Laboratory Series
  (《麻省理工学院辐射实验室丛书》) in LuaLaTeX. Activate whenever translating,
  editing, drawing figures, verifying, or building any volume of this series.
---

# MIT Radiation Laboratory Series 译校与重排规范

## 1. 核心原则与多 Agent 流程

- **宁少勿多，忠于原文**：必须对照原书扫描页图像逐段核对（切勿轻信 1999 版内嵌 OCR 文本），不漏译、不删句，不擅自增添原书没有的过渡句、括号解释、示意框图或数表．
- **疑似错误必先声明确认**：哪怕是看似明显的原书印刷错误、漏印子图号、公式笔误或数值矛盾，**也严禁静默修改**．必须先在回答中明确列出卷次、原书页码、原貌与拟改依据，经用户确认后再修改（必要时辅以 `\transnote`）．
- **多 Agent 译审流水线**：
  1. **派发前确认模型**：不在规范中写死模型名称；每次派发 subagent 前先向用户确认编写与审核所使用的模型（禁止静默使用 `inherit`）．
  2. **独立编写（1 个 Author Subagent）**：对照原书扫描页图像完成整章译文、SI 改写、矢量插图重绘、术语注册，并跑通 `just build <vol>`（自动前置执行全仓 `just fmt`）与 `just check`．
  3. **双盲独立审核（2 个 Reviewer Subagents）**：分别从「原书扫描页 1:1 完整性（段落/图表/作者脚注/疑似原书笔误）」与「物理公式、SI 换算数值、LaTeX 宏规范及插图精度」独立复核，返回纯文本审核报告（避免将大批量扫描图载入主会话上下文）．
  4. **主 Agent 精要终审与汇报**：主 Agent 仅聚焦核查两份审核报告指出的关键/存疑处、精巧公式推导以及构建产物（`main.ind` 索引排序、`just check`），汇总结果及待确认的原书勘误/历史照片向用户汇报．

## 2. 仓库与 30-PDF 构建架构

- **路径约定**：以 Monorepo 仓库根目录为基准；原版 28 卷扫描件位于根目录下 `PDF/Vol.01 ...` 至 `Vol.28 ...`（由 `.gitignore` 忽略）．
- **构建产物（由根目录 `justfile` + `.latexmkrc` 驱动 `latexmk` + `LuaLaTeX`，源码目录零生成文件）**：
  1. **中间文件隔离**：所有 `.aux`、`.log`、`.idx`、`.ilg`、`.ind`、`.toc`、`.synctex.gz` 及编译生成的徽章 `radlab-emblem.pdf` 统一输出至 `build/tmp/<target>/`；`volumes/volXX/` 与 `common/` 下严禁留存任何编译产物或子目录 `.latexmkrc`．
  2. **29 个独立分册 PDF**：`build/vol00.pdf`（丛书编委会、28 卷总目、杜布里奇《丛书总序》）+ `build/vol01.pdf` … `build/vol28.pdf`（28 卷专著）．
  3. **第 30 个全集总 PDF**：`build/mit-radiation-laboratory-series.pdf`，合并前 29 个分册 PDF 并挂载卷级顶层 PDF 书签树（各分册扉页与版权页保持 1:1 原貌复刻；全套完工后于总集卷首增补译者前言、卷末附仓库开源协议）．
- **Python 与代码格式化工具链**：
  - Python 环境统一使用 `uv`（根目录 `pyproject.toml` + `uv.lock`，`package = false`），执行脚本一律通过 `uv run python ...`，按需新增依赖使用 `uv add`．
  - 全仓统一格式化由 `just fmt` 驱动（LaTeX `.tex`/`.sty` 使用 `badness format .`，Python 使用 `uv run ruff format scripts`，`justfile` 使用 `just --fmt --unstable`），并作为所有编译 recipe（`emblem`、`build`、`build-all`）的强制前置依赖自动执行．
- **职责分离（保持 `radlab.sty` 纯粹）**：
  - `common/radlab.sty` **只放纯样式与宏定义**，禁止拆碎成多个 `.sty`，也禁止把徽章图形源码或长段文档内容塞进 `.sty`．
  - 独立共享资源均单独存放在 `common/` 下按需引入：辐射实验室矢量徽章 `common/radlab-emblem.tex`（及编译出的 `.pdf`）、《丛书总序》 `common/foreword.tex`（在 `vol00` 与每卷卷首均引入一次）、全局术语库 `common/terms.tex`、拼音索引样式 `common/radlab.ist`．
- **文件粒度与编辑器兼容**：
  - 每章单一文件 `volumes/volXX/chapters/chYY.tex`（顶部写 `% !TeX root = ../main.tex`），不按小节切碎；独立 TikZ 插图置于 `volumes/volXX/figures/figYY-ZZ.tex`．
  - 引入子文件统一用 `\input{...}`，**禁用 `\include{subdir/...}`**，确保与 VS Code `Realtime TeX`（`rtex`）沙盒编译完全兼容．
  - `TEXINPUTS` 与 `INDEXSTYLE` 由 `.latexmkrc` 及 `.vscode/settings.json`（必须以 `.;` 开头）统一注入，不在 `main.tex` 中手写 `\input@path`．

## 3. 排版、数学与国际单位制规范

- **文档类与字体**：`ctexbook`（`a4paper,UTF8,twoside,openright,fontset=yinshui`），保持克制、原生的学术专著版式．中文字体为“饮水”（`yinshui`），西文字体为 `NewCM10-Book`，数学字体为 `unicode-math`（`partial=upright`）配 `NewCMMath-Book`．
- **标点符号**：使用中文全角标点；**句号统一使用全角实心点 `．`（`U+FF0E`）**，不使用空心句号 `。`．
- **数学排印**：
  - **禁用全部传统 `\math**` 指令**（`\mathrm`, `\mathbf`, `\mathit`, `\mathbb`, `\mathcal` 等），全量采用 `unicode-math` 原生 `\sym**` 指令（向量/矢量场与零向量统一用粗斜体 `\symbfit{...}`；单字符正体数学下标用 `\symup{...}`，多字母词或中文描述性下标用 `\text{...}`）．
  - **正体常数（零自定义简写宏）**：统一使用 `unicode-math` 原生指令 `\symup{e}`、`\symup{i}`、`\symup{j}` 与 `\muppi`（及 `\mupDelta`、`\mupOmega` 等原生直立希腊字母）．
  - **微分与导数**：统一使用 `derivative` 宏包（`\odif`, `\odv`, `\pdif`, `\pdv`, `\adif`, `\adv`, `\mdif*`, `\mdv`；行内斜杠导数写为 `\odv{y}/{x}`），不额外自定义 `\dif`．
  - **全局展示尺寸与防撞**：正文开启 `\everymath{\displaystyle}`（行内纯数字分数用 `\tfrac` 避免撑高行距），并在矩阵/数组（`\env@matrix`, `smallmatrix`, `array`, `subarray`）、表格（`tabular`）、`tikzpicture` 及脚注中自动重置 `\everymath{}`．
  - **不等号、对齐与缩进**：统一用斜底 `\leqslant` / `\geqslant`；环境内 4 空格缩进，单编号多行推导用 `equation` + `aligned`（`& =` 对齐）；正文全角标点配实心句号 `．`，公式内部末尾用半角 `,` / `.`．
  - 聊天与 Markdown 汇报中写公式时用 `\mathrm` / `\boldsymbol`（兼容 KaTeX），`.tex` 源码中严格用 `\sym**` / `\mup**`．
- **国际单位制（SI）改写**：
  - 全书物理量、电磁方程、普通算例与数表统一改写为国际单位制（SI），由 `siunitx`（`\num`, `\unit`, `\qty`）排印．
  - 普通算例直接给出干净的 SI 数值，**不反复附加 `（原书取 6 ft）` 等冗余说明**；仅当数值代表某型真实历史装备的固有英制工程标称规格（如特定雷达英尺抛物面口径、标准波导管型号）时保留必要说明．

## 4. 页码、脚注、术语索引与插图细则

- **原书页码与脚注隔离**：
  - `\origpage{<页码>}`：在原书翻页对应处标注页边原书页码．**必须置于外层段落模式（outer par mode）**，严禁放进 `figure` / `table` 浮动体内部．
  - `\footnote{...}`：**严格 1:1 对应原书作者脚注**，整条完整译出，不删句、不夹带译者说明；原书无脚注处严禁生造 `\footnote`．
  - `\transnote{...}`：仅在经确认的原书勘误或必须交代的 1940 年代特殊约定处使用，自动以 `——译者注` 结尾．严禁在浮动体 `\caption{...}` 内放置 `\footnote` 或 `\transnote`．
- **交叉引用、术语与拼音索引**：
  - 章节、公式、图表引用统一用 `zref-clever`（`\zcref`）．
  - 术语统一在 `common/terms.tex` 中通过 `\newradterm` / `\newradbase` 注册，正文用 `\gls{<id>}` 调用，**浮动体 `\caption{...}` 内一律改用 `\glstext{<id>}`**（避免浮动体提前消耗首次英文括注）．禁止在章节正文中手写裸 `\index{...}`．
  - **多音字与拉丁字母起首词条排序**：编译后必查 `main.ind`；遇 ICU 多音字误排（如 `调制器` 误入 `D`）或拉丁字母起首词（如 `A 型显示器`、`TR 开关` 产生独立西文索引组），在 `\newradterm` / `\newradbase` 末尾补 `[同音汉字排序键]`（如 `[条制器]`、`[阿型显示器]`、`[特R开关]`），确保全书索引归入单一汉语拼音字母序列．
- **插图分级与裁图规范**：
  - 框图、电路图、数据曲线：用 `TikZ` 或 Python 矢量 `.pdf` 原生重绘．
  - 复杂三维机械/真空管结构图，或**历史实拍照片（如雷达荧光屏照片、实验装置照片）**：**必须先单独向用户提出并确认处理方案**，严禁擅自用简笔画替代或静默略过．
  - 从原版扫描 PDF 裁切光栅图时，**一律使用 `page.get_pixmap(dpi=..., clip=...)`** 以正确应用 PDF 页面变换矩阵，**严禁直接调用 `doc.extract_image(xref)`**（部分扫描页含负向垂直缩放矩阵，裸提图像流会导致上下颠倒）．

## 5. 单次校验清单

每次完成一节或一章后，执行 `just build <vol> && just check`（编译前自动触发 `just fmt` 全量格式化，`just check` 同步校验格式与构建产物），确认：

1. LuaLaTeX 编译零错误，无未定义引用（`??`），无 `Overfull \hbox`，`main.ilg` 索引日志 `0 rejected` 且 `main.ind` 无重复字母分组或多音字错位；
2. 原书段落、公式编号、图表编号、`\footnote` 数量与原书扫描页 1:1 对齐；
3. 中文句号全部为 `．`（无残留 `。`），无传统 `\math**` 指令，章节内无手写裸 `\index{...}`．
