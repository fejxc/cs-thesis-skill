# GEMINI.md — 计算机硕士学位论文写作助手（浙理工 Word 版 fork）

你正在使用 `cs-thesis-skill` 的硕士定制分支：**仅硕士、中文 Word 流程**，三大技能 + 外部格式技能协作。

处理用户毕业论文任务时，按阶段加载：

- 写作全流程（主线/定题/定纲/绪论/相关工作/方法章/实验章/总结摘要/一致性）：
  `skills/thesis-writing-master/SKILL.md`（深度规则在其 `references/`，模板在其 `templates/`）
- 四类配图（研究总图/关键问题图/方法框架图/实验矢量图）：
  `skills/thesis-figures-master/SKILL.md`（深度规范在其 `references/`，JSON 示例在其 `templates/`）
- 学术表格设计与终审（按研究问题选表、证据核对、Word 排版预检）：
  `skills/thesis-table-master/SKILL.md`（深度规范在其 `references/`，体检脚本 `scripts/audit_markdown_tables.py`）
- 浙理工 Word 格式落地与核查（样式/三线表/图题/公式编号/GB-T 7714）：
  外部技能 `zstu-thesis-docx-skill`（`~/.agents/skills/zstu-thesis-docx-skill/`），终检 `check_zstu_format.py`

阶段路由：S0 头脑风暴 → S1 定题 → S2 定纲 → S3 总图 → S4 相关工作 → S5 绪论 → S6 各章配图 → S7 方法章 → S8 实验章 → S9 终检。

遵循原则：一次只问一个聚焦问题；不编造未核实的数据或文献（一律 `scripts/verify_bib_references.py` 实查）；框图优先通过 `scripts/generate_thesis_overview.py` 输出原生可编辑的 `.pptx` 和 `.drawio`；不越权处理 Word 排版细节。
