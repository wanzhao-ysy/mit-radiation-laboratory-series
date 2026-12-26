---
name: mit-radlab-series
description: >-
  Workflow, typesetting, SI-conversion, and editorial specification for
  translating and re-typesetting the 28-volume MIT Radiation Laboratory Series
  (《麻省理工学院辐射实验室丛书》) in LuaLaTeX. Activate whenever translating,
  editing, drawing figures, verifying, or building any volume of this series.
---

# MIT Radiation Laboratory Series 译校与重排规范

## 1. 核心原则、权限红线与多 Agent 译审 SOP

- **宁少勿多，忠于原文**：必须对照原书扫描页图像逐段核对（1999 版 PDF 内嵌 OCR 存在大量粘连与错字，严禁盲信），不漏译、不删句，不擅自增添原书没有的过渡句、括号解释、示意框图或数表．
- **规范主动沉淀**：每当与用户讨论敲定新的通用排版、视觉、译校、SI 或工具链约定（或修复可复现的跨卷隐患）时，**必须主动将精炼后的规则同步沉淀回本 `SKILL.md` 对应章节**，无需等用户额外提醒，确保后续章节与从零接手的 Agent 始终复用最新标准．
- **只读与目录洁净红线**：
  - `PDF/` 与 `Samples/` 为只读资产目录，**严禁写入或修改**．
  - `common/` 与 `volumes/volXX/` 为纯源码目录，严禁写入任何编译产物、子目录 `.latexmkrc` 或临时扫描切片/草稿脚本；预渲染的扫描页 PNG、PDF 对照渲染图与临时 Python 验算脚本一律放入系统临时目录、Agent 会话 `scratch/` 或已被忽略的 `build/tmp/scratch/`．
- **5 类必先请示用户的动作（严禁静默自行决定）**：
  1. **原书疑似勘误**：哪怕是看似明显的印刷错误、漏印子图号、公式笔误或数值矛盾，**也必须先保持或停下汇报**，在回答中列出卷次、原书页码、原貌与依据，获用户确认后再修改（按需附 `\transnote`）．
  2. **历史照片与复杂立体机械/电子管图**：遇到荧光屏实拍照片、实验现场照片或极复杂的三维剖面图，必须先单独列出清单请用户确认保留裁图还是重绘，严禁擅自用简笔画替代或略过．
  3. **派发 Subagent 的模型选型**：不在本规范写死模型名称；每次派发 subagent 前先向用户确认编写与审核模型（**禁止静默使用 `inherit`**）．
  4. **新增宏包 / TikZ 库 / Python 依赖**：修改 `common/radlab.sty` 引入新宏包或新 TikZ 库，或执行 `uv add` 修改 `pyproject.toml` 前，必须先向用户评估确认．
  5. **Git 提交、推送与仓库可见性**：仅在用户明确指示时执行 `git commit` / `git push`（提交信息遵循 `feat:` / `fix:` / `chore:` Conventional Commits）；未经用户明确指示，严禁变更仓库可见性．
- **多 Agent 译审与动态语义分块 SOP**：
  1. **预渲染正向扫描页与大章轻量摸底（避免上下文图像雪崩）**：原版 PDF 无内置 TOC 书签，先定位起止页（如第 1 卷扫描页码 = 原书阿拉伯页码 + 18），用 `uv run python` 将本章扫描页按 250 DPI 预渲染为 PNG（`>150k` 上下文会话严禁在主会话直接批量读图）：

     ```powershell
     uv run python -c "import pathlib, pymupdf; out = pathlib.Path('build/tmp/scratch/scans'); out.mkdir(parents=True, exist_ok=True); doc = pymupdf.open('PDF/Vol.01 - Radar System Engineering.pdf'); [doc[i].get_pixmap(dpi=250).save(out / f'orig_{i - 17:03d}.png') for i in range(START0, END0)]"
     ```

     - **动态语义切块准则（不死卡固定页数）**：篇幅在 `<= 25` 页左右的常规章节由单个 Author Subagent 一气呵成；篇幅 `> 25` 页的大章，先对全章节标题、分部边界与跨节线索（如后文才揭晓的海里/陆里约定、跨节符号）做一次零图片轻量摸底生成简短“全章约定卡”，再按原书天然分部（`\chapterpart`）或内聚节群（`\section` 簇）动态切为 2–3 个语义块（软参考每块约 **15–25 页**扫描图：公式与数表密集处切小，全页照片密集处可适当放宽），确保每个 Subagent 全程上下文稳定在 `< 70k–80k` 的高专注度区间．
  2. **Author Subagent 编写（常规单块 / 大章顺序接力 / 超大章“文图解耦全并发”）**：
     - 常规单块章（`<= 25` 页）：1 个 Author Subagent 以 **5–6 页一小批** 逐页对照扫描图完成 `chapters/chYY.tex` 译文、SI 改写、`figures/figYY-ZZ.tex` 矢量重绘、`common/terms.tex` 术语注册，并跑通 `just build <vol> && just check`．
     - 中大章（约 `26–45` 页、插图适中）：可按语义块顺序接力——第 $k$ 块（$k \geqslant 2$）Subagent 不加载前序扫描 PNG，直接读取已落盘纯文本 `chapters/chYY.tex`、`common/terms.tex` 与《全章约定卡》继续续写．
     - **超大章或重电路图章（如 `>= 45` 页或含多幅全页密集多管电路图）推荐采用“文图解耦并发”架构**：
       - 事前由主 Agent 基于全章扫描与 OCR 落盘详尽《全章约定卡》（锁死全章 `\chapterpart`/节/表/图语义 `\label`、全部拟新增术语 ID 与译名、跨章引用映射及统一 TikZ 器件 `pic` 约定），并将全部全页密集电路图与高精曲线页预渲染为 **400 DPI** 灰度切片至 `build/tmp/scratch/chYY_hires/`；
       - **插图全并发**：全部独立插图文件（`figures/figYY-ZZ.tex` 与历史照片 `.png`）彻底从正文剥离，按“常规图/照片组”与“全页重电路图专攻组（每路 2–3 幅）”拆为多路并行 Subagent 同步绘制（文件互不重叠，零冲突）；
       - **纯正文分块并发或轻接力**：正文剥离绘图负担后，可按天然分部拆为 3–4 路纯文本并行写作至 `build/tmp/scratch/chYY_pK.tex`（各路不直接修改 `common/terms.tex`，改为文末列明建议新增术语，由主 Agent 统一合并 `chapters/chYY.tex`、集中写入 `common/terms.tex` 并顺读跨块衔接与 `\gls` 首次出现次序），或按纯文轻接力与并行绘图同步执行；
       - **单章快编预检**：合并后先用 `build/tmp/scratch/chYY_preview.tex` 仅编译本章（~30 秒），提前捕杀全部 TikZ 语法错误与 `Overfull \hbox` 并快速目视排错，干净后再将本章接入 `volumes/volXX/main.tex` 运行完整 `just build <vol> && just check`（审核与终版交付仍严格基于全卷真实构建产物）．
  3. **只读 Reviewer Subagents 双盲独立审核**（不修改仓库文件，返回纯文本问题清单；大章按语义块与重电路图密度细粒度分片并行派发，如 `4×2 = 8` 路至 `6×2 = 12` 路，确保每路 B 审仅盯 1–2 幅全页重电路图、单路上下文稳守 `< 50k–60k`）：
     - **Reviewer A（底本完整性审计）**：逐页核对所辖分块的原书扫描图与 `.tex` 译文，验证节题/分部标题、段落数、编号与无编号公式、表格、图题、`\origpage` 连续性、1:1 作者 `\footnote` 数量是否分毫不差，确认无未申报的静默原书修改，并检查译文流畅度与跨块术语衔接（提示：报告中仅用行号、页码、极短关键词与中文概括，避免大段逐字照抄 1947 原书英文句以防误触输出过滤）．
     - **Reviewer B（数理、SI、宏规范与视觉审计）**：用 `uv run python` 独立重算所辖分块全部公式系数与 SI 换算数值；检查 `main.ind` 拼音索引排序与宏规范；将编译出的 `build/volXX.pdf` 中所辖分块含图/含表页渲染为 PNG（密集电路图按 400–800 DPI 分象限核对），与原书扫描图逐幅核对曲线走向、坐标轴上下限、刻度数值、器件连线节点及照片正向裁切质量．
  4. **主 Agent 精要终审、按需并行返修与进度同步**：主 Agent 仅抽查审核报告指出的存疑/分歧项与核心推导；若审出多幅互不重叠插图需微调，可派发 2–3 路并发修图 Subagent 同步落盘、主 Agent 同步修正文并经单章快编目视复验，最终跑通全卷构建与门禁、同步更新根目录 `AGENTS.md` 中的章节进度，并将待确认的原书勘误与历史照片清单汇总向用户汇报．

## 2. 仓库架构、构建工具链与格式化约定

- **30-PDF 构建产物架构（根目录 `justfile` + `.latexmkrc` 驱动 `latexmk` + `LuaLaTeX`）**：
  1. **中间文件全隔离**：所有 `.aux`、`.log`、`.idx`、`.ilg`、`.ind`、`.toc`、`.synctex.gz` 及编译生成的徽章 `build/tmp/emblem/radlab-emblem.pdf` 统一输出至 `build/tmp/<target>/`．
  2. **29 个独立分册 PDF**：`build/vol00.pdf`（丛书编委会、28 卷总目、杜布里奇《丛书总序》）+ `build/vol01.pdf` … `build/vol28.pdf`．
  3. **第 30 个全集总 PDF**：`build/mit-radiation-laboratory-series.pdf`（由 `just bundle` 调用 `scripts/bundle.py` 合并全部已编译分册 PDF，保留内部跳转并挂载卷级顶层书签；各分册扉页与版权页保持 1:1 原貌复刻，全套完工后于总集卷首增补译者前言、卷末附仓库 MIT 协议）．
- **Python 与 `just` 命令规范**：
  - Python 环境由根目录 `uv`（`pyproject.toml` + `uv.lock`，`package = false`，仅预装 `pymupdf`，开发组含 `ruff`）管理，执行脚本一律通过 `uv run python ...`．
  - `just fmt`（所有编译命令自动前置执行）：依次运行 `uv run python scripts/fmt_tex.py`（将 `common/` 与 `volumes/` 中误输的 `。` 自动转为 `．`）→ `badness format .` → `uv run ruff check --fix scripts` & `uv run ruff format scripts` → `just --fmt --unstable`．
  - `just build <vol>`（支持 `0`/`01`/`vol01`）、`just build-all`、`just check [vol]`、`just bundle`、`just clean`．
- **格式化器与中英空格细则（`badness.toml` & `.autocorrectrc`）**：
  - **`badness` 约定**：4 空格缩进、`item-indent = "hang"`、`wrap = "preserve"`（保留手动段落换行）、`LF` 行尾．**必避坑点**：数学上标星号必须加花括号写为 `$^{*}$`（若裸写 `$^*$` 会被 `badness` 拆成 `$^ *$`）．
  - **中英空格约定（对应 `.autocorrectrc` `space-word: 1`）**：汉字与西文词、阿拉伯数字之间留一个半角空格；注意展开后以拉丁字母起首的术语宏（如 `在 \gls{a-scope}中`、`而 \gls{tr-switch}`）前侧必须留空格，展开为汉字起首的宏（如 `在\gls{pulse-radar}中`）前后不留空格．全角标点 `．`、全角括号 `（...）` 两侧以及连字符音译名（`沃森-瓦特`、`麦格劳-希尔`）两侧不留空格．
- **职责分离与分册文件骨架**：
  - `common/radlab.sty` 只放纯样式与宏定义，禁止拆成多个 `.sty`，禁止塞入图形源码或正文；共享资产独立存放于 `common/`（`radlab-emblem.tex`、`foreword.tex`、`terms.tex`、`radlab.ist`）．
  - 每卷标准结构：`volumes/volXX/main.tex` 按序 `\input` 引入 `frontmatter/contributors`（含 1:1 复刻版权页与 `\pdfbookmark[0]{编辑人员与执笔作者}{contributors}`）、`foreword`、`frontmatter/preface`、`\tableofcontents`、`chapters/chYY`、`\printindex`（`vol00` 使用 `\usepackage[noindex]{radlab}`）．
  - 每章单一文件 `volumes/volXX/chapters/chYY.tex`，矢量图置于 `volumes/volXX/figures/figYY-ZZ.tex`，子文件首行统一写 `% !TeX root = ../main.tex`；全仓统一用 `\input{...}`，**禁用 `\include{...}`**，配合 `.vscode/settings.json`（`TEXINPUTS` / `INDEXSTYLE` 以 `.;` 开头）确保 VS Code `Realtime TeX`（`rtex`）实时预览正常．

## 3. 排版宏、数学细节与国际单位制（SI）改写准则

- **文档类、字体与标点**：
  - `ctexbook`（`a4paper,UTF8,twoside,openright,fontset=yinshui`），中文字体为“饮水”（`yinshui`），西文字体为 `NewCM10-Book`，数学字体为 `unicode-math`（`partial=upright`）配 `NewCMMath-Book`．
  - 正文使用中文全角标点（弯引号 `“”`、破折号 `——`），**句号统一使用全角实心点 `．`（`U+FF0E`）**，严禁使用空心句号 `。`；数学公式内部末尾标点用半角 `,` / `.`．
- **章内结构宏与文献排印体例**：
  - **章署名与作者脚注**：`\chapterauthor{作者中文名（英文名）}`；若原书在章或分部作者名上挂有执笔分工脚注，因内部居中环境限制，须写 `\chapterauthor{...作者名\footnotemark}` 并在紧接下一行写 `\footnotetext{...}`．
  - **章内无编号分部标题与分部作者**：统一使用 `radlab.sty` 提供的 `\chapterpart{分部标题}`（如 `\chapterpart{简单目标}`），该宏自动将加粗无编号分部条目写入印刷目录（对齐节级缩进与点线页码）及 1 级 PDF 书签，1:1 还原 1947 原书目录层次；分部下若带独立作者行则紧跟 `\partauthor{...}`，禁止手写零散 `\addvspace`．
  - **人名、缩写与引文格式**：人名首次出现写 `中文译名（英文原名）`；西文缩写句点后用 `.\ ` 防句末宽间距（如 `\textit{Phys.\ Rev.}\ \textbf{32}, 110 (1928)`、`RL Report No.\ 787`）；正文语义强调用 `\emph{...}`（楷体），外文词与书刊/舰船名用 `\textit{...}`，英文论文篇名用 `` ``...'' ``；开关铭文等拉丁小型大写字母改用 `{\small OFF-ON}` 而禁用 `\textsc{...}`，以免中文字体族缺少 `sc` 字形触发字体回退警告．
- **数学排印细则**：
  - **禁用全部传统 `\math**` 指令**（`\mathrm`, `\mathbf`, `\mathit`, `\mathbb`, `\mathcal` 等），全用 `unicode-math` 原生 `\sym**` 与 `\mup**`（向量/矢量场与零向量用粗斜体 `\symbfit{...}`；单字符正体数学下标用 `\symup{...}`，多字母缩写或中文描述下标用 `\text{...}`）．
  - **正体常数（零自定义简写宏）**：自然底数 `\symup{e}`、虚数单位 `\symup{i}` / `\symup{j}`、圆周率 `\muppi`（及 `\mupDelta`、`\mupOmega` 等原生直立希腊字母）．聊天与 Markdown 汇报中写公式用 `\mathrm` / `\boldsymbol` 以兼容 KaTeX，`.tex` 源码严格用 `\sym**` / `\mup**`．
  - **微分、不等号与对齐**：微分与导数全用 `derivative` 宏包（`\odif`, `\odv`, `\pdif`, `\pdv`, `\adif`, `\adv`, `\mdif*`, `\mdv`；行内斜杠导数 `\odv{y}/{x}`）；不等号统一用斜底 `\leqslant` / `\geqslant`；单编号多行推导用 `equation` + `aligned`（`& =` 对齐），子编号组 `(2.4a)`/`(2.4b)` 用 `subequations`．
  - **全局 `\everymath{\displaystyle}` 与局部重置**：正文行内纯数字分式用 `\tfrac{1}{30}` 避免撑开行距，行内指数中的分式用斜杠 `1/4`；而在已自动清空 `\everymath{}` 的 `tikzpicture`、矩阵/数组、表格与脚注内部，需要展示尺寸分式时须显式写 `\dfrac`．
- **国际单位制（SI）改写四项准则**：
  1. **CGS / 高斯电磁方程 → 有理化 SI**：麦克斯韦方程组、极化率与电磁散射公式统一改写为有理化 SI，引入真空介电常数 $\varepsilon_0$、真空磁导率 $\mu_0$，无量纲相对介电常数与相对磁导率明确记作 $\varepsilon_{\symup{r}}$、$\mu_{\symup{r}}$（例如高斯制球体电极化率 $a^3 \frac{\varepsilon - 1}{\varepsilon + 2}$ 改写为 $4\muppi\varepsilon_0 a^3 \frac{\varepsilon_{\symup{r}} - 1}{\varepsilon_{\symup{r}} + 2}$），同时**保留原书时间谐波相因子的正负号约定**（$\symup{e}^{\pm\symup{i}\omega t}$）．仅当方程代数结构因高斯制转 SI 出现 $4\muppi\varepsilon_0$ 等额外系数时附一句简明 `\transnote` 交代；单纯物理量数值换算不加注记．
  2. **1940s 常见工程单位映射**：`Mc/sec, kc/sec` → `\unit{MHz}`, `\unit{kHz}`；脉冲重复频率 `pps` → `\unit{Hz}`；转速 `rpm` → `\unit{r/min}`；`°K` → `\unit{K}`；`°F` → `\unit{\degreeCelsius}`；`cm/mm Hg` → `\unit{kPa}`；严格区分陆里 `statute mile`（$\qty{1.609344}{km}$）与海里 `nautical mile`（$\qty{1.852}{km}$）；对数相对量 `dB` 及历史装备固有波段/型号名（如 `\qty{10}{cm}` / `\qty{3}{cm}` 波段、`SCR-268`、`AN/CPS-1`、`P7` 荧光屏）直接保留．普通算例直接给出干净 SI 值，**不附加 `（原书取 6 ft）` 等冗余括注**；仅在数值代表特定真实装备固有英制工程标称规格时保留简短说明．
  3. **有效数字四原则**：① 物理常数定义类理想算例取整洁等价 SI 值（如时延测距算例直接取 `\qty{150}{m}` 与 `\qty{5}{m}` 对应 $\tfrac{1}{30}\,\unit{\micro s}$）；② 含单位经验公式按物理关系精确重算系数并保留同阶有效数字（如 $R_{\symup{h}}\,(\unit{km}) = 4.12\sqrt{h\,(\unit{m})}$）；③ 实验测量值与数表按原有效数字换算（如 `120 ft` → `\qty{36.6}{m}`，`10 ft^2` → `\qty{0.93}{m^2}`）；④ 粗略数量级估值取自然整值（如“约 2000 ft”译为“约 `\qty{600}{m}`”）．
  4. **`siunitx` 排印写法**：复合单位**统一采用字面斜杠写法**（如 `\qty{150}{m/s}`、`\qty{1.38e-23}{J/K}`、`\unit{dB/km}`、`\unit{g/m^3}`、`\unit{r/min}`，特殊符号用 `\micro`、`\degree`、`\degreeCelsius`、`\percent`、`\ohm`），禁止混用 `\meter\per\second` 以免渲染为负指数造成全书单位风格分裂；符号或分数后接单位用窄空 `\,`（如 `$\symcal{B}\,\unit{Hz}$`）；显式正号（`\qty{+10}{dB}`）由 `retain-explicit-plus` 自动保留；带标称值与容差的 `A ± B` 数值须局部加 `[uncertainty-mode=separate]`（如 `\qty[uncertainty-mode=separate]{27.5 \pm 2.0}{V}`），以免 `siunitx` v3 默认渲染为紧凑括号式 `27.5(20)`；中文正文内数值范围写 `至`（如 `\num{12} 至 \num{400}`）；经纬度角分（及角秒）须保留两位前导零（如 `\ang[parse-numbers=false]{71;05;}`，以免 `siunitx` v3 默认解析数值时吞掉前导零，输出 `$71^\circ 05'$`）．

## 4. 页码、引用、表格、术语索引与插图视觉规范

- **原书页码 `\origpage` 与脚注分流**：
  - `\origpage{N}` / `\origpage[M]{N}` 底层为 `\marginpar`，**严禁置于 `figure`/`table` 浮动体、`\footnote`/`\transnote`、`tabular`、`minipage` 及任何数学环境内部**；段落中途翻页紧贴汉字或标点无缝嵌入（如 `大雾天气，\origpage{3}雷达图像`），前后不加空格；列表项内紧放在 `\item ` 之后．跨越无正文的全页插图/数表页时，使用 `\origpage[M]{N}` 将跳过页码合并为单个 `[pp.\,M--N]` 边注，并**精确置于紧随其后的真实正文翻页点**，同时自动为 `M..N` 逐页注册 `\zlabel{orig:p...}`（兼顾 100% 正文翻页精度、零 `Marginpar moved` 警告与完整锚点连续性）．
  - `\footnote{...}` **严格 1:1 对应原书作者脚注**（整条完整译出，不删句、**严禁在作者 `\footnote` 内夹带 `——译者注`**、不无中生有）；`\transnote{...}` 仅用于经确认的原书勘误或必须说明的单位制/历史约定；当 `\footnote{...}` 与 `\transnote{...}`（或两个脚注）紧邻出现时，**必须以 `\textsuperscript{,}` 分隔**（如 `\footnote{...}\textsuperscript{,}\transnote{...}`），防止连续上标数字粘连为 `910` / `45`．
- **交叉引用与前向动态预埋（`\fwdref`）**：
  - 已译出的章节、公式、图表统一用语义标签加 `\zcref{...}`（正文引子图写 `\zcref{fig:xx}a`，`subcaption` 图注内用 `(\subref{...})`；连续区间写 `\zcref{sec:a} 至 \zcref{sec:b}`）．
  - `radlab.sty` 会自动为每个编号章、节、小节、图、表与公式注册确定性结构锚点（`ch:N`、`app:A`、`sec:N.M`、`subsec:N.M.K`、`fig:N.M`、`tab:N.M`、`eq:N.M`；手写 `\label{...}` 保持语义英文名以防冲突）．**指向本卷尚未译出章节/节/图/表/公式时，首次编写即须使用 `\fwdref{<结构锚点>}{<占位文本>}` 预埋**（章用汉字如 `\fwdref{ch:12}{第十二章}`，节/图/表/公式用阿拉伯数字如 `\fwdref{sec:6.9}{第 6.9 节}`、`图 12.3`、`表 6.2`、`公式 (12.5)`）：目标章尚未编译时静默降级输出占位文本，目标章编入后下一次编译自动升级为可点击的 `\zcref` 超链接，**无需回头手工改前序章源码**．
  - 跨卷引用（如 `第 12 卷第 5 章`、`第 24 卷第 8.2 节`）在单卷独立 PDF 中保持纯文本；`just check` 自动拦截一切正文裸写的卷内编号、拦截指向已建成章节却未解析的 `\fwdref`（抓出拼写错误），整卷封板时运行 `just check <vol> --strict` 强制要求待解析 `\fwdref` 严格清零．
  - **超链接视觉风格（`hidelinks`）**：`radlab.sty` 中 `hyperref` 统一启用裸选项 `hidelinks`（无下划线、无方框、不染色，避免 `hidelinks = true` 触发宏包警告），保持纯黑白学术纸书版面洁净，彻底避免上标脚注等处出现 PDF 注解下划线基线错位及跨阅读器边框渲染差异，同时完整保留所有正文引用、脚注、目录、索引与总集书签的可点击跳转功能．
- **表格排版样板**：
  - 统一使用 `booktabs` 三线表（`\toprule`、`\midrule`、`\bottomrule`，无竖线，首尾列加 `@{}`）；纯数值对齐列优先采用 `siunitx` 的 `S[table-format=...]` 列型（非数值表头须加 `{...}` 保护）；跨页超宽多列汇总表优先仿原书逻辑拆分为两张正向竖版表（第二张使用 `\ContinuedFloat\caption{...（续）}` 且不加 `\label`，并重复首列名称），确保全套 PDF 保持统一竖向 A4 尺寸、双页对开齐平且屏幕阅读无需歪头．
  - **表格列对齐、断行与表宽细则**：文字说明类首列（stub column）与备注列正文一律**左对齐**（禁止对长短悬殊的多行文字使用居中对齐），且**文字列表头必须与正文同向左对齐**（杜绝“表头居中、表身左对齐”的视觉脱节）；数值、公式与简短定性标签列（如“是/否”）居中或按小数点对齐；`m{...}`/`p{...}` 列内需手工断行时，在语义边界或括号节号前使用 `\newline`（勿用 `\\`，以免截断整行）以杜绝拆词孤字；表格总宽应完整包裹上方符号说明行（避免说明行左右超出 `\toprule`）．
  - 原书无标题表（仅有表号如 `TABLE 2.3`）使用空 `\caption{}` 保留表号；表注严禁放进 `\caption`，统一置于 `tabular` 下方 `{\footnotesize \begin{minipage}{...} \hangindent=0.8em\noindent$^{*}$ ...\end{minipage}}` 内，且 `minipage` 宽度不得宽于实测三线表横线宽度，避免表注左右突出表格边界．
- **术语注册与拼音索引（`common/terms.tex`）**：
  - 完整语法：
    - `\newradterm[父级索引项]{id}{中文名}{英文原名}[纯汉字同音排序键]`：正文首次 `\gls{id}` 自动排印 `中文名（英文原名）`，后续自动排印 `中文名`，并写入索引；
    - `\newradbase[父级索引项]{id}{中文名}{英文原名}[纯汉字同音排序键]`：正文始终仅排印 `中文名`（不自动括注英文，适用于 `目标`/`距离`/`回波` 等高频基础词，或正文紧接手写全称解释的 `TR 开关`/`ATR 开关`），仍统一写入索引；
    - 仅插索引不印字用 `\glsidx{id}`；**浮动体 `\caption{...}` 内一律用 `\glstext{id}`**（禁用 `\gls{id}`）；全仓 `.tex` 严禁手写裸 `\index{...}`．
  - **纯汉字同音排序键**：遇 ICU 78.2 多音字误排（已知高频陷阱：`调制` 误作 `diào` → 用 `条制`、`伺服` 误作 `cì` → 用 `四服`、`地` 作 `dì` 误作 `de` → 用 `弟`、`重` 作 `chóng` 误作 `zhòng` → 用 `崇`、`应` 作 `yìng` 误作 `yīng` → 用 `硬`、`长` 作 `cháng` 误作 `zhǎng` → 用 `常`、`间` 作 `jiàn` 误作 `jiān` → 用 `剑`）、含连字符词条提前排序（如 `距离-高度显示器` → `[距离高度显示器]`）或拉丁字母起首/内含词（如 `A/B/C/E/H/J/K/L/M/R/V` 分别映射 `阿/比/擦/额/艾奇/杰/卡/拉/马/日/微`，`TR 开关` → `[梯阿开关]`、`ATR 开关` → `[阿特阿开关]`），末尾排序键**必须使用纯同音汉字**（严禁混入拉丁字母，否则破坏拼音槽位并触发 `check.py` 与 AutoCorrect 报错）．
- **TikZ 纯黑白学术视觉规范、现代矢量优先原则与曲线精度标准**：
  - **现代矢量优先分层原则（全卷审校一致性基准）**：凡属二维示意图、框图、光路图、坐标曲线，以及**可清晰转译为现代工程等轴测/透视线图的非实拍钢笔手绘、建筑场地布局、室内工位或设备剖面线图**（如第 1 卷第 7 章 `Fig. 7.11, 7.12, 7.13`），**优先采用纯黑白原生 TikZ 矢量重绘**为清爽现代的工程线图（去除 1947 原稿杂乱暗排线与扫描噪点，人物及非核心装饰用极简几何轮廓表现，图内标注全中文化），使全书形成**“锐利现代黑白矢量图”**与**“珍贵历史实拍照片”**两类清晰统一的分层，避免夹杂低质手绘扫描裁图；仅**真实历史摄影照片**（雷达荧光屏实拍、野战/车内纪实照、高度繁复或铭文偏暗的机械实物照）保留 300 DPI 灰度裁图．遇高难度复杂三维手绘/机械剖面图时，仍按第 1 节 Gate #2 事先评估难度与取舍并请示用户，全卷封板终审时逐章校准此视觉分层避免风格偏移．
  - **预加载边界**：`radlab.sty` 仅加载 `tikz` 及 `arrows.meta, calc, positioning` 三个库；所有坐标曲线图、对数网格、工程等轴测/透视线图与框图默认用纯原生 TikZ 绘制（首行写 `% !TeX root = ../main.tex`，`\begin{tikzpicture}[x=1cm, y=1cm, line cap=round, line join=round]`）．若确需外部矢量 `.pdf`，须先经用户确认并置于 `volumes/volXX/figures/` 下（`.gitignore` 仅白名单放行 `!volumes/vol*/figures/*.pdf`）．
  - **纯黑白学术配色与线宽字号**：全图严格**纯黑白/灰度**（**严禁彩色曲线或色块**）——外框与主坐标轴 `0.7–0.75pt`，主数据曲线 `0.85–1.0pt`，虚线/次曲线 `0.8–0.9pt`，主网格 `0.45–0.5pt, black!60..65`，次网格 `0.28–0.35pt, black!35..45`，浅灰填充 `black!8`，压网格标签加 `fill=white, inner sep=1pt`；箭头用 `Stealth[length=4..4.5pt, width=2.4..3.0pt]`；刻度字号 `\scriptsize`，坐标轴标题与图内说明 `\footnotesize`．
  - **坐标轴标题与引入宽度**：坐标轴单位采用国标量纲除法形式 `物理量 / \unit{...}`，复合单位加圆括号如 `单程衰减 / (\unit{dB/km})`、`旋转速度 / (\unit{r/min})`；图内分式显式写 `\dfrac`；正文中按图幅长宽比用 `\resizebox{0.76..0.97\textwidth}{!}{\input{figures/figYY-ZZ}}` 或直接 `\input` 引入．
  - **曲线与散点数字化精度**：数据曲线和实验散点必须通过原物理方程解析生成，或在 250–300 DPI 原书扫描图上做精确像素采样（核准坐标轴上下边界刻度）后换算至 SI 坐标系，**严禁目测手估几个控制点草率描边**．
- **历史光栅照片裁切规范**（经用户确认保留原图后）：
  - 一律调用 `page.get_pixmap(dpi=300, colorspace=pymupdf.csGRAY, clip=...)` 输出**单通道灰度** `volumes/volXX/figures/figYY-ZZ.png`（多子图命名 `figYY-ZZa.png` 配 `subcaption`），完整裁净原版英文图号、图题与页眉页脚；**严禁调用 `doc.extract_image(xref)`**（部分扫描页带负向垂直缩放矩阵，裸提图像流会导致上下颠倒）．原书小开本中旋转 90° 排印的宽幅历史照片（如 `Fig. 6.28`、`Fig. 6.34`）在 A4 竖页中直接正向横排（`0.92\textwidth`–`0.95\textwidth`），严禁旋转页面，保持全套 PDF 统一竖版 `/Rotate = 0`．
  - **密集方图/竖图宽度与章末防孤图页约定**：`radlab.sty` 已将浮动阈值设为 `\topfraction=0.85`、`\floatpagefraction=0.75`；连续出现的方形或偏高雷达荧光屏实拍图统一采用 `width=0.56\textwidth`–`0.58\textwidth`（单图加图注占版芯 `~44%–48%`），既与 1947 原书实印尺寸相当，又能保证图文轻松混排、积压时自动双图拼满一页，彻底避免半空白孤页．同时每章排完须核查章末页，严禁出现“正文已结束、尾页仅悬空一幅孤图（并连带挤出偶数空白页）”的情形：可将插图归位至首次引述段末，并对前序因 `[p]` 队列提前成页而闲置文本空间的浮动体改用 `[htb]`，使章末图自然嵌入末节正文图文收尾．
  - **小图防过度放大、灰调网点中文化与硬件标尺 SI 覆层**：① 1999 CD-ROM 扫描底本系小开本原生 300 DPI，对原图宽仅约 600 px 左右的紧凑小照片严禁在 A4 版芯上过度拉宽（宜控在 `width <= 0.40–0.44\textwidth`），以防网点失焦发糊；② 在杂色灰调网点照片背景上中文化标注时，须先在裁切 PNG 上对原英文区域做局部网点纹理修补（inpainting），再叠加洁净中文标签/圆角胶囊，禁用生硬纯白 `\fill[white]` 矩形挖块；③ 硬件实物照片中随拍的英制英寸标尺须改为像素标定后的 SI `cm` 矢量覆层，同时保留装备机壳上原有的真实型号喷涂铭文．

## 5. 自动门禁（`just check`）与单次完工核查清单

每次完结一章后执行 `just build <vol> && just check && just bundle`：

1. **自动门禁（由 `just check` 强制校验）**：
   - `badness`、`ruff`、`just --fmt` 格式零差异；
   - `common/` 与 `volumes/` 零残留中间文件或越位 `.pdf`；
   - `main.log` 零 `LaTeX Error`、零未定义/重复引用、零 `Overfull \hbox` / `Overfull \vbox`、零 `Marginpar moved` 警告（注：`main.log` 末尾 `Package imakeidx Warning: Remember to run lualatex again` 为 `[noautomatic]` 配合 `latexmk` 外部调用 `upmendex` 的已知良性提示，无需理会）；
   - `main.ilg` 索引 `0 rejected, 0 warnings` 且条目数与 `main.idx` 完全一致，`main.ind` 真实匹配 `\item\textbf{A–Z}` 字母组（非空防静默失效且仅含单一不重复 `A–Z` 拼音字母组）；
   - 全仓 `.tex`/`.sty`（用 `(?<!\\)%` 剥离注释后）零空心句号 `。`、零传统 `\math**`、零手写裸 `\index{`、浮动体内零 `\origpage`、`\caption` 内零 `\gls{`/`\footnote`/`\transnote`、`terms.tex` 排序键零拉丁字母、正文与 `figures/fig*.tex` 零裸写卷内编号、零指向已建成章节的未解析 `\fwdref`（整卷完结时执行 `just check <vol> --strict` 强制待解析 `\fwdref` 归零）．
2. **人工与双盲审核必查项**：
   - 原书扫描页段落、公式编号、数表、图题、作者 `\footnote` 数量 1:1 对齐；
   - 审读 `build/tmp/volXX/main.ind` 确认新增汉字词条无多音字错位；
   - 渲染编译后 PDF 插图页与原书扫描页逐幅做视觉几何比对；
   - 更新根目录 `AGENTS.md` 当前章节进度．
