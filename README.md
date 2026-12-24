# 计算机硕士学位论文写作助手 — 浙理工 Word 版 (`cs-thesis-skill` fork)

> 本仓库是 [SiweiPro/cs-thesis-skill](https://github.com/SiweiPro/cs-thesis-skill)（v0.7.0）的**硕士定制 fork**，分支 `zstu-master-word`。
> 感谢上游作者边写博士论文边沉淀的实战技能体系——本 fork 在其基础上做了三类改造，使其贴合**计算机硕士学位论文 + 中文 Word 流程 + 浙江理工大学模板**的写作场景。

## 与上游的差异

| 改造 | 说明 |
|---|---|
| **仅硕士** | 聚焦硕士场景（2~3 项工作、5~6 章制），移除博士专属体量假设与 7 章制内容；硕博差异化表述收敛为硕士口径 |
| **Word 流程** | 写作类模块中的 LaTeX/Overleaf 专属手段（sidewaystable、wraptable、FloatBarrier、flushbottom 拼图质检、TeX Live 对标等）全部剥离，替换为 Word 等价建议；保留的写作铁律（口径锁死、脱敏、双表、三段式、防查重、数学自检、语体规范）与平台无关 |
| **三大总技能** | 聚合为 `thesis-writing-master`（写作全流程）+ `thesis-figures-master`（四类配图）+ `thesis-table-master`（学术表格设计与核查），规则深度下沉到各自 `references/` |
| **对接浙理工格式技能** | Word 格式落地（样式/三线表/图题/公式编号/GB-T 7714/格式核查）由 [zstu-thesis-docx-skill](https://github.com/fejxc/zstu-thesis-docx-skill)（浙理工《研究生学位论文模板2026年4月.doc》）承担，各技能分工明确互不越权 |

保留的上游资产：全部生成与校验脚本（`generate_thesis_overview.py`、`generate_chapter_problem_figure.py`、`method_pptx_toolkit.py`、`verify_bib_references.py`、`init_thesis_plan.sh`）、绘图 references（视觉规范/三骨架/三轨构建/视觉隐喻/OOXML 排雷/matplotlib 配方）、JSON 示例模板、规划目录模板。

## 三大技能

### `thesis-writing-master` — 写作全流程

| 阶段 | 内容 | 深度规则 |
|---|---|---|
| S0 主线头脑风暴 | 盘点 2~3 项小论文技术内核 → 无折返递进阶梯 → 双侧必要性论证 → 关键科学问题 | `references/brainstorming-and-title.md` §一 |
| S1 论文定题 | 15~21 字（≤23 字）、单核统摄、大小同行术语排雷、总分咬合、英文题对齐 | 同上 §二 |
| S2 框架定纲 | 硕士 5/6 章制、纯三级目录、四重镜像对齐、双文档产出（框架 md + 设计依据） | `references/outline-and-mirror.md` + `templates/` |
| S4 相关工作 | 任务—方法解耦、同构 ✓/✗ 双表、正式语体、100% 四源文献实查、GB/T 7714 避坑 | `references/related-work-and-citations.md` |
| S5 绪论 | 背景五步走 + 同页双表、现状三段式、研究内容镜像三段式、一章一句防查重 | `references/intro-writing-rules.md` |
| S7 方法章 | 小论文去冗余合理化、单一命名、数学 7 项自检、"黑话→人话"改写对照库 | `references/method-chapter-rules.md` |
| S8 实验章 | 口径与 X.2 锁死、企业脱敏、公开数据集中性表述、真实数据图表、两段式小结 | `references/experiment-chapter-rules.md` |
| S9 终检 | 总结与展望、摘要收尾、四重镜像一致性核对矩阵、盲审防御自查、格式收口 | `references/consistency-and-defense.md` + `references/word-format-zstu.md` |

### `thesis-figures-master` — 四类配图

| 工作流 | 图型 | 输出 | 脚本/规范 |
|---|---|---|---|
| A 研究总图 | 绪论总图 / 技术路线图（三层纵轴 + 递进红箭头） | 原生可编辑 `.pptx` + `.drawio` | `scripts/generate_thesis_overview.py` + JSON（硕士 3 列示例内置） |
| B 关键问题图 | 各章 `X.1` 配图（三骨架选型、视觉隐喻库、原图汉化） | `.pptx` → PDF/PNG | `scripts/generate_chapter_problem_figure.py` |
| C 方法框架图 | 各章 `X.2` 总图（三轨构建、宋体+Times 衬线统一、600 DPI STIX 公式） | `.pptx` → PDF/PNG | `scripts/method_pptx_toolkit.py`（audit/fix-fonts/render-latex/merge） |
| D 实验矢量图 | 曲线/柱状/气泡等结果图（真实数据驱动） | 300 DPI PNG、灰度 PNG、PDF、SVG、1:1 原生 PPTX | 三色板与共享图元；`skills/thesis-figures-master/scripts/audit_all_figures.py` 一键终审 |

![硕士论文研究总图示例](img/example-master-overview.png)

![关键问题配图示例](img/example-chapter-problem-2x3.png)

![方法框架图示例](img/example-chapter-method.png)

### `thesis-table-master` — 表格设计与核查

按研究问题选择[表格结构](skills/thesis-table-master/references/table-archetypes.md)，核对数据集、任务与指标术语、单位、比较条件、缺失值和引用。实验章参考 Word 分页、案例轨迹和消融图选型建议，表格格式遵循学校模板。

```bash
python3 skills/thesis-table-master/scripts/audit_markdown_tables.py chapter.md
```

默认检查管道表格的结构并提示精度或缺失标记问题。可用 `--max-cols` 与 `--max-note-chars` 设置项目提醒阈值。

## 阶段路由

```text
[S0] 头脑风暴 ─▶ [S1] 定题 ─▶ [S2] 定纲 ─▶ [S3] 研究总图(图A)
     ─▶ [S4] 第2章相关工作+文献实查 ─▶ [S5] 第1章绪论
     ─▶ [S6] 各章配图(图B/C/D)
     ─▶ [S7] 方法章 X.1–X.2 ─▶ [S8] 实验章 X.3–X.4
     ─▶ [S9] 总结/摘要/一致性终检 + 浙理工格式核查
```

每阶段门禁清单见 `plan-template/stage-gates.md`；写作产物中图表放占位标记，图由 `thesis-figures-master` 产出后插入 Word，格式由 `zstu-thesis-docx-skill` 落地核查。

## 安装（macOS / Linux）

```bash
# 1. 克隆本 fork
git clone -b zstu-master-word https://github.com/fejxc/cs-thesis-skill.git ~/.agents/repos/cs-thesis-skill

# 2. 符号链接到技能目录（按所用平台执行）
for target in ~/.agents/skills ~/.claude/skills ~/.copilot/skills; do
  mkdir -p "$target"
  for d in ~/.agents/repos/cs-thesis-skill/skills/*/; do
    ln -sfn "$d" "$target/$(basename "$d")"
  done
done
```

依赖：绘图脚本零依赖或仅 `python-pptx`（`pip install python-pptx`）；文献核验需可访问 DBLP/arXiv/OpenAlex/Crossref。

## 在论文项目中初始化规划目录

```bash
bash ~/.agents/repos/cs-thesis-skill/scripts/init_thesis_plan.sh /path/to/your-thesis
# 生成 plan/thesis-overview.md、plan/progress.md、plan/stage-gates.md 与 figures/
```

## 推荐对话触发示例

- **主线梳理**："我读研期间做了两篇工作（A、B），请用 `thesis-writing-master` 的 S0 帮我盘点内核、设计递增难度的研究主线，并提炼关键科学问题。"
- **定题**："导师说我题目帽子太大且超过 25 字，请用 `thesis-writing-master` 的 S1 做大小同行术语排雷，给出 4 个不超过 21 字的候选并做总分咬合测试。"
- **定纲**："总标题已锁定，请按硕士 6 章制纯三级目录重构大纲，并同步产出《框架设计与材料依据.md》。"
- **总图**："请读取我最新的 `毕业论文框架.md`，用 `thesis-figures-master` 工作流 A 生成原生可编辑的 `.pptx` 和 `.drawio` 研究总图。"
- **章节配图**："用工作流 B 给第 3 章 X.1 画关键问题图（骨架 A、深藏青哑光方框）；用工作流 C 构建第 3 章方法框架图（统一宋体+Times 衬线、600 DPI STIX 公式）；用工作流 D 把评测日志数据重绘成中文矢量图。"
- **写章**："用 `thesis-writing-master` 的 S7 把这篇小论文改写成第 3 章 X.1/X.2：删次要枝节聚焦主因、统一命名、按数学 7 项自检查公式、把黑话改成人话。"
- **实验章**："用 S8 撰写 X.3/X.4：与 X.2 口径锁死、企业名脱敏、主实验合表、基线文献全部实查升级。"
- **终检**："用 S9 做四重镜像一致性核对，输出核对矩阵，然后跑 `check_zstu_format.py` 收口格式。"

## 仓库目录结构

```text
cs-thesis-skill/
├── README.md / README_EN.md
├── SKILL.md / AGENTS.md / CLAUDE.md / GEMINI.md   # 平台入口与路由（fork 版）
├── skills/
│   ├── thesis-writing-master/              # 写作全流程总技能（S0–S9）
│   │   ├── SKILL.md
│   │   ├── references/                     # 8 份深度规则文档
│   │   └── templates/                      # 硕士目录模板 + 设计依据模板
│   ├── thesis-table-master/                # 表型、表达与排版参考及 Markdown 检查脚本
│   └── thesis-figures-master/              # 绘图总技能（工作流 A–D）
│       ├── SKILL.md
│       ├── references/                     # 视觉规范/骨架/三轨/隐喻/OOXML/matplotlib 配方
│       └── templates/                      # 总图/关键问题图/方法图 JSON 示例
├── scripts/                                # 上游脚本全保留
│   ├── init_thesis_plan.sh
│   ├── generate_thesis_overview.py
│   ├── generate_chapter_problem_figure.py
│   ├── method_pptx_toolkit.py
│   ├── verify_bib_references.py
│   ├── check_intro_quality.py              # 通用文本体检（Word 流程可选用）
│   └── check_skill_integrity.py
├── templates/                              # 顶层 JSON 示例（与 figures/templates 同步）
├── plan-template/                          # 论文项目规划模板（S0–S9 门禁版）
└── img/                                    # 示例图
```

## 维护

论文项目的配图终审命令：

```bash
python3 skills/thesis-figures-master/scripts/audit_all_figures.py --root /path/to/thesis/figures
```

该命令生成 4×5 全图拼图，并检查字号、源文件去噪、色相、成品配套文件和 PPTX OOXML 结构。

```bash
python3 scripts/check_skill_integrity.py   # 结构与引用完整性校验
```

- 修改技能后同步更新 `SKILL.md`、`AGENTS.md`、`README.md`、`CHANGELOG.md`；
- 上游（[SiweiPro/cs-thesis-skill](https://github.com/SiweiPro/cs-thesis-skill)）后续新增模块（如摘要润色、模拟盲审）可 cherry-pick 到本 fork，按"仅硕士 + Word 流程"口径适配；
- 未合并的上游 LaTeX 专属经验保留在 git 历史，需要时可回溯。

## 致谢与参考

- 全部实战规则与脚本源自 [SiweiPro/cs-thesis-skill](https://github.com/SiweiPro/cs-thesis-skill)（MIT），本 fork 为面向硕士 Word 流程的改造版；
- 浙理工格式落地依赖 [fejxc/zstu-thesis-docx-skill](https://github.com/fejxc/zstu-thesis-docx-skill)（MIT）；
- 项目架构参考 [Norman-bury/research-writing-skill](https://github.com/Norman-bury/research-writing-skill)。

## License

[MIT](LICENSE)
