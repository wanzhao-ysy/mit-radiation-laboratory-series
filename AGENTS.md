# MIT Radiation Laboratory Series — Agent Entry Guide

本仓库为《麻省理工学院辐射实验室丛书》（*MIT Radiation Laboratory Series*，共 28 卷，1947–1953）的中文全文译校、国际单位制（SI）改写与 `LuaLaTeX` 矢量重排 Monorepo．

## 1. 首要必读规范（唯一权威规范源）

任何从零接手本仓库的 Agent，在编写、审校、绘图或执行修改前，**必须完整阅读**仓库内规范技能文件：

- `.agents/skills/mit-radlab-series/SKILL.md`

切勿在系统全局目录另建重复副本；后续若新增约定，统一维护于上述 `SKILL.md`．

## 2. 当前精确进度与下一目标（每完结一章同步更新本节）

- **`vol00`（第零册）**：已完结（扉页、丛书编委会、28 卷总目、杜布里奇《丛书总序》）．
- **`vol01`（第 1 卷《雷达系统工程》，原版扫描底本 `PDF/Vol.01 - Radar System Engineering.pdf`，无内置书签，**扫描 PDF 页码 = 原书正文阿拉伯页码 + 18**）**：
  - **全卷已正式封板完结**（全卷 536 页、17 章正编 + 索引、43 项 `\chapterpart` 完整入目入书签，已完成跨章视觉分层/SI 标尺/术语/数表/页码与 152 分片第三方独立逐页复审清零，通过加固版 `just check 01 --strict` 零错误、零 Overfull、零 `Marginpar moved`、零待解析前向引用与零 AutoCorrect 告警）：前辅文（扉页、1947 版权页与执笔作者、丛书总序、本卷序言、目录）、**第 1 章《绪论》**（`chapters/ch01.tex`，原书 pp. 1–17）、**第 2 章《雷达方程》**（`chapters/ch02.tex`，原书 pp. 18–62）、**第 3 章《雷达目标的特性》**（`chapters/ch03.tex`，原书 pp. 63–115）、**第 4 章《脉冲雷达的局限性》**（`chapters/ch04.tex`，原书 pp. 116–126）、**第 5 章《连续波雷达系统》**（`chapters/ch05.tex`，原书 pp. 127–159）、**第 6 章《雷达数据的采集与显示》**（`chapters/ch06.tex`，原书 pp. 160–212）、**第 7 章《雷达数据的运用》**（`chapters/ch07.tex`，原书 pp. 213–242）、**第 8 章《雷达信标》**（`chapters/ch08.tex`，原书 pp. 243–270）、**第 9 章《天线、扫描器与稳定》**（`chapters/ch09.tex`，原书 pp. 271–319）、**第 10 章《磁控管与脉冲发生器》**（`chapters/ch10.tex`，原书 pp. 320–390）、**第 11 章《射频元件》**（`chapters/ch11.tex`，原书 pp. 391–432）、**第 12 章《接收系统——雷达接收机》**（`chapters/ch12.tex`，原书 pp. 433–474）、**第 13 章《接收系统——显示器》**（`chapters/ch13.tex`，原书 pp. 475–554）、**第 14 章《雷达主电源》**（`chapters/ch14.tex`，原书 pp. 555–587）、**第 15 章《雷达系统设计实例》**（`chapters/ch15.tex`，原书 pp. 588–625）、**第 16 章《动目标显示》**（`chapters/ch16.tex`，原书 pp. 626–679）、**第 17 章《雷达中继》**（`chapters/ch17.tex`，原书 pp. 680–736，实质正文 pp. 680–735，p. 736 为原书索引前空白偶数页）．
  - **下一待推进里程碑**：开启 **第 2 卷 *Radar Aids to Navigation*（《雷达助航设备》）** 骨架搭建与第 1 章译校（`volumes/vol02/`）．
- **`vol02`–`vol28`**：待开始．

## 3. 权限红线（违反即视为错误）

- **只读与零污染目录**：
  - `PDF/`（28 卷 1999 CD-ROM 原版扫描底本）与 `Samples/` **绝对只读，严禁写入、覆盖或删除**；
  - `common/` 与 `volumes/volXX/` **仅存放纯源码与入库插图**，严禁留存任何编译中间文件（`.aux`/`.log`/`.idx`/`.ind`/`.synctex.gz`、编译产物 `.pdf` 或子目录 `.latexmkrc`），渲染扫描页 PNG 与临时验算脚本一律置于系统临时目录、Agent `scratch/` 或 `build/tmp/scratch/`．
- **5 类必须先向用户请示确认、严禁擅自执行的动作**：
  1. **原书疑似印刷错误/漏印标号/公式笔误/数值矛盾**：严禁静默修正，须先列出卷次、原书页码、原貌与依据请示用户；
  2. **历史实拍照片（如雷达荧光屏照片、实验装置照片）或复杂三维机械/电子管结构图**：须先提出具体处理方案并获用户确认；
  3. **派发任何 Subagent 前**：必须先向用户确认编写与审核所使用的模型名称（严禁静默使用 `inherit`）；
  4. **扩展工具链或宏包**：修改 `common/radlab.sty` 引入新宏包/新 TikZ 库，或通过 `uv add` 新增 Python 依赖；
  5. **Git 提交与推送**：仅在用户明确指令时执行 `git commit` / `git push`（仓库保持 `private`，未经指示严禁改为 `public`）．

## 4. 常用命令速查

```powershell
just fmt          # 全仓格式化：实心句号归一化 (fmt_tex.py) + badness + ruff + just --fmt
just build 01     # 自动前置执行 fmt 与 emblem，隔离编译 vol01 并输出 build/vol01.pdf
just build-all    # 编译徽章与全部已建分册至 build/volXX.pdf
just check        # 格式检查 + 编译日志/Overfull/索引分组/裸编号与前向引用门禁（可传 01 或 01 --strict）
just bundle       # 合并全部已编译分册生成第 30 个总集 build/mit-radiation-laboratory-series.pdf
just clean        # 清理整个 build/ 目录
```
