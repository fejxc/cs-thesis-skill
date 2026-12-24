#!/usr/bin/env python3
"""Validate cs-thesis-skill repository integrity, SKILL.md frontmatter, configs, and privacy hygiene."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

REQUIRED_FILES = [
    "README.md",
    "README_EN.md",
    "LICENSE",
    "CHANGELOG.md",
    "SKILL.md",
    "AGENTS.md",
    "CLAUDE.md",
    "GEMINI.md",
    ".claude-plugin/plugin.json",
    ".cursor-plugin/plugin.json",
    "scripts/generate_thesis_overview.py",
    "scripts/generate_chapter_problem_figure.py",
    "scripts/method_pptx_toolkit.py",
    "scripts/verify_bib_references.py",
    "scripts/check_intro_quality.py",
    "scripts/init_thesis_plan.sh",
    "plan-template/thesis-overview.md",
    "plan-template/progress.md",
    "plan-template/stage-gates.md",
]

EXPECTED_SKILLS = [
    "thesis-writing-master",
    "thesis-figures-master",
    "thesis-table-master",
]

PRIVACY_PATTERNS = [
    re.compile(r"/Users/[A-Za-z0-9_.-]+"),
    re.compile(r"C:\\Users\\[A-Za-z0-9_.-]+"),
]


def parse_frontmatter(md_text: str) -> dict[str, str]:
    match = re.match(r"^---\n(.*?)\n---\n", md_text, flags=re.DOTALL)
    if not match:
        return {}
    result: dict[str, str] = {}
    for line in match.group(1).splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            result[k.strip()] = v.strip().strip('"').strip("'")
    return result


def main() -> int:
    errors: list[str] = []

    # 1. Check required files
    for rel in REQUIRED_FILES:
        if not (REPO_ROOT / rel).exists():
            errors.append(f"Missing required file: {rel}")

    # 2. Validate plugin manifests and template JSONs
    for json_path in list((REPO_ROOT / ".claude-plugin").glob("*.json")) + list(
        (REPO_ROOT / ".cursor-plugin").glob("*.json")
    ) + list((REPO_ROOT / "templates").glob("*.json")):
        try:
            data = json.loads(json_path.read_text(encoding="utf-8"))
            if json_path.parent.name == "templates":
                has_overview = bool(data.get("title") and isinstance(data.get("works"), list))
                has_chapter_slides = isinstance(data.get("slides"), list) and len(data["slides"]) > 0
                has_method_demo = bool(data.get("left_panel") and data.get("right_panel"))
                if not (has_overview or has_chapter_slides or has_method_demo):
                    errors.append(f"Invalid template schema: {json_path.relative_to(REPO_ROOT)}")
        except Exception as exc:
            errors.append(f"Invalid JSON in {json_path.relative_to(REPO_ROOT)}: {exc}")

    # 3. Validate skills/
    skills_dir = REPO_ROOT / "skills"
    found_skills = sorted(d.name for d in skills_dir.iterdir() if d.is_dir())
    for expected in EXPECTED_SKILLS:
        if expected not in found_skills:
            errors.append(f"Missing expected skill directory: skills/{expected}")

    for skill_name in found_skills:
        skill_md = skills_dir / skill_name / "SKILL.md"
        if not skill_md.exists():
            errors.append(f"Missing SKILL.md in skills/{skill_name}")
            continue
        text = skill_md.read_text(encoding="utf-8")
        fm = parse_frontmatter(text)
        if fm.get("name") != skill_name:
            errors.append(
                f"Frontmatter name mismatch in skills/{skill_name}/SKILL.md: got '{fm.get('name')}', expected '{skill_name}'"
            )
        if not fm.get("description") or len(fm["description"]) < 20:
            errors.append(f"Frontmatter description too short or missing in skills/{skill_name}/SKILL.md")

        # Verify references/ links mentioned in SKILL.md exist
        for ref in re.findall(r"`(references/[A-Za-z0-9_.-]+\.md)`", text):
            if not (skills_dir / skill_name / ref).exists():
                errors.append(f"Broken reference link in skills/{skill_name}/SKILL.md: {ref}")

    # 4. Privacy hygiene scan across all text files (excluding this script itself)
    for path in REPO_ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts or path.resolve() == Path(__file__).resolve():
            continue
        if path.suffix in {".md", ".json", ".py", ".sh", ".txt"}:
            content = path.read_text(encoding="utf-8", errors="ignore")
            for pat in PRIVACY_PATTERNS:
                if pat.search(content):
                    errors.append(f"Personal absolute path pattern found in {path.relative_to(REPO_ROOT)}")

    if errors:
        print("FAILED integrity checks:")
        for err in errors:
            print(f"  - {err}")
        return 1

    print(f"[OK] All integrity checks passed ({len(found_skills)} skills verified, 0 errors).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
