# CLAUDE.md

This file guides AI coding agents working on or extending this fork of `cs-thesis-skill`.

## Project Purpose

This is the **Master's-only, ZSTU Word-flow fork** (`zstu-master-word` branch) of [SiweiPro/cs-thesis-skill](https://github.com/SiweiPro/cs-thesis-skill) — a modular Agent Skill repository for **Chinese CS Master's theses (计算机硕士学位论文)**.

Key deviations from upstream:
- **Master's only**: 2–3 core works, 5–6 chapter architecture; all PhD-specific volume assumptions removed.
- **Word flow**: writing modules were reworked from LaTeX/Overleaf conventions to Chinese Word equivalents; LaTeX-only mechanics (sidewaystable/wraptable/FloatBarrier/flushbottom QA, Overleaf sync) are stripped or translated into Word-side guidance.
- **Consolidated skills**: 11 upstream skills merged into 2 — `thesis-writing-master` (all writing stages) and `thesis-figures-master` (all figure types).
- **ZSTU integration**: Word formatting, styles, three-line tables, captions, formulas, GB/T 7714 layout and final format checks land in the external skill `zstu-thesis-docx-skill` (`~/.agents/skills/zstu-thesis-docx-skill/`, rules in its `config/zstu_rules.yaml`, checker `scripts/check_zstu_format.py`).

## Skills Map

| Skill | Role |
|------|------|
| `skills/thesis-writing-master/` | Full writing pipeline S0→S9: storyline brainstorming, title formulation, master's outline (5/6 chapters, strict 3-level TOC, four-way mirror alignment), Chapter 2 related work + twin ✓/✗ tables + 100% citation verification (`scripts/verify_bib_references.py`), Chapter 1 intro (five-step background, twin tables, 3-paragraph challenges, anti-plagiarism roadmap), method chapters X.1–X.2 (paper-to-thesis adaptation, 7-point math audit, jargon-to-plain-language rewrites), experiment chapters X.3–X.4 (anonymization, terminology lock with X.2, two-paragraph summary), conclusion/abstract/whole-thesis consistency audit. Deep rules in `references/`, templates in `templates/`. |
| `skills/thesis-figures-master/` | All figure types: A) master overview diagram (JSON → editable `.pptx`/`.drawio` via `scripts/generate_thesis_overview.py`), B) per-chapter key-problem figures (3 skeletons, visual metaphors, faithful localization), C) method framework figures (three-track construction, serif typography, OOXML fidelity via `scripts/method_pptx_toolkit.py`), D) experiment vector charts (matplotlib Songti SC + Times New Roman + STIX recipe, four collision-proof patterns). References cover palette, layouts, OOXML pitfalls, matplotlib recipes. |
| `skills/thesis-table-master/` | Table design by research question, evidence and note review, Markdown structure checks and Word layout guidance. |

Stage router: see `SKILL.md`. Stage gates: `plan-template/stage-gates.md`.

## How to Modify / Add Content

1. Skill changes go into the two consolidated skills; keep each `SKILL.md` focused (routing + core rules) and push depth into `references/*.md`.
2. Update registration in `SKILL.md`, `AGENTS.md`, `README.md` when skills change scope.
3. Validate after any change:
   ```bash
   python3 scripts/check_skill_integrity.py
   ```
4. Update `CHANGELOG.md` and commit cleanly on the `zstu-master-word` branch.
5. Cherry-pick upstream improvements when appropriate (upstream is LaTeX/PhD-oriented — adapt before merging).

## Privacy & Generality Rule

Never commit private unpublished thesis drafts, real advisor/peer names, local absolute home paths, or unpublished dataset/paper details into `skills/`, `references/`, or `templates/`. Always use anonymized, general Computer Science examples.
