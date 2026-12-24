# AGENTS.md — 计算机硕士学位论文写作助手（浙理工 Word 版 fork）

本仓库为 [SiweiPro/cs-thesis-skill](https://github.com/SiweiPro/cs-thesis-skill) 的硕士定制 fork（分支 `zstu-master-word`）：**仅硕士**（2~3 项工作、5~6 章制）、**中文 Word 流程**（LaTeX 手段已剥离）、按写作、配图和表格分为三个总技能、对接 `zstu-thesis-docx-skill` 做浙理工格式落地。

当用户提出毕业论文规划、定题、定纲、章节写作、配图、表格或格式核查需求时，按下方路由加载对应技能执行。

## 技能清单

| 技能 | 路径 | 用途 |
|------|------|------|
| `thesis-writing-master` | `skills/thesis-writing-master/SKILL.md` | 写作全流程总技能：S0 头脑风暴（递进主线/科学问题/盲审防御）→ S1 定题（五铁律/术语排雷）→ S2 定纲（硕士 5/6 章制、纯三级、四重镜像）→ S4 相关工作（同构双表、100% 文献实查 `verify_bib_references.py`）→ S5 绪论（五步走/双表/三段式/防查重）→ S7 方法章（小论文改造/数学 7 项自检/去黑话）→ S8 实验章（脱敏/口径锁死/两段式小结）→ S9 总结、摘要与全文一致性终检。深度规则在 `references/`，模板在 `templates/` |
| `thesis-figures-master` | `skills/thesis-figures-master/SKILL.md` | 绘图总技能：A 研究总图；B 关键问题图；C 方法框架图；D 实验矢量图；统一藏青/青绿/砖红色板、共享图元、1:1 原生 PPTX 导出及 `skills/thesis-figures-master/scripts/audit_all_figures.py` 六项终审门禁 |
| `thesis-table-master` | `skills/thesis-table-master/SKILL.md` | 按研究问题选表，核对数据与表注，预检 Word 排版。Markdown 结构检查见 `skills/thesis-table-master/scripts/audit_markdown_tables.py` |

## 执行规则

1. **未完成前序确认不跳步**：未对齐研究主线前不直接生成目录或总图；未定纲前不写章；
2. **严格口径一致**：生成/更新总图与任何章节前，必须读取最新 `论文标题.md` / `毕业论文框架.md` 逐字核对；
3. **可编辑优先**：框图一律原生 `.pptx`/`.drawio`，实验图同步导出 1:1 原生 `.pptx`；严禁只输出带文字的静态位图；
4. **文献零编造**：引用必须过 `scripts/verify_bib_references.py`（DBLP/arXiv/OpenAlex/Crossref）；
5. **格式分工**：写作与绘图不越权处理字体/样式/题注——插入与核查由 `zstu-thesis-docx-skill`（`~/.agents/skills/zstu-thesis-docx-skill/`）按浙理工模板执行，终检 `check_zstu_format.py`；
6. **维护校验**：修改任何 skill 后运行 `python3 scripts/check_skill_integrity.py`，并同步本文件、`SKILL.md`、`README.md`、`CHANGELOG.md`。

## 论文项目初始化

```bash
bash <repo>/scripts/init_thesis_plan.sh /path/to/your-thesis
```
