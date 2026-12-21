---
name: thesis-figures-master
description: Use when creating any figure for a Chinese CS Master's thesis (硕士学位论文配图) — thesis master overview diagram (研究总图), per-chapter problem figures (X.1 关键问题配图), method framework figures (X.2 方法框架图), and experiment result charts (X.3 实验矢量图/matplotlib 重绘). Enforces editable-first native .pptx/.drawio outputs, unified Songti SC + Times New Roman serif style, desaturated academic palette, strict navy/teal/brick palette, 1:1 native PPTX export and automated figure audit gates, and ZSTU (浙江理工大学) Word insertion specs (图题 11磅宋体居中、按章编号、分图 (a)(b)(c)) via zstu-thesis-docx-skill integration.
---

# 硕士学位论文配图总技能 (`thesis-figures-master`)

面向**计算机硕士**学位论文的四类配图一站式生成：研究总图、章节关键问题图、方法框架图、实验结果图。输出**原生可编辑矢量源文件**（`.pptx` / `.drawio` / matplotlib 矢量 PDF），并对接浙理工 Word 论文插入规范。

> **三条核心铁律**：
> 1. **可编辑优先**：严禁用带文字的 AI 位图（PNG/JPG）交差。框图必须输出原生可编辑 `.pptx`（PowerPoint/Keynote/WPS 通用）或 `.drawio`；实验图输出 300 DPI PNG、PDF、SVG 与 1:1 原生可编辑 PPTX。改一个词只需 10 秒，不用重画。
> 2. **口径零偏差**：图中每个研究内容名、模块名必须从定稿的 `论文标题.md` / `毕业论文框架.md`（或 thesis-writing-master 产出的同名文档）逐字读取，绝不擅自改词、漏字或乱加缩写。
> 3. **全篇一套设计语言**：四类图共享藏青、青绿、砖红三色板和统一字体规范；共享图元优先从 `scripts/_shared/visual_primitives.py` 调用。

---

## 一、四类图选型路由

| 用户要画的图 | 对应工作流 | 输出格式 | 核心脚本 |
|---|---|---|---|
| 绪论研究内容总图 / 技术路线图 | 工作流 A | `.pptx` + `.drawio` | `scripts/generate_thesis_overview.py` |
| 各章 `X.1 关键问题` 配图 | 工作流 B | `.pptx`（→PDF/PNG） | `scripts/generate_chapter_problem_figure.py` |
| 各章 `X.2 方法框架` 总图 | 工作流 C | `.pptx`（→PDF/PNG） | `scripts/method_pptx_toolkit.py` + 手工构建 |
| 各章 `X.3` 实验结果图（曲线/柱状/气泡） | 工作流 D | matplotlib 矢量 PDF + PNG | 直接写 matplotlib 脚本（配方见 references） |

**全局字体规范（四类图统一）**：
- 中文：`Songti SC`（macOS；Windows 用 `SimSun`）——与正文宋体一致，衬线学术质感；
- 英文与数字：`Times New Roman`；
- matplotlib 数学公式：`mathtext.fontset = "stix"`，`pdf.fonttype = 42`（嵌入 TrueType，拒绝 Type 3 锯齿）；
- 禁止无衬线体（PingFang/微软雅黑/黑体）出现在方法图与实验图中与公式混排——这是"廉价 PPT 感"的头号来源（总图黑体类除外，见工作流 A）。

### 三色板和视觉去噪

- 彩色色相只使用藏青（`#1F4E79` 系）、青绿（`#216E65` 系）、砖红（`#9E3A34` 系）。白、正文墨色、灰色结构线与低饱和中性底板不计作第四色相。禁止单图加入紫、粉、亮橙、荧光绿等色相。
- 多曲线、多柱系列同时用颜色、线型（`-` / `--` / `-.` / `:`）和标记（`o` / `s` / `^` / `D`）区分，并输出灰度图检查可读性。
- 架构图只表达逻辑分层、核心职责、数据流和边界协议。图面禁止出现端口号、裸 URL/API 路径、函数名、源码文件名、`TODO`、`TBD` 或 `FIXME`。
- 禁止用嵌套空矩形承载长句。优先使用向量条、倒排索引、分布曲线、相似度矩阵、Top-K 排序条、迷你柱状图和锁/剔除徽章等共享图元，将文字压缩成短标签。

### 字号、字体与数学标记

- 绘图源码显式字号的中位数必须 `>= 8.0 pt`，最小值必须 `>= 7.0 pt`。模块标题建议 10.0–11.4 pt。终审脚本会扫描源码字号与 PPTX 原生文字字号。
- `Songti SC` 缺字规避：禁止项目符号 `•`（U+2022）和范围短横 `–`（U+2013）。项目列表用 `·`（U+00B7）或原生 `Circle` 图元；范围用 `~` 或 ASCII `-`。
- Matplotlib Mathtext 用 `\leq` 表示小于等于，禁用 `\le`。公式统一 `mathtext.fontset = "stix"`。每次构建收集告警，交付要求 `WARNINGS: 0`。
- 字号放大后重新检查长行宽度、柱条数值、图例间距和边距，做到源码扫描与逐图视觉复核双闭环。

---

## 二、工作流 A：毕业论文研究总图（绪论 + 开题/答辩 PPT 复用）

### 标准三层纵轴架构
自上而下：`顶栏（总标题/研究目标）` → `任务阶梯（阶段胶囊 + 列间递进红箭头）` → `核心挑战（与下方研究内容 1 对 1 对齐）` → `研究内容与核心模块（每列 3 个子模块卡片，对应 X.2 核心小节）`。硕士 2~3 列（2~3 项工作），博士 3~4 列——**本 skill 面向硕士，默认 2~3 列**。

### 生成步骤
1. **锁定口径**：读取定稿标题与目录，确认每列四要素：`阶段短称`、`核心挑战`（18~34 字）、`研究内容标题`（与目录逐字一致）、`3 个核心子模块`（对齐 X.2.3/X.2.4/X.2.5）；确认列间 `递进过渡短语`（如 `单模态 → 多模态`）。
2. **写 JSON 配置**（schema 详见 `references/overview-diagram-schema.md`），模板示例：`templates/example-master-3works.json`（3 列硕士）、2 项工作删至 2 列即可。
3. **一键生成**：
   ```bash
   python3 scripts/generate_thesis_overview.py \
     --config figures/thesis-overview.json \
     --pptx figures/thesis-overview.pptx \
     --drawio figures/thesis-overview.drawio
   ```
   `.drawio` 零依赖；`.pptx` 需 `python-pptx`。`.pptx` 可用 Keynote/PowerPoint/WPS 直接微调。
4. **导出与自检**：导出高分辨率 PNG/PDF 后逐项检查（详细规范见 `references/overview-visual-spec.md`）：
   - 同行齐平：各列对应行 Y 坐标严格对齐；
   - 无文字溢出折行、箭头齐全方向正确；
   - **A4 印刷测试**：缩至 15 cm 宽时中位字号 ≥8.0 pt、最小字号 ≥7.0 pt，文本仍可辨；
   - 口径核验：与目录逐字一致；
   - 全部对象原生可编辑、无默认阴影、无卡通图标。

---

## 三、工作流 B：各章关键问题配图（`X.1`）

### 先选骨架，再动笔（严禁一套模板套全篇）
本章论证结构决定视觉骨架，三大骨架详见 `references/problem-figure-layouts.md`：
- **骨架 A `2×3` 矛盾–解法对称矩阵**：两个并列痛点 + 传统方法失效 + 本文双机制（最经典）；
- **骨架 B 三栏演化流**：现有范式 → 关键瓶颈 → 本文范式突破；
- **骨架 C 双难点双机制自绘**：无现成原图时，用几何视觉隐喻代替文字（隐喻库见 `references/problem-figure-metaphors-and-palette.md`）。

### 三条硬规矩
1. **极简"图 + 词组"**：单图 ≤6 个主体模块；词组 2~6 字，严禁大段文字与公式堆砌。
2. **原图汉化优先于另起炉灶**：本章若有已发表英文论文 Intro 图，优先整图汉化复用（矢量源优先，保留原图逻辑与符号），高频误译排查与汉化 4 步法见 `references/problem-figure-metaphors-and-palette.md` 第二节。
3. **哑光深调方框**：结构标题方框用低饱和纯色（首选学术深藏青 `#143270`），禁高饱和荧光与默认阴影；macOS PowerPoint 白字必须显式 `bold=True`。

---

## 四、工作流 C：各章方法框架图（`X.2`）

### 先定轨道，再构建（三轨差异化，详见 `references/method-figure-three-tracks.md`）
| 轨道 | 场景 | 策略 |
|---|---|---|
| A 原图精译 | 已发表小论文有英文 `.pptx` 源图 | 保留布局与符号，学术汉化 + 嵌入论文 `X.2.x` 模块名 |
| B 风格继承 | 在上一章方法上做核心扩展 | 100% 复用前章色板/线宽/箭头，删非贡献模块、放大核心贡献 |
| C 原创重构 | 新增工作或原图不适用 | 强数据流、低文字密度的视觉叙事，微缩元件库消灭文字墙 |

### 质感四条底线
1. **衬线统一**：中文 `Songti SC` + 英文/符号 `Times New Roman`，三阶字号字重（面板标题 14–16 pt 加粗 / 模块框 11.5–13 pt 加粗同级一致 / 小标签 9–10.5 pt）；
2. **模块名与目录同频**：面板标题直接用 `毕业论文框架.md` 中 `X.2.x` 正式模块名；
3. **线宽箭头全册一致**：主流程 1.5 pt + 三角大箭帽，辅助 1.0–1.25 pt；跨图图标从同一 `.pptx` 提取复用；
4. **OOXML 缩放保真**（缩放英文原图时必读 `references/method-figure-three-tracks.md` 与 `references/pptx-ooxml-pitfalls.md`）：保留 `<a:schemeClr>` 主题分层色、显式缩放隐式线宽与箭帽、中文图例中轴重排、清理 `<mc:AlternateContent>` 残影。

---

## 五、工作流 D：实验结果矢量图（`X.3`，matplotlib）

**你（PopAgent）直接写 matplotlib 脚本**，数据从用户评测日志/CSV 读真实数值。完整配方与四类防碰撞规范见 `references/matplotlib-vector-recipe.md`，要点：

```python
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["pdf.fonttype"] = 42
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["mathtext.fontset"] = "stix"
# 中文: font_manager.FontProperties(family="Songti SC")，避免写死本机字体文件路径
# 英文: family="Times New Roman"
```

- 统一三色板：藏青 `#1F4E79` 系 / 青绿 `#216E65` 系 / 砖红 `#9E3A34` 系；彩色色相之外只用白、墨色和中性灰；
- 共享图例圆角白底框置顶居中，不遮挡数据区；
- 四类高频碰撞（气泡图例压边 / 参考线穿字 / 双 y 轴曲线重叠 / 双基线标签相撞）按参考文档精准配方消除；
- 逐图同时导出 `preview.png`（300 DPI）、`preview_gray.png`、同名 PDF、SVG 和 PPTX。使用 `scripts/_shared/mpl_to_pptx.py` 的 `export_figure_to_pptx(fig, ax, out_path, slide_width_in=16.0)` 按同一组 Matplotlib artist 的坐标与字号生成原生可编辑 PPTX；PPTX 不得另画近似版式。
- 对每个 PPTX 运行 `python3 scripts/method_pptx_toolkit.py audit --pptx <file>`，要求 `[OK]`、`order_err=0`、`PingFang=0`。Mathtext 公式按当前实现以高分辨率透明 PNG 嵌入，其内容不能作为 PPT 原生文字编辑。
- 构建日志须 `WARNINGS: 0`。逐张将预览缩至 1500 px 宽 JPEG 检查，修复文字贴边、图例碰撞和数值重叠。宽高比大于 2.5 时，在项目 README 标注 Word 建议按 100% 版心满宽排版。

### 内置共享模块

- `scripts/_shared/visual_primitives.py` 提供三色板和机制图元。
- `scripts/_shared/pptx_ooxml_builder.py` 提供 OOXML 原生形状与文字构建器，默认使用随模块提供的 `blank_native_shell.pptx`。
- `scripts/_shared/mpl_to_pptx.py` 将支持的矩形、椭圆、路径、线和文本按 1:1 映射为 PowerPoint 原生对象。
- 依赖 `matplotlib`、`numpy`、`Pillow` 与 `lxml`。将 `skills/thesis-figures-master/scripts` 加入 `PYTHONPATH` 后，从 `_shared` 导入。

---

## 六、插入浙理工 Word 论文（对接 zstu-thesis-docx-skill）

图源文件定稿导出后，插入 `.docx` 的规范由 **zstu-thesis-docx-skill** 负责（其格式依据为浙理工《研究生学位论文模板2026年4月.doc》）。导出与插入约定：

1. **导出规格**：框图经 PowerPoint/Keynote 导出原生矢量 PDF（或 300 DPI PNG）；实验图 matplotlib 直接出 300 DPI PNG 或 PDF；
2. **图题规范（由 zstu-thesis-docx-skill 落地）**：图随文后、按章编号（`图3.1`）、图序与图题间空 2 字符、置于图下方居中，图题 11 磅宋体/Times New Roman，段前 6 磅段后 12 磅单倍行距；分图用 `(a)(b)(c)` 并配分图图题——**因此画分图时务必预留分图题空间，子图间距均匀**；
3. **题注用 SEQ 域、交叉引用用 REF 域**：插入 docx 后不得转为纯文本（zstu-thesis-docx-skill 的铁律）；
4. **分辨率底线**：位图 ≥300 DPI；缩印 A4 后最小字号等效 ≥6.5 pt（对应源图 10.5 pt @16:9 画布）。

---

## 七、一键终审和六项硬门禁

从论文项目图目录运行：

```bash
python3 /path/to/cs-thesis-skill/skills/thesis-figures-master/scripts/audit_all_figures.py \
  --root /path/to/thesis/figures
```

脚本检查源代码和 PPTX 原生文字的字号、端口/URL/源码文件名/TODO 去噪正则、HSV 三色相一致性、PNG 的灰度/PDF/SVG/PPTX 配套文件、全图 4×5 拼图，以及每个 PPTX 的 OOXML 审计。位图内文字仍需人工视觉复核。超过 20 张图时分多页生成 4×5 拼图，写入 `figures/_audit/`。任一自动门禁失败会返回非零状态码。

- [ ] **零告警**：构建脚本输出 `WARNINGS: 0`，没有缺字或 Mathtext 告警。
- [ ] **字号分布**：每张图中位字号 `>= 8.0 pt`，最小字号 `>= 7.0 pt`。
- [ ] **去噪**：图脚本与图内可见文本中端口号、裸 URL/API、源码文件名、`TODO/TBD/FIXME` 命中数为 0。
- [ ] **三色相**：全图仅使用藏青、青绿和砖红彩色色相，HSV 扫描通过；4×5 拼图全览通过。
- [ ] **交付和 PPTX**：每图配齐 300 DPI PNG、灰度 PNG、PDF、SVG、同名原生 PPTX；所有 PPTX 审计输出 `[OK]`、`order_err=0`、`PingFang=0`。
- [ ] **防压边**：1500 px 预览逐张检查文字贴边、图例碰撞与数值重叠；宽高比 `>2.5` 时 README 说明 Word 按 100% 版心满宽排版。

## 八、阶段验收门禁

- [ ] 已读取定稿目录，图内文字与论文口径零偏差，全角括号 `（...）` 与措辞规范统一
- [ ] 框图已产出原生可编辑 `.pptx` / `.drawio` 源文件（JSON 配置存档，便于一键重生成）
- [ ] 实验图基于真实数据，脚本与数据来源可追溯，编译输出 0 缺字告警
- [ ] 全篇图共享严格三色板和近黑墨水（`#1A1A1A`），跨章视觉一致
- [ ] 拓扑与粒度验收：跨层箭头无错指、旁路箭头浅灰虚线弱化、总图各章粒度对称无孤立局部指标
- [ ] 渲染 PNG + 灰度图（`convert("L")`）双检通过：对齐 / 溢出 / 无划字斜线 / 微缩图示缩至 14.6–15 cm A4 版心仍可辨 / 无阴影无卡通
- [ ] 插入 Word 后图题编号、字体、间距符合浙理工模板（由 zstu-thesis-docx-skill 核查通过）
