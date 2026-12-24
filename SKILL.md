---
name: cs-thesis-skill
description: Use when planning, structuring, titling, writing, diagramming, or designing/auditing tables for a Chinese CS Master's thesis (计算机硕士学位论文) in the ZSTU Word flow (浙江理工大学) — routes to thesis-writing-master (主线/定题/定纲/各章写作/文献核验/一致性), thesis-figures-master (总图/关键问题图/方法图/实验矢量图), and thesis-table-master (表格设计/数据与表注核对/Word 排版预检). Master's-only fork; Word formatting lands via zstu-thesis-docx-skill.
---

# 计算机硕士学位论文写作助手 — 浙理工 Word 版 (`cs-thesis-skill` fork)

> **本仓库为 [SiweiPro/cs-thesis-skill](https://github.com/SiweiPro/cs-thesis-skill) 的硕士定制 fork**：
> - 只保留**硕士**场景（2~3 项工作、5~6 章制），移除全部博士专属内容与体量假设；
> - 写作类模块从 LaTeX/Overleaf 流程改造为**中文 Word 流程**（LaTeX 专属手段已剥离为等价 Word 建议）；
> - 聚合为三大总技能（写作 + 配图 + 表格），并对接 [zstu-thesis-docx-skill](https://github.com/fejxc/zstu-thesis-docx-skill)（浙理工格式落地与核查）。
> 上游新增模块可按需 cherry-pick 回本 fork。

## 三大技能

| 技能 | 路径 | 职责 |
|------|------|------|
| `thesis-writing-master` | `skills/thesis-writing-master/SKILL.md` | **写作全流程**：S0 主线头脑风暴 → S1 定题 → S2 定纲（纯三级目录/四重镜像）→ S4 相关工作与文献实查 → S5 绪论 → S7 方法章（X.1–X.2）→ S8 实验章（数据集/任务/指标术语、Word 表图分页、案例轨迹与消融呈现）→ S9 总结/摘要/全文一致性终检 |
| `thesis-figures-master` | `skills/thesis-figures-master/SKILL.md` | **四类配图**：A 研究总图、B 关键问题图、C 方法框架图、D 实验矢量图；严格三色板、1:1 原生 PPTX 与自动终审门禁，对接浙理工图题/编号规范 |
| `thesis-table-master` | `skills/thesis-table-master/SKILL.md` | 按研究问题选表，核对数据与表注，预检 Word 排版。Markdown 结构检查见 `skills/thesis-table-master/scripts/audit_markdown_tables.py` |

**格式落地**：样式/三线表/图题/公式编号/GB-T 7714 排版与核查由 **zstu-thesis-docx-skill**（`~/.agents/skills/zstu-thesis-docx-skill/`）执行，最终以 `python3 scripts/check_zstu_format.py 论文.docx` 通过为准。

## 阶段路由（写作顺序，禁跳步）

```text
[S0] thesis-writing-master 头脑风暴 ─▶ [S1] 定题 ─▶ [S2] 定纲 ─▶ [S3] thesis-figures-master 研究总图
     ─▶ [S4] 第2章相关工作+文献实查 ─▶ [S5] 第1章绪论
     ─▶ [S6] thesis-figures-master 各章配图（B/C/D）
     ─▶ [S7] 方法章 X.1–X.2 ─▶ [S8] 实验章 X.3–X.4 ─▶ [S9] 总结/摘要/一致性终检 + zstu 格式核查
```

各阶段验收门禁见 `skills/thesis-writing-master/references/` 各文档末节与 `plan-template/stage-gates.md`。

## 核心原则

1. **主线先于成文**：先打通 2~3 项子工作的递进逻辑与双侧必要性论证，绝不做小论文生硬拼接；
2. **盲审视角前置**：大小同行双视角排雷（标题歧义、概念越界、维度错位、方法演进谬误）；
3. **口径全仓唯一**：`论文标题.md` 与 `毕业论文框架.md` 是唯一口径源，正文、图（含 JSON 配置）、目录三处零偏差同步；
4. **图表原生可编辑**：框图一律 `.pptx`/`.drawio` 矢量源文件，实验图 matplotlib 矢量 PDF，拒绝带文字位图；
5. **文献零编造**：全部引用经 `scripts/verify_bib_references.py` 四源实查；
6. **格式分工**：写作管内容，绘图管图源，zstu-thesis-docx-skill 管落地——互不越权。

## 论文项目初始化

```bash
bash <repo>/scripts/init_thesis_plan.sh /path/to/your-thesis
# 生成 plan/thesis-overview.md、plan/progress.md、plan/stage-gates.md 与 figures/
```

## 维护

- 结构与引用完整性校验：`python3 scripts/check_skill_integrity.py`
- 修改 skill 后同步更新本文件、`AGENTS.md`、`README.md` 与 `CHANGELOG.md`
