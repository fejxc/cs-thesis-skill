#!/usr/bin/env python3
"""Audit Markdown thesis tables for structural errors and optional style checks.

Zero external dependencies (Python 3.9+ stdlib only).
Usage:
    python3 audit_markdown_tables.py path/to/chapter.md [path/to/other.md ...]
    python3 audit_markdown_tables.py path/to/thesis.md --max-cols 7 --max-note-chars 160
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

CAPTION_RE = re.compile(r"^(?:表|Table|Tab\.)\s*(?:[A-Z][.-]?)?\d+", re.I)
NOTE_RE = re.compile(r"^(?:注|说明|Notes?)[：:.]", re.I)
NUM_TOKEN_RE = re.compile(r"^\*{0,2}[+-]?\d+(?:\.\d+)?%?(?:[†‡*])?\*{0,2}$")


@dataclass
class TableBlock:
    file_path: Path
    line_no: int
    caption: str
    headers: list[str]
    rows: list[list[str]]
    note: str = ""
    issues: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def split_md_row(line: str) -> list[str]:
    cells = re.split(r"(?<!\\)\|", line.strip())
    if not cells[0]:
        cells = cells[1:]
    if cells and not cells[-1]:
        cells.pop()
    return [cell.strip() for cell in cells]


def extract_tables(path: Path) -> list[TableBlock]:
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    # Preserve original line numbers but skip fenced examples.
    fence = ""
    for idx, line in enumerate(lines):
        stripped = line.strip()
        if fence:
            if re.fullmatch(fence[0] + "{" + str(len(fence)) + ",}", stripped):
                fence = ""
            lines[idx] = ""
        elif match := re.match(r"\x60{3,}|~{3,}", stripped):
            fence = match.group()
            lines[idx] = ""

    tables = []
    i = 0
    while i + 1 < len(lines):
        sep = split_md_row(lines[i + 1])
        if ("|" not in lines[i] or "|" not in lines[i + 1] or not sep
                or not all(re.fullmatch(r":?-+:?", cell) for cell in sep)):
            i += 1
            continue
        captions = []
        k = i - 1
        while k >= 0 and len(captions) < 2:
            label = lines[k].strip().strip("*")
            if label:
                if not CAPTION_RE.match(label) or "|" in label:
                    break
                captions.insert(0, label)
            k -= 1
        tb = TableBlock(path, i + 1, " / ".join(captions) or "未编号表格", split_md_row(lines[i]), [])
        if len(sep) != len(tb.headers):
            tb.issues.append(f"L{i+2} 分隔行列数与表头不一致")
        i += 2
        while i < len(lines) and "|" in lines[i] and not NOTE_RE.match(lines[i].strip("* ")):
            tb.rows.append(split_md_row(lines[i]))
            i += 1
        while i < len(lines) and not lines[i].strip():
            i += 1
        if i < len(lines) and NOTE_RE.match(lines[i].strip("* ")):
            tb.note = lines[i].strip("* ")
        tables.append(tb)
    return tables


def audit_table(tb: TableBlock, max_cols: int | None, max_note_chars: int | None) -> None:
    ncols = len(tb.headers)
    if not tb.rows:
        tb.issues.append("表头下缺少数据行")
    if max_cols is not None and ncols > max_cols:
        tb.warnings.append(f"列数 {ncols} 超过指定参考值 {max_cols}，请检查版面")
    if max_note_chars is not None and len(tb.note) > max_note_chars:
        tb.warnings.append(f"表注长度 {len(tb.note)} 超过指定参考值 {max_note_chars}")
    for line, row in enumerate(tb.rows, tb.line_no + 2):
        if len(row) != ncols:
            tb.issues.append(f"L{line} 数据行有 {len(row)} 列，表头有 {ncols} 列")
    missing = {c for row in tb.rows for c in row if c.upper() in {"", "—", "--", "N/A", "-"}}
    unexplained = [c or "空白" for c in sorted(missing) if not c or c not in tb.note]
    if unexplained:
        tb.warnings.append("请确认缺失标记的含义已说明：" + "、".join(unexplained))

    # Check decimal consistency per numeric column
    for ci in range(1, ncols):
        decimals: set[int] = set()
        num_count = 0
        for row in tb.rows:
            if ci >= len(row):
                continue
            cell = row[ci].strip()
            if NUM_TOKEN_RE.match(cell):
                clean = cell.strip("*†‡%+-")
                num_count += 1
                if "." in clean:
                    decimals.add(len(clean.split(".", 1)[1]))
                else:
                    decimals.add(0)
        if num_count >= 3 and len(decimals) > 1:
            tb.warnings.append(f"第 {ci + 1} 列 ({tb.headers[ci]}) 数值小数位数不统一: {sorted(decimals)}")

def main() -> int:
    parser = argparse.ArgumentParser(description="Audit Markdown tables in Chinese CS Master's thesis.")
    parser.add_argument("files", nargs="+", help="Markdown file(s) to audit")
    parser.add_argument("--max-cols", type=int, help="Optional column warning threshold")
    parser.add_argument("--max-note-chars", type=int, help="Optional note length warning threshold")
    args = parser.parse_args()

    total_tables = 0
    total_issues = 0
    total_warnings = 0

    for f in args.files:
        p = Path(f)
        if not p.is_file():
            print(f"[ERROR] File not found: {p}", file=sys.stderr)
            return 2
        try:
            tables = extract_tables(p)
        except (OSError, UnicodeError) as exc:
            print(f"[ERROR] {exc}", file=sys.stderr)
            return 2
        if not tables:
            print("[WARN] 未识别到管道表格，请核对输入格式")
            total_warnings += 1
        print(f"=== {p} ({len(tables)} tables) ===")
        for tb in tables:
            total_tables += 1
            audit_table(tb, args.max_cols, args.max_note_chars)
            total_issues += len(tb.issues)
            total_warnings += len(tb.warnings)
            status = "PASS" if not tb.issues and not tb.warnings else ("FAIL" if tb.issues else "WARN")
            print(f"[{status}] L{tb.line_no} {tb.caption} ({len(tb.headers)}列 x {len(tb.rows)}行)")
            for iss in tb.issues:
                print(f"  [ERROR] {iss}")
            for warn in tb.warnings:
                print(f"  [WARN]  {warn}")

    print(f"\nSummary: {total_tables} tables audited, {total_issues} errors, {total_warnings} warnings.")
    return 1 if total_issues > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
