# Changelog

All notable changes to `cs-thesis-skill` will be documented in this file.

## [zstu-master-word] - 2026-12-24

### Adapted upstream v0.7.3 experiment-writing improvements for Word
- Clarified the distinction between evaluation datasets, tasks, and metrics, and added concise Chinese group-header and acronym guidance.
- Added evidence-based case-trace table advice, Word page-fit and continuation guidance, and ablation chart selection by the number of measured variants.
- Added a four-configuration ablation chart option when both single-module variants, the baseline, and the complete method have measured results.
- Kept punctuation cleanup contextual and omitted LaTeX-only `[t!]` float instructions and fixed column-width ratios.

## [zstu-master-word] - 2026-12-24

### Added thesis-table-master
- Added reusable table structures, evidence review and template-based Word layout guidance.
- Added Markdown checks for numbered and unnumbered pipe tables with optional column and note length warnings.

## [zstu-master-word] - 2026-12-21

### Added figure export and blind-review audit gates
- Added the strict navy/teal/brick palette, architecture-diagram noise exclusions, median font-size `>=8.0 pt` and minimum `>=7.0 pt`, Songti SC glyph restrictions (`•` and `–` avoided), and Mathtext `\leq` guidance to `thesis-figures-master`.
- Bundled shared visual primitives, native OOXML PPTX builder, a blank single-slide PPTX shell, and the 1:1 Matplotlib-to-PPTX exporter under `skills/thesis-figures-master/scripts/_shared/`. Removed thesis-specific font and template paths.
- Added `skills/thesis-figures-master/scripts/audit_all_figures.py` for font distributions, source noise markers, HSV hue consistency, grayscale/PDF/SVG/PPTX companion files, 4x5 contact sheets, and batch PPTX audits.
- Updated project documentation and reference notices so earlier multi-palette examples do not override the current three-hue standard.

## [zstu-master-word] - 2026-12-21

### Upgraded `thesis-figures-master` (domain-agnostic design system absorbed from `figo-site` / `PaperHarness`)
- **Added `references/figo-design-system.md`**: unified, domain-agnostic visual standard across all CS areas — 4 exact palettes (`studio-pastel` 4-depth ramp, `okabe-ito`, `tol-muted`, `ggsci-npg`) with 70% white-mix pastel fills + near-black `#11161D`/`#222222` ink; 4 CS-domain visual-motif lookup tables (Agent/NLP/IR, Generative/Optimization, Vision/Multimodal/3D, AI4Science/Graph/Systems); layout/orthogonal-arrow/proportion rules; "spec-first + no-empty-boxes" 4-part AI blueprint & English→Chinese draft prompt templates; and general blind-review topology + A4 print + grayscale `convert("L")` QA gates.
- **`references/overview-visual-spec.md` & `references/method-figure-three-tracks.md`**: removed thesis-specific examples, cross-referenced `figo-design-system.md`, and added concise domain-agnostic motif rows (layered blocks/binary mask, grouped bar/residual ratio, corner `×` drop badge, proportional fusion bars).
- **`references/matplotlib-vector-recipe.md`**: added `Songti SC` missing en-dash `–` (`U+2013`) glyph warning fix (use ASCII `-`).
- **`SKILL.md`**: linked `figo-design-system.md` and tightened acceptance gate (full-width punctuation, 0 glyph warnings, near-black ink, topology & granularity symmetry, grayscale B&W print verification).

## [zstu-master-word] - 2026-12-19

### Synced from upstream `v0.7.1` & `v0.7.2` (adapted for Master's + Chinese Word flow)
- **`skills/thesis-writing-master/references/experiment-chapter-rules.md`**:
  - Added unreproducible-task pruning & reverse `X.2` cleanup rule (sync `X.2.1` / `X.2.5` + outline when dropping private industrial tasks).
  - Added Word-adapted table layout tips: portrait full-width tinted group-banner rows for `>20`-row main tables (avoiding landscape clipping), single-page twin Case Study trajectory table packing (eliminating half-page blanks / orphan `X.4` pages), and adaptive column widths / lighter separators.
  - Added **四维文字精修与"僵尸行"清零诊所** (4-point terminology cleanup, blogism & `呈……态势` removal, AI mechanical-counting cleanup, plain-Chinese anti-compression clinics including full-range-first & offline data-quality contrast, zero-line-growth case captions, and `≤8`-char short-tail orphan sweeping).
- **`skills/thesis-figures-master/references/matplotlib-vector-recipe.md`**:
  - Upgraded matplotlib CJK fallback to `font_manager.fontManager.addfont(SONGTI_PATH)` + `font.family = ["Times New Roman", "Songti SC"]`, with a `matplotlib 3.7` `$...$` + CJK mixing pitfall warning.
  - Added source-figure faithful replication checklist (bar offsets, dataset-label typos, `np.random` RNG call order) and standalone modifiable Python archive convention.
  - Added backbone-paired robustness color coding + markerless translucent dashed baselines.
  - Upgraded ablation bar chart collision recipe to strictly symmetric centered `xlim(-0.85, n - 1 + 0.85)`, `bar_w = 0.84`, and external right-aligned white-bbox reference labels.
- **Intentionally omitted (PhD/LaTeX-only)**: `sidewaystable` / `tabularx` TeX templates, `tectonic`, Overleaf `.textLayer` / Uppy / `Clear cache and recompile` rules, and upstream version-manifest bumps.

## [0.7.0] - 2026-12-16

### Added
- **Skill 10: `thesis-experiment-writing`** — Complete core method-chapter performance evaluation (`X.3 性能验证`) and chapter summary (`X.4 本章小结`) drafting, table engineering, vector chart re-plotting, and page-fill visual QA workflow (`skills/thesis-experiment-writing/`):
  - **Cross-section terminology lock, enterprise anonymization & neutral public-dataset framing** (`references/exp-structure-and-tables.md`): guarantees zero leakage of auxiliary modules stripped in `X.2`, repairs legacy plotting-script notation typos (`MTF_MLP → MTA_MLP`, `NTP → NTeP`), enforces full platform/corporate anonymization paired with a formal privacy compliance footnote, standardizes neutral "公开数据集" naming without undermining reproducibility claims, and syncs any section title/order updates across `.tex`, section roadmap prose, and the thesis outline.
  - **Unified multi-dataset landscape `sidewaystable` & LaTeX table pitfall immunity**: merges private + public evaluation tables into one clean 14-column landscape `sidewaystable` (`表 X-4`) with shaded bold best, underlined second-best, and red absolute-gain summary rows; fixes `ulem` `\ul{...}` crashes on `$...$` math cells (via `\underline`), prevents `colortbl` `\rowcolor` from erasing `\multirow{2}` headers (via `\multirow{-2}` on row 2), and eliminates `\texttt` subscript nesting errors & narrow-column micro-wraps.
  - **Academic serif vector chart re-plotting & Case Study `.pptx` localization** (`references/vector-charts-and-page-qa.md`): re-plots exact real numerical data from raw scripts into 300 DPI `Songti SC + Times New Roman` + STIX vector PDFs with 4 battle-tested multi-subplot collision-prevention recipes (bubble-scale clearance, right-margin white-pill reference labels, dual-`y` `ylim` separation, staggered dual-baseline badges); localizes Case Study `.pptx` working copies without touching originals under strict ECMA-376 `<a:rPr>` ordering + PowerPoint/Ghostscript vector cropping.
  - **Live multi-API baseline citation upgrades, `\FloatBarrier` float locking & contact-sheet `\flushbottom` QA**: live-verifies all added baselines/benchmarks/backbones via Crossref/DBLP/OpenAlex and upgrades stale arXiv preprints to formal proceedings; locks multi-figure subsections with `\FloatBarrier`; renders multi-page contact sheets to expose and eliminate hidden `\flushbottom` mid-page stretched whitespace gaps via subtle figure-width & paragraph balancing, followed by `<4-char` short-tail sweeping and Overleaf Pull-Before-Push sync.
- Registered Stage 10 (`thesis-experiment-writing`) and upgraded version to **v0.7.0** across `README.md`, `README_EN.md`, `SKILL.md`, `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `skills/using-cs-thesis/SKILL.md`, `scripts/check_skill_integrity.py`, `.claude-plugin/plugin.json`, and `.cursor-plugin/plugin.json`.

## [0.6.0] - 2026-12-13

### Added
- **Skill 9: `thesis-method-writing`** — Complete core method-chapter drafting & publication-grade polishing workflow (`X.1 关键问题` + `X.2 核心方法阐述`) distilled across all four CS PhD method chapters (`skills/thesis-method-writing/`):
  - **Single-method naming, core-cause pruning & cross-chapter terminology sync**: bans secondary paper nicknames in `X.1`/figures, prunes secondary low-level engineering artifacts to center each chapter cleanly on 1–2 structural causes (with cross-chapter `grep` & synchronization back to Chapter 2 Related Work), enforces a 3-step chapter opening causal flow (`complex tasks with concept-anchored cites → scale/horizon constraint forcing architectural shift → ladder positioning`), de-duplicates baseline examples (2–3 non-repeated works) with explicit exploration-challenge bridges, maintains faithful empirical-claim phrasing, and anchors off-policy bias / normalization-skew claims with live-verified classic + frontier citations.
  - **Small-paper de-redundancy & evaluation-probe framing** (`references/method-prose-and-math-qa.md`): industrial data-warehouse pre-existing summary texts + frozen `Tokenizer` justification and downstream evaluation-probe boundaries synchronized with targeted slide-only method-diagram updates.
  - **Full-width horizontal banners + `wraptable` task comparison layout & OOXML scaling fidelity** (`references/latex-tables-floats-and-figs.md`): replaces cramped side-by-side `minipage` figure–table pairs with full-width horizontal banners (`~2.0:1`–`2.7:1`, parenthetical clutter stripped) paired with right-aligned `wraptable` task comparisons (forbidding `"Chapter X vs Chapter Y"` headers and cell parentheticals); preserves `<a:schemeClr>` + `lumMod`/`lumOff` theme colors, scales implicit `<a:ln>` widths & downsizes `w="lg"` connector arrowheads to `w="sm"`, rebalances centered Chinese legends, locks cross-figure terminology, unwraps `<mc:AlternateContent>` ghosts, and performs SHA-256-safe multi-chapter PPTX merging + PowerPoint → Ghostscript vector PDF cropping.
  - **7-point blind-review math audit & "Speak Human" anti-jargon rewrite clinic**: parallel `\begin{definition}` formalization (`定义 X.1–X.3`), tensor-dimension checks, explicit on-policy loss masks $M_{i,j}$ inside RL objectives, complete within-step token prefixes $y_{i,<j}$, Bernoulli-gated hybrid sampling, self-generated entropy scope & $\delta$ zero-division guards, portable standard LaTeX math macros (`\not\preceq` over font-specific `\npreceq`), contrast-driven mechanism explanations, and concrete plain-language rewrite clinics across `X.1`, `X.2.2`, `X.2.3`, and `X.2.5` (e.g., distilling distributed training constraints into two clear operational rules).
  - **Compact single-line tables, flush equation numbers, zero-wrap Chinese `algorithm2e` & PDF widow sweeping**: `\small` + `tblBlue!85` single-line tables with widened `\texttt` columns, flush `(X.Y)` numbering for wide `aligned`/`argmax` formulas, anti-blockage floats, automated PDF text-layer sweeping of `<4-char` tails, page-top colon widows (`：$` such as `续性：`), and 2–3 char algorithm wraps, plus strict Overleaf Pull-Before-Push (including post-relogin sync) and typo/rate-limit safeguards.
- Registered Stage 9 (`thesis-method-writing`) and upgraded version to **v0.6.0** across `README.md`, `README_EN.md`, `SKILL.md`, `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `skills/using-cs-thesis/SKILL.md`, `.claude-plugin/plugin.json`, and `.cursor-plugin/plugin.json`.

## [0.5.0] - 2026-12-10

### Added
- **Skill 8: `thesis-intro-writing`** — End-to-end Chapter 1 Introduction (`第1章 绪论`) drafting, diagram/table integration, plain-language polishing, anti-plagiarism roadmap condensation, and PDF/Overleaf layout QA (`skills/thesis-intro-writing/`):
  - **5-section doctoral architecture & color-coded twin tables** (`references/section-architecture-and-prose.md`): structured 5-step `1.1` narrative with orthogonal task classification, citation anchoring, same-page color-mapped twin tables (`\cellcolor` + `hhline` + aligned `✓/✗` discriminant columns), separate task–method alignment reasoning, and native PPT/Keynote → vector PDF `sidewaysfigure` 2D complexity-progression diagramming (`1.2.1`).
  - **Concise 3-paragraph challenge subsections & plain-language contribution rewrites**: enforces high-level introduction-style `1.2.x` challenge sections (`macro trends → two core limitations tied to figure → single-sentence challenge + figure`), bold-underlined acronym letter highlighting (`\textbf{\underline{...}}`) on first method mentions in `1.3.x`, and a concrete "jargon wall → plain academic prose" rewrite clinic that translates dense multi-clause method descriptions into clear step-by-step mechanisms.
  - **Anti-plagiarism `1.4` roadmap, PDF line-budget tuning & Overleaf TeX Live alignment** (`references/anti-plagiarism-and-layout-qa.md`): 1-sentence-per-chapter roadmap design preventing both external template overlap (`<9` chars) and internal self-repetition (`<12` chars), 33-CJK-char/line visual polish eliminating 1–7 char short tail lines and sparse trailing pages, and Overleaf TeX Live version compatibility checks (`ctexpatch`, `gbt7714`, `Recompile from scratch`).
  - **Reusable Chapter 1 linter `scripts/check_intro_quality.py`**: zero-dependency Python CLI auditing prose formality, readability/overlong clauses, raster vs. vector figure hygiene, `1.3.x` acronym highlighting, and both internal & reference-thesis n-gram overlap checks.
- Registered Stage 8 (`thesis-intro-writing`) across `using-cs-thesis`, `SKILL.md`, `README.md`, `README_EN.md`, `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `scripts/check_skill_integrity.py`, and plugin manifests (`0.5.0`).

## [0.4.1] - 2026-12-08

### Improved
- **Skill 7 (`thesis-related-work`) & `scripts/verify_bib_references.py`** — Hardened doctoral Related Work prose, layout, and Overleaf co-editing discipline from real thesis polishing iterations:
  - **Author/Method-as-Subject citation rule**: bans `文献\cite{...}` as grammatical agent (`由文献[x]提出`), requiring `<Surname> 等人\cite{...}` (disambiguating shared surnames with initials) or direct method names.
  - **Subtle limitation-only subsection closings**: subsections (`2.1`–`2.k`) conclude with 1–2 objective limitation sentences without explicit self-promoting `"本文在第 X 章提出…"` bridges, keeping cross-chapter synthesis cleanly in `2.6 本章小结`.
  - **Uniform 3-sentence section opening formula**: standardizes topic-section (`2.2`–`2.k`) openings (`real-world scenario & data form → core long-horizon/modeling need → two-subsection roadmap`), eliminating defensive self-justification paragraphs.
  - **Full-term parallel naming & anti-short-tail-line visual polish**: enforces consistent full-qualifier task enumeration across chapters and tightens 2–8 character loose paragraph tail lines during PDF visual QA.
  - **Overleaf pull-before-push co-editing rule**: always reload & pull latest Overleaf `.tex` before editing, preserving 100% of user manual edits before incremental upload and XeLaTeX recompile verification.
  - Added `--check-prose` automated linter to `scripts/verify_bib_references.py` catching first-person pronouns, `文献\cite`, colloquialisms/AI clichés, and explicit subsection self-promotion.

## [0.4.0] - 2026-12-04

### Added
- **Skill 7: `thesis-related-work`** — Chapter 2 Related Work drafting, Chapter 1 paired task–method table design, and 100% live multi-API citation verification workflow (`skills/thesis-related-work/`):
  - First-principles task–method decoupling & Twin-Table Isomorphism (`references/twin-table-and-style.md`): separates task complexity progression from method selection; provides pure-keyword, zero-prose LaTeX templates for paired Chapter 1 tables (`Table 1-1: Task Characteristics` + `Table 1-2: Foundational Method Characteristics`) sharing identical `✓/✗` discriminant columns with generous spacing (`\arraystretch{1.18}`, `\tabcolsep=7pt`, `\addlinespace[4pt]`), full Chinese names without chapter numbers or English acronym clutter, and abstract-style Chapter 2 transitions.
  - Formal impersonal doctoral prose discipline: eliminates first-person pronouns (`我们`/`笔者`), colloquialisms, prompt-leak phrasing, and AI clichés, while enforcing gentle, varied 1–2 sentence limitations at the end of every subsection bridging naturally to thesis method chapters.
  - Reusable live citation verifier `scripts/verify_bib_references.py` & GB/T 7714 checklist (`references/citation-verification-and-latex.md`): audits all `.bib` entries against DBLP, arXiv, and OpenAlex APIs for real existence, formal conference/journal venue upgrades from stale preprints, `@inproceedings` vs. `@article` typing, full author completeness, citation-key year consistency, `.tex` cross-checks, and compile-after-every-edit PDF visual QA + Overleaf sync.
- Updated `using-cs-thesis` entry router, `check_skill_integrity.py`, plugin manifests (`0.4.0`), and cross-platform docs to register Stage 7.

## [0.3.0] - 2026-12-04

### Added
- **Skill 6: `thesis-chapter-method-figure`** — Per-chapter `X.2` core method architecture diagram creation, localization, harmonization, and OOXML quality-assurance workflow (`skills/thesis-chapter-method-figure/`):
  - Three-track construction strategy (`references/three-track-design-and-style.md`): Track A (faithful localization + TOC module-name alignment of source paper `.pptx` figures), Track B (pixel-level style inheritance + contribution-proportional layout amplification), and Track C (SOTA paradigm survey / user-sketch pictorial redesign + cross-figure icon consistency).
  - Academic serif typography discipline (`Songti SC` / `SimSun` + `Times New Roman`, strict 3-tier sizing) to prevent post-translation "generic slide" quality loss, plus a pictorial-first visual vocabulary eliminating prose walls.
  - Deep PPTX/OOXML engineering & rescue playbook (`references/ooxml-pitfalls-and-qa.md`): strict ECMA-376 `<a:rPr>` child order (`latin → ea → cs` preventing PowerPoint from silently stripping Chinese serif fonts), `<mc:AlternateContent>` English fallback unwrapping, 600 DPI `stix` LaTeX formula rendering, 7-point custom polygon arrows, atomic temp-file saving + ZIP CRC-32 / PIL verification against concurrent PowerPoint lock corruption, and SHA-256 slide locking.
  - Reusable CLI & Python toolkit `scripts/method_pptx_toolkit.py` (`audit`, `fix-fonts`, `render-latex`, `extract-slide`, `merge`, `demo`), generic CS template `templates/example-chapter-method.json`, and rendered preview `img/example-chapter-method.png`.
- Updated `using-cs-thesis` entry router, `check_skill_integrity.py`, plugin manifests (`0.3.0`), and cross-platform docs to register Stage 6.

## [0.2.0] - 2026-12-01

### Added
- **Skill 5: `thesis-chapter-problem-figure`** — Per-chapter `X.1` key-problem figure design and generation workflow (`skills/thesis-chapter-problem-figure/`):
  - 3 battle-tested layout patterns (`references/layout-patterns.md`): `2×3` Contradiction–Solution Matrix, 3-Column Paradigm Shift Flow, and Dual-Bottleneck Vector Canvas.
  - Picture + minimal phrase visual metaphor toolkit, faithful source-paper Chinese localization checklist, and matte academic box palette guide (`references/visual-metaphors-and-palette.md`).
  - Native editable generator `scripts/generate_chapter_problem_figure.py` supporting dual editable outputs (main `.pptx` + standalone sub-figure `mid_results.pptx`), `--only-slide N` safe incremental updates, and `--restyle-boxes-only` scoped structural-box restyling (`#143270` Deep Navy / `#263F66` Oxford Blue / `#1E4D5C` Deep Teal / `#3D3466` Deep Indigo) with macOS-safe bold `PingFang SC` rendering.
  - Generic CS examples (`templates/example-chapter-problem-2x3.json`, `templates/example-chapter-problem-3col.json`) and rendered previews in `img/`.

## [0.1.0] - 2026-12-01

### Added
- Initial public release of **计算机硕博毕业论文写作助手 (`cs-thesis-skill`)**.
- Entry router skill `using-cs-thesis` with stage detection, hard gates, and anti-rationalization Red Flags.
- **Skill 1: `thesis-brainstorming`** — Structured CS thesis brainstorming for synthesizing 2–4 works into a unified, non-fragmented progression ladder with blind-review defense and key scientific problem distillation.
- **Skill 2: `thesis-title`** — CS thesis title formulation with character-length bounds (≤20–23 chars), single-core unification, big-field/small-field terminology hazard audit, parallel chapter-binding test, and 6-dimension evaluation matrix.
- **Skill 3: `thesis-outline`** — Adaptive CS Master's (5–6 chapters) and PhD (6–7 chapters) outline architecture with strict 3-level TOC symmetry, compact 4-section method chapter template, `框架设计与材料依据.md` rationale template, and LaTeX sync checklist.
- **Skill 4: `thesis-overview-figure`** — Editable-first thesis master overview diagram workflow with visual specification, JSON schema, and `scripts/generate_thesis_overview.py` supporting native editable `.pptx` and `.drawio` generation.
- Project scaffolding templates (`plan-template/`), generic Master's/PhD diagram JSON examples (`templates/`), `scripts/init_thesis_plan.sh`, and `scripts/check_skill_integrity.py`.
- Multi-platform adapter configs for Claude Code, Cursor, Codex, OpenCode, VS Code Copilot, and Gemini CLI.

## [fork v1.0.0] — zstu-master-word 分支（硕士定制 fork）

基于上游 v0.7.0 (d1b6f92) 的硕士定制改造：

- **仅硕士**：移除博士体量假设（7 章制、4 项工作）与硕博差异化表述，聚焦硕士 2~3 项工作、5~6 章制；
- **Word 流程**：写作类技能中的 LaTeX/Overleaf 专属手段（sidewaystable/wraptable/FloatBarrier/flushbottom 拼图/TeX Live 对标/Overleaf 协同）剥离，替换为 Word 等价建议与浙理工模板口径；
- **技能合并**：11 个上游技能合并为 `thesis-writing-master`（写作全流程 S0–S9，8 份 references + 2 份模板）与 `thesis-figures-master`（四类配图工作流 A–D，7 份 references + 3 份 JSON 示例）；
- **浙理工对接**：新增 `references/word-format-zstu.md` 明确三技能分工（本仓库管内容与图源，zstu-thesis-docx-skill 管格式落地与核查）；
- **脚本保留**：`check_skill_integrity.py` 的 EXPECTED_SKILLS 更新为新技能清单；`check_intro_quality.py` 保留为可选文本体检（去第一人称/防查重 n-gram 检查与平台无关）；
- 外围文档（README/README_EN/SKILL.md/AGENTS.md/CLAUDE.md/GEMINI.md/plan-template/INSTALL.md）全部按 fork 口径重写。
