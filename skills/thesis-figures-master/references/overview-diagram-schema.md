# 毕业论文总图 JSON 配置规范 (`diagram-schema.md`)

`scripts/generate_thesis_overview.py` 通过一份结构化 JSON 文件同步生成原生可编辑 `.pptx` 与 `.drawio` 总图，支持 **2、3 或 4 项核心研究内容**（自动适配硕士与博士论文列数和列宽）。

## 字段说明

```json
{
  "title": "论文中文总标题（建议 ≤ 23 字）",
  "subtitle": "可选：极简一句副标或核心研究目标（不需要可留空字符串 \"\"）",
  "show_chapter_badge": false,
  "tier_labels": {
    "stages": "任务阶梯",
    "challenges": "核心挑战",
    "contents": "研究内容"
  },
  "works": [
    {
      "index_label": "研究内容一",
      "chapter_tag": "第3章",
      "stage_title": "第一阶：任务阶段短称",
      "stage_sub": "极简特征短语（可选，≤14字）",
      "challenge": "直击痛点的关键科学问题或核心挑战（建议 18～34 字）",
      "content_title": "严格对齐目录的研究内容标题（建议精简或逐字）",
      "modules": [
        "核心机制/模块一名称（对齐 X.2.3）",
        "核心机制/模块二名称（对齐 X.2.4）",
        "核心机制/模块三名称（对齐 X.2.5）"
      ],
      "outcome_tag": "可选底部产出/能力短语（≤14字）"
    }
  ],
  "transitions": [
    {
      "from_label": "前一阶特征",
      "to_label": "后一阶特征",
      "arrow_note": "升维"
    }
  ]
}
```

## 约束说明

1. `works` 数组长度支持 `2`、`3` 或 `4`；
2. `transitions` 数组长度应为 `len(works) - 1`，描述每相邻两列之间的递进跃迁；若省略则只绘制递进箭头不显示文字标签；
3. `modules` 建议每列保持相同数量（通常为 `3` 个），以保证各列卡片在横向上严格齐平、视觉最平衡；
4. `show_chapter_badge` 默认为 `false`（纯研究内容视角，适合绪论总图与答辩汇报）；设为 `true` 时会在列头附带 `chapter_tag`（如 `第3章`）。
5. 下标支持：在 `.pptx` 中，字符串里使用 `_{sub}`（例如 `π_{θ}`）会自动渲染为标准数学下标。
