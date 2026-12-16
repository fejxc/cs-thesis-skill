---
name: thesis-writing-master
description: Use when planning, drafting, revising, or polishing any part of a Chinese CS Master's thesis (计算机硕士学位论文) for ZSTU (浙江理工大学) Word flow — storyline brainstorming (递进主线/科学问题), thesis title formulation (定题五铁律), master's outline (5-6章纯三级目录/四重镜像对齐), Chapter 1 intro (绪论双表/三段式/防查重), Chapter 2 related work (相关工作/同构✓✗双表/100%文献实查 verify_bib_references.py), method chapters X.1-X.2 (小论文改写/去黑话/盲审级数学自检), experiment chapters X.3-X.4 (脱敏/口径锁死/两段式小结), conclusion (总结与展望), and cross-chapter consistency audits. Figures go to thesis-figures-master; Word formatting/样式/三线表/图题/GB-T 7714 落地 via zstu-thesis-docx-skill. Master's-only (硕士), no PhD/LaTeX content.
---

# 浙理工计算机硕士学位论文写作总技能 (`thesis-writing-master`)

面向**浙江理工大学计算机硕士**学位论文全流程写作：主线头脑风暴 → 定题 → 定纲 → 各章撰写与打磨 → 全文一致性终检。**硕士专属**（2~3 项工作、5~6 章制），**Word 流程**（LaTeX 专属手段已全部剥离，排版落地交由 zstu-thesis-docx-skill）。

> **三条边界铁律**：
> 1. **配图归 `thesis-figures-master`**，Word 格式落地（样式/三线表/图题/公式编号/参考文献排版）归 `zstu-thesis-docx-skill`——本 skill 只管**内容、逻辑、口径与语体**；
> 2. **文献零编造**：任何写入论文的参考文献必须经 `scripts/verify_bib_references.py`（DBLP + arXiv + OpenAlex + Crossref）实查核验，模型凭记忆补写的文献一律禁止；
> 3. **口径单一事实源**：`论文标题.md` 与 `毕业论文框架.md`（定纲阶段产出）是全篇文字、图、表、目录的唯一权威口径，任何章节改词必须回写并全局同步。

---

## 一、阶段路由与验收门禁

按论文当前所处阶段选用对应工作流（禁止跳步：未定主线不定题，未定纲不写章）：

| 阶段 | 任务 | 核心产出 | 深度指引 |
|---|---|---|---|
| S0 主线头脑风暴 | 盘点 2~3 项小论文技术内核，构建无折返递进阶梯，双侧论证方法必要性，凝练关键科学问题 | `plan/thesis-overview.md` | `references/brainstorming-and-title.md` §一 |
| S1 论文定题 | 15~21 字（≤23 字）、单核统摄、大小同行术语排雷、总分咬合、英文题对齐 | `论文标题.md` | `references/brainstorming-and-title.md` §二 |
| S2 框架定纲 | 硕士 5 章制（2 项工作）或 6 章制（3 项工作），纯三级目录，四重镜像对齐 | `毕业论文框架.md` + `框架设计与材料依据.md` | `references/outline-and-mirror.md` + `templates/` |
| S3 研究总图 | —— 转 `thesis-figures-master` 工作流 A | `thesis-overview.pptx/.drawio` | — |
| S4 第 2 章 相关工作 | 摘要式过渡、任务驱动方法选型、同构 ✓/✗ 双表呼应、100% 文献实查 | 第 2 章 docx/草稿 + 核验后的 bib | `references/related-work-and-citations.md` |
| S5 第 1 章 绪论 | 背景五步走 + 同页双表、现状三段式、研究内容镜像三段式、结构安排一章一句防查重 | 第 1 章草稿 | `references/intro-writing-rules.md` |
| S6 各章配图 | —— 转 `thesis-figures-master` 工作流 B/C/D | 各章关键问题图/方法图/实验图 | — |
| S7 方法章 `X.1`/`X.2` | 小论文改写：单一命名、去冗余合理化、三步开篇因果、去黑话讲人话、数学 7 项自检 | 方法章草稿 | `references/method-chapter-rules.md` |
| S8 实验章 `X.3`/`X.4` | 脱敏、口径与 `X.2` 锁死、子节归组、真实数据图表、两段式本章小结 | 实验章草稿 | `references/experiment-chapter-rules.md` |
| S9 总结与摘要 + 终检 | 总结与展望（贡献凝练/局限/展望）、最后写中英文摘要、全文四重镜像一致性核查、浙理工格式核查 | 终稿 + 核查报告 | `references/consistency-and-defense.md` + `references/word-format-zstu.md` |

每阶段完成即对照 references 末尾的**验收门禁清单**逐项打勾，未过门禁不进入下一阶段。跨会话续作用 `scripts/init_thesis_plan.sh` 初始化的 `plan/` 目录保留主线决策。

---

## 二、十条跨章铁律（任何章节写作全程有效）

1. **单一命名锁死**：全篇（含图、表、摘要）只用定稿方法简称与中文全称，严禁小论文第二昵称残留；改词后 `grep` 全文（含 `毕业论文框架.md` 与已生成图的 JSON 配置）同步。
2. **删模块必合理化**：从小论文剥离前置/下游模块时，在 `X.2.1` 交代数据底座前提或将其定位为"评估探针"，并同步清洗方法总图——严禁文中删了图里还在。
3. **递进不折返**：章节顺序必须有单调递增的复杂度逻辑（假设逐步释放），每章方法通过"向左否决（为何不能用上章方法）+ 向右否决（为何不能直接上更重的方法）"双侧论证；严禁"任务演进 = 方法升级"的脆弱因果（方法选择由任务的数据结构、监督信号与反馈形态决定）。
4. **忠实引证**：文献 100% 实查（升级过时 arXiv 预印本、修正 `@article`/`@inproceedings` 错型、补全作者、剔除低质来源）；前沿实证结论忠实原文（不得"想当然"改写）；关键机制论断配"经典 + 前沿"双锚点文献。
5. **数学 7 项自检**（照抄小论文公式前必做）：张量维度验算（$D$ vs $V$）、显式损失掩码、条件前缀完备、分段式规范、防除零边界、正文/公式/图/伪代码四处记号对齐、符号宏可移植（Word 下用公式编辑器标准符号，不用冷门宏）。
6. **讲人话去黑话**：拆掉 80 字以上长定语堆砌；动机必写"正反状态对比 + 一句话点透"；图注直给机理结论而非复述画面；全文零 AI 腔（禁 `我们`/`赋能`/`颠覆性`/`悄然` 等词表，详见 `references/related-work-and-citations.md` §语体）。
7. **双表同构咬合**：绪论 `1.1` 任务特点表与方法特点表同页上下并置、共享 `✓/✗` 判别列；第 2 章双表与绪论同构呼应，单元格只写关键词短语不写长句。
8. **实验口径零穿帮**：`X.3` 与 `X.2` 逐项核对（剥离模块零残留、消融变体名与公式下标一致）；真实企业全面脱敏 + 合规脚注 + 全局 `grep` 验证 0 命中；公开数据集统一中性命名（不反复贴"合成"标签）。
9. **防查重双铁律**：外防——只学前人范本的结构节奏不复用原句（与参考文本无 ≥9 字非格式词连续重合）；内防——`1.4 结构安排`一章一句宏观概括，与 `1.3`/摘要无 ≥12 字连续重合。
10. **格式落地分工**：写作产物面向内容审阅；凡涉及字体字号、页边距、三线表、图题表题、公式编号、目录页码、GB/T 7714 排版——一律由 zstu-thesis-docx-skill 按浙理工《研究生学位论文模板2026年4月.doc》落地核查（规范速查见 `references/word-format-zstu.md`），最终以 `python3 scripts/check_zstu_format.py 论文.docx` 通过为准。

---

## 三、参考文献核验标准动作（写任何带引用的章节都要执行）

```bash
python3 scripts/verify_bib_references.py --bib refs.bib --tex 章节草稿.md --out bib_audit.json
```

四源交叉核验（DBLP / arXiv / OpenAlex / Crossref），六大排查：预印本升级、录用后标题变更、条目类型错标、年份与引用键错位、作者截断、低质/虚假文献。**未通过任一权威来源匹配的条目严禁写入**。GB/T 7714 避坑细节见 `references/related-work-and-citations.md` §四。

---

## 四、深度参考索引

| 文档 | 内容 |
|---|---|
| `references/brainstorming-and-title.md` | 七步头脑风暴、递进阶梯范式、双侧论证、科学问题凝练；定题五铁律与 6 维评分 |
| `references/outline-and-mirror.md` | 硕士 5/6 章制体例、纯三级目录、四重镜像对齐、双文档产出原则 |
| `references/intro-writing-rules.md` | 绪论八条铁律：背景五步走、双表、现状三段式、镜像三段式、防查重 |
| `references/related-work-and-citations.md` | 相关工作七条铁律、双表设计、语体规范、文献实查与 GB/T 7714 避坑 |
| `references/method-chapter-rules.md` | 方法章铁律、小论文改造范式、数学 7 项自检、"黑话→人话"改写对照库 |
| `references/experiment-chapter-rules.md` | 实验章铁律、骨架模板、脱敏规范、表格设计原则、两段式小结 |
| `references/consistency-and-defense.md` | 全文一致性核查清单、总结与展望写法、摘要收尾、盲审防御要点 |
| `references/word-format-zstu.md` | 浙理工格式速查（写作侧注意事项）与 zstu-thesis-docx-skill 分工 |
| `templates/master-outline-template.md` | 硕士 5/6 章纯三级目录模板（浙理工前置后置部分适配） |
| `templates/design-rationale-template.md` | 《框架设计与材料依据》模板 |

---

## 五、阶段验收总门禁（S9 终检）

- [ ] 四重镜像对齐：1.2 / 1.3 / 第 2 章 / 各方法章标题与 `毕业论文框架.md` 逐字一致
- [ ] 全篇单一方法命名，grep 无第二昵称残留
- [ ] 全部文献经四源实查通过，bib_audit 零可疑条目
- [ ] 数学公式 7 项自检全过；正文/图/表记号一致
- [ ] 实验章脱敏 grep 0 命中；图表数据与原始日志可对上
- [ ] 防查重双检（外 ≥9 字 / 内 ≥12 字连续重合）通过
- [ ] 中英文摘要最后定稿，与全文结论口径一致
- [ ] `check_zstu_format.py` 格式核查通过（配合 zstu-thesis-docx-skill）
