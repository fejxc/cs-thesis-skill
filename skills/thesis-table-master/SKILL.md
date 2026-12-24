---
name: thesis-table-master
description: Design, revise and audit tables for Chinese CS Master's theses (硕士论文表格设计、数据比较、表题表注、Markdown 体检与 Word 排版预检). Choose the structure by research question, preserve evidence and adapt to the target template.
---

# 硕士论文表格设计与核查

适用于新建表格、精简已有表格、核对表文一致性及 Word 排版前检查。先看读者要从表里查什么、比较什么，再决定行列。沿用论文已有术语和学校模板，按任务选用下面的步骤。

## 选结构

- 先用一句话写出这张表要回答的问题。只有一个结论、也不需要查数时，一句话可能就够了。需要看趋势时可配图，需要核对具体值时保留表格。
- 从 `references/table-archetypes.md` 选择相近结构。按论证需要决定章节位置、表数和行列数。相近实验沿用相同列序，研究问题不同的章节可以采用不同表型。
- 让一行代表同一类对象，一列表示同一种属性。先确定比较条件，再决定并列、分组或拆表。排序可依据流程、类别、时间或指标，避免按预期结论筛选行。

## 保留证据

- 核对来源、样本范围、统计单位、分母、指标方向和精度。来源或条件不明时标出待核项，保留原始值。示例占位符只用于草稿。
- 区分零值、缺测、未报告和不适用。保留解释结果所需的区间、波动、负结果和来源。仅在条件可比且有依据时标最优或显著性。
- 表题概括对象与条件，表头标清变量与单位，表注解释缩写、符号和必要例外。正文说明关键差异及其适用范围。常见改法见 `references/ai-table-antipatterns.md`。

## 检查与交付

已有 Markdown 时可从仓库根目录运行以下命令，支持多个文件。

```bash
python3 skills/thesis-table-master/scripts/audit_markdown_tables.py chapter.md
```

脚本识别带分隔行的管道表格。列数错位或缺少数据行报错，精度差异和未解释的缺失标记提示复核。仅在有明确要求时设置 `--max-cols` 和 `--max-note-chars`，超限仅提醒。退出码 0 表示无结构错误，1 表示存在结构错误，2 表示输入错误。核对识别数量，复杂合并表头、HTML 表和图片表需单独查看。

- 新建或改表时给出可复用的表格及必要表注。若拆表或移动数据，说明去向，核对改前改后的数值、单位、引用和正文结论。
- 只做审查时按表题或行号列出问题、影响和建议，区分确定错误与待核事项。
- 排版前查阅 `references/word-table-layout-spec.md`。浙理工 Word 样式、题注与终检交给 `zstu-thesis-docx-skill`。脚本无法验证数据真实性或最终分页。
