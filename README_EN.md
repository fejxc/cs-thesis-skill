# CS Master's Thesis Writing Assistant — ZSTU Word Fork (`cs-thesis-skill`)

> This repository is a **Master's-only fork** (branch `zstu-master-word`) of [SiweiPro/cs-thesis-skill](https://github.com/SiweiPro/cs-thesis-skill) (v0.7.0), tailored for **Chinese CS Master's theses** written in **Word (.docx)** under the Zhejiang Sci-Tech University (ZSTU) template. 中文文档见 [README.md](README.md)。

## Deviations from upstream

| Change | Detail |
|---|---|
| **Master's only** | Focused on 2–3 core works and the 5–6 chapter architecture; PhD-specific volume assumptions and 7-chapter layouts removed. |
| **Word flow** | LaTeX/Overleaf-only mechanics (sidewaystable, wraptable, FloatBarrier, flushbottom contact-sheet QA, TeX Live pinning) stripped from writing modules and replaced with Word-equivalent guidance. Platform-independent blind-review rules (terminology lock, anonymization, twin tables, three-paragraph patterns, anti-plagiarism, math audits, prose register) are preserved. |
| **Two consolidated skills** | The 11 upstream skills merged into `thesis-writing-master` (entire writing pipeline) + `thesis-figures-master` (all four figure types); deep rules moved into each skill's `references/`. |
| **ZSTU integration** | Word formatting (styles, three-line tables, captions, formula numbering, GB/T 7714 layout, format checks) lands in [fejxc/zstu-thesis-docx-skill](https://github.com/fejxc/zstu-thesis-docx-skill), based on the official ZSTU template. |

Preserved upstream assets: all scripts (`generate_thesis_overview.py`, `generate_chapter_problem_figure.py`, `method_pptx_toolkit.py`, `verify_bib_references.py`, `init_thesis_plan.sh`), figure references (visual specs, skeletons, three-track construction, metaphors, OOXML pitfalls, matplotlib recipes), JSON templates, and plan templates.

## Skills

- **`thesis-writing-master`** — full writing pipeline S0–S9: storyline brainstorming, title formulation, master's outline (strict 3-level TOC, four-way mirror alignment), Chapter 2 related work + twin ✓/✗ tables + 100% citation verification, Chapter 1 intro, method chapters X.1–X.2, experiment chapters X.3–X.4, conclusion/abstract/whole-thesis consistency audit.
- **`thesis-figures-master`** — four figure workflows: A) master overview diagram (editable `.pptx`/`.drawio`), B) per-chapter key-problem figures, C) method framework figures (serif typography, STIX formulas), D) experiment vector charts (matplotlib Songti SC + Times New Roman + STIX).

## Install (macOS / Linux)

```bash
git clone -b zstu-master-word https://github.com/fejxc/cs-thesis-skill.git ~/.agents/repos/cs-thesis-skill
for target in ~/.agents/skills ~/.claude/skills ~/.copilot/skills; do
  mkdir -p "$target"
  for d in ~/.agents/repos/cs-thesis-skill/skills/*/; do
    ln -sfn "$d" "$target/$(basename "$d")"
  done
done
```

Dependencies: figure scripts need at most `python-pptx`; citation verification needs network access to DBLP/arXiv/OpenAlex/Crossref.

## Initialize a thesis project

```bash
bash ~/.agents/repos/cs-thesis-skill/scripts/init_thesis_plan.sh /path/to/your-thesis
```

## Validate

```bash
python3 scripts/check_skill_integrity.py
```

## Credits & License

- All battle-tested rules and scripts come from [SiweiPro/cs-thesis-skill](https://github.com/SiweiPro/cs-thesis-skill) (MIT); this fork adapts them for the Master's-only Word flow.
- ZSTU formatting relies on [fejxc/zstu-thesis-docx-skill](https://github.com/fejxc/zstu-thesis-docx-skill) (MIT).
- Architecture inspired by [Norman-bury/research-writing-skill](https://github.com/Norman-bury/research-writing-skill).

[MIT](LICENSE)
