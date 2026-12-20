# 麻省理工学院辐射实验室丛书

<p align="center">
  中文 | <a href="./README.en.md">English</a>
</p>

《麻省理工学院辐射实验室丛书》（*MIT Radiation Laboratory Series*，共 28 卷，路易斯·里德努尔［Louis N. Ridenour］总主编，McGraw-Hill，1947–1953）中文重排本仓库．

## 项目说明

- **底本与译注**：基于 1947–1953 年原版全套 28 卷逐卷翻译与校订，保留原书页码对照及勘误说明．
- **排版引擎**：基于 `LuaLaTeX` 与 `ctexbook` 文档类构建，保持简洁克制的原生学术专著版式．
- **正文字体**：中文采用 CTeX 开源饮水字体（`yinshui`），英文（西文）采用 `New Computer Modern` 正文字体．
- **数学排版**：采用 `unicode-math` 进行原生 OpenType 数学排版，数学字体选用 `New Computer Modern Math`．
- **国际单位制**：全书物理量、公式与数表统一改写为国际单位制（SI），使用 `siunitx` 规范排印．
- **引用与索引**：提供完整章节目录与书签，基于 `zref-clever` 实现章节、公式与图表跳转引用，使用 `imakeidx` 与 `upmendex` 自动生成书末索引．
- **图形重绘**：书中电路原理图、系统框图与数据曲线均重新绘制为矢量图形．

## 丛书卷目

| 卷号 | 中文书名 | 原版书名 | 主编 / 著者 | 状态 |
| :---: | :--- | :--- | :--- | :---: |
| 1 | 雷达系统工程 | *Radar System Engineering* | 路易斯·里德努尔（Louis N. Ridenour） | 待开始 |
| 2 | 雷达助航设备 | *Radar Aids to Navigation* | 约翰·霍尔（John S. Hall） | 待开始 |
| 3 | 雷达信标 | *Radar Beacons* | 亚瑟·罗伯茨（Arthur Roberts） | 待开始 |
| 4 | 罗兰远距导航系统 | *LORAN: Long Range Navigation* | 约翰·皮尔斯（J. A. Pierce）、亚历山大·麦肯齐（A. A. McKenzie）、理查德·伍德沃德（R. H. Woodward） | 待开始 |
| 5 | 脉冲发生器 | *Pulse Generators* | 诺里斯·格拉索（G. N. Glasoe）、让·勒巴克（J. V. Lebacqz） | 待开始 |
| 6 | 微波磁控管 | *Microwave Magnetrons* | 乔治·柯林斯（George B. Collins） | 待开始 |
| 7 | 速调管与微波三极管 | *Klystrons and Microwave Triodes* | 唐纳德·汉密尔顿（Donald R. Hamilton）、朱利安·尼普（Julian K. Knipp）、霍纳·库珀（J. B. Horner Kuper） | 待开始 |
| 8 | 微波电路原理 | *Principles of Microwave Circuits* | 卡罗尔·蒙哥马利（C. G. Montgomery）、罗伯特·迪克（R. H. Dicke）、爱德华·珀塞尔（E. M. Purcell） | 待开始 |
| 9 | 微波传输电路 | *Microwave Transmission Circuits* | 乔治·拉根（George L. Ragan） | 待开始 |
| 10 | 波导手册 | *Waveguide Handbook* | 内森·马库维茨（N. Marcuvitz） | 待开始 |
| 11 | 微波测量技术 | *Technique of Microwave Measurements* | 卡罗尔·蒙哥马利（Carol G. Montgomery） | 待开始 |
| 12 | 微波天线理论与设计 | *Microwave Antenna Theory and Design* | 塞缪尔·西尔弗（Samuel Silver） | 待开始 |
| 13 | 短无线电波的传播 | *Propagation of Short Radio Waves* | 唐纳德·克尔（Donald E. Kerr） | 待开始 |
| 14 | 微波双工器 | *Microwave Duplexers* | 路易斯·斯穆林（Louis D. Smullin）、卡罗尔·蒙哥马利（Carol G. Montgomery） | 待开始 |
| 15 | 晶体整流器 | *Crystal Rectifiers* | 亨利·托里（Henry C. Torrey）、查尔斯·惠特默（Charles A. Whitmer） | 待开始 |
| 16 | 微波混频器 | *Microwave Mixers* | 罗伯特·庞德（Robert V. Pound） | 待开始 |
| 17 | 元器件手册 | *Components Handbook* | 约翰·布莱克本（John F. Blackburn） | 待开始 |
| 18 | 真空管放大器 | *Vacuum Tube Amplifiers* | 小乔治·瓦利（George E. Valley, Jr.）、亨利·沃尔曼（Henry Wallman） | 待开始 |
| 19 | 波形电路 | *Waveforms* | 布里顿·钱斯（Britton Chance）、弗农·休斯（Vernon Hughes）、爱德华·麦克尼科尔（Edward F. MacNichol, Jr.）、戴维·塞尔（David Sayre）、弗雷德里克·威廉姆斯（Frederic C. Williams） | 待开始 |
| 20 | 电子时间测量 | *Electronic Time Measurements* | 布里顿·钱斯（Britton Chance）、罗伯特·哈尔西泽（Robert I. Hulsizer）、爱德华·麦克尼科尔（Edward F. MacNichol, Jr.）、弗雷德里克·威廉姆斯（Frederic C. Williams） | 待开始 |
| 21 | 电子仪器 | *Electronic Instruments* | 小伊万·格林伍德（Ivan A. Greenwood, Jr.）、小万斯·霍尔德姆（J. Vance Holdam, Jr.）、小邓肯·麦克雷（Duncan Macrae, Jr.） | 待开始 |
| 22 | 阴极射线管显示器 | *Cathode Ray Tube Displays* | 西奥多·索勒（Theodore Soller）、默尔·斯塔尔（Merle A. Starr）、小乔治·瓦利（George E. Valley, Jr.） | 待开始 |
| 23 | 微波接收机 | *Microwave Receivers* | 斯坦利·范沃里斯（S. N. Van Voorhis） | 待开始 |
| 24 | 阈信号 | *Threshold Signals* | 詹姆斯·劳森（James L. Lawson）、乔治·乌伦贝克（George E. Uhlenbeck） | 待开始 |
| 25 | 伺服机构理论 | *Theory of Servomechanisms* | 休伯特·詹姆斯（Hubert M. James）、纳撒尼尔·尼科尔斯（Nathaniel B. Nichols）、拉尔夫·菲利普斯（Ralph S. Phillips） | 待开始 |
| 26 | 雷达扫描器与天线罩 | *Radar Scanners and Radomes* | 威洛比·卡迪（W. M. Cady）、迈克尔·卡雷利茨（M. B. Karelitz）、路易斯·特纳（Louis A. Turner） | 待开始 |
| 27 | 计算机构与连杆机构 | *Computing Mechanisms and Linkages* | 安东宁·斯沃博达（Antonín Svoboda） | 待开始 |
| 28 | 总索引 | *Index* | 基思·亨尼（Keith Henney） | 待开始 |
