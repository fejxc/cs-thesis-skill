# AGENTS.md — 计算机硕士学位论文写作助手（浙理工 Word 版 fork）

本仓库为 [SiweiPro/cs-thesis-skill](https://github.com/SiweiPro/cs-thesis-skill) 的硕士定制 fork（分支 `zstu-master-word`）：**仅硕士**（2~3 项工作、5~6 章制）、**中文 Word 流程**（LaTeX 手段已剥离）、写作与绘图各合并为一个总技能、对接 `zstu-thesis-docx-skill` 做浙理工格式落地。

当用户提出毕业论文规划、定题、定纲、章节写作、配图或格式核查需求时，按下方路由加载对应技能执行。

## 技能清单

| 技能 | 路径 | 用途 |
|------|------|------|
| `thesis-writing-master` | `skills/thesis-writing-master/SKILL.md` | 写作全流程总技能：S0 头脑风暴（递进主线/科学问题/盲审防御）→ S1 定题（五铁律/术语排雷）→ S2 定纲（硕士 5/6 章制、纯三级、四重镜像）→ S4 相关工作（同构双表、100% 文献实查 `verify_bib_references.py`）→ S5 绪论（五步走/双表/三段式/防查重）→ S7 方法章（小论文改造/数学 7 项自检/去黑话）→ S8 实验章（脱敏/口径锁死/两段式小结）→ S9 总结、摘要与全文一致性终检。深度规则在 `references/`，模板在 `templates/` |
| `thesis-figures-master` | `skills/thesis-figures-master/SKILL.md` | 绘图总技能：A 研究总图（JSON → 原生可编辑 `.pptx`/`.drawio`，`generate_thesis_overview.py`）；B 关键问题图（三骨架/视觉隐喻/原图汉化）；C 方法框架图（三轨构建/衬线统一/OOXML 保真，`method_pptx_toolkit.py`）；D 实验矢量图（matplotlib 宋体+Times+STIX 配方，四类防碰撞） |

## 执行规则

1. **未完成前序确认不跳步**：未对齐研究主线前不直接生成目录或总图；未定纲前不写章；
2. **严格口径一致**：生成/更新总图与任何章节前，必须读取最新 `论文标题.md` / `毕业论文框架.md` 逐字核对；
3. **可编辑优先**：框图一律原生 `.pptx`/`.drawio`，严禁只输出带文字的静态位图；
4. **文献零编造**：引用必须过 `scripts/verify_bib_references.py`（DBLP/arXiv/OpenAlex/Crossref）；
5. **格式分工**：写作与绘图不越权处理字体/样式/题注——插入与核查由 `zstu-thesis-docx-skill`（`~/.agents/skills/zstu-thesis-docx-skill/`）按浙理工模板执行，终检 `check_zstu_format.py`；
6. **维护校验**：修改任何 skill 后运行 `python3 scripts/check_skill_integrity.py`，并同步本文件、`SKILL.md`、`README.md`、`CHANGELOG.md`。

## 论文项目初始化

```bash
bash <repo>/scripts/init_thesis_plan.sh /path/to/your-thesis
```
