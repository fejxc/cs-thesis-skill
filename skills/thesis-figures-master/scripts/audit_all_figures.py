#!/usr/bin/env python3
"""Run the thesis figure delivery gates over one project figure directory.

Usage:
    python3 audit_all_figures.py --root /path/to/thesis/figures

The audit checks explicit Matplotlib font sizes, source-text noise markers,
palette hue families, grayscale companions, a 4 x 5 contact sheet, and every
PPTX through the repository's method_pptx_toolkit.py audit command.
"""
from __future__ import annotations

import argparse
import ast
import re
import statistics
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter
from pathlib import Path

import numpy as np

try:
    from PIL import Image, ImageDraw
except ImportError as exc:  # pragma: no cover - dependency message
    raise SystemExit("Pillow is required. Install it with `python3 -m pip install pillow`.") from exc


HERE = Path(__file__).resolve().parent
DEFAULT_TOOLKIT = HERE.parents[2] / "scripts" / "method_pptx_toolkit.py"
SKIP_SOURCE_PARTS = {"_shared", "__pycache__", ".git", "_audit"}
GRAY_MARKERS = ("gray", "grey", "grayscale", "greyscale")
NOISE_RE = re.compile(
    r"localhost|127\.0\.0\.1|:\d{4,5}\b|/api/v\d+(?:/\S*)?|"
    r"\b[\w.-]+\.py\b|\bTODO\b|\bTBD\b|\bFIXME\b",
    re.IGNORECASE,
)
NS_A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
PALETTE_HUES = (210.0, 174.0, 4.0)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True, help="Figure output/source directory to audit")
    parser.add_argument("--output-dir", type=Path, help="Contact sheet output directory (default: ROOT/_audit)")
    parser.add_argument("--toolkit", type=Path, default=DEFAULT_TOOLKIT,
                        help="Path to method_pptx_toolkit.py")
    parser.add_argument("--hue-tolerance", type=float, default=22.0,
                        help="Allowed hue distance from the three palette families, in degrees")
    parser.add_argument("--unexpected-hue-limit", type=float, default=0.0,
                        help="Maximum unexpected saturated pixel fraction per PNG (default 0.0)")
    return parser.parse_args()


def literal_number(node: ast.AST) -> float | None:
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return float(node.value)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
        value = literal_number(node.operand)
        if value is not None:
            return -value if isinstance(node.op, ast.USub) else value
    return None


def scan_font_sizes(path: Path) -> tuple[list[float], list[str]]:
    sizes: list[float] = []
    errors: list[str] = []
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    except (OSError, UnicodeError, SyntaxError) as exc:
        return sizes, [f"{path}: cannot parse source ({exc})"]
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        func_name = func.attr if isinstance(func, ast.Attribute) else (func.id if isinstance(func, ast.Name) else "")
        if func_name == "set_fontsize" and node.args:
            value = literal_number(node.args[0])
            if value is not None:
                sizes.append(value)
        for keyword in node.keywords:
            if keyword.arg in {"fontsize", "font_size"} or (keyword.arg == "size" and func_name in {"FontProperties", "font_manager"}):
                value = literal_number(keyword.value)
                if value is not None:
                    sizes.append(value)
    return sizes, errors


def extract_pptx_font_sizes(path: Path) -> list[float]:
    values: list[float] = []
    with zipfile.ZipFile(path) as archive:
        for member in archive.namelist():
            if not re.fullmatch(r"ppt/slides/slide\d+\.xml", member):
                continue
            root = ET.fromstring(archive.read(member))
            for elem in root.iter():
                if elem.tag in {NS_A + "rPr", NS_A + "defRPr", NS_A + "endParaRPr", NS_A + "lvl1pPr"}:
                    raw = elem.get("sz")
                    if raw and raw.isdigit():
                        values.append(int(raw) / 100.0)
    return values


def extract_pptx_text(path: Path) -> str:
    texts: list[str] = []
    with zipfile.ZipFile(path) as archive:
        for member in archive.namelist():
            if not re.fullmatch(r"ppt/slides/slide\d+\.xml", member):
                continue
            root = ET.fromstring(archive.read(member))
            texts.extend(elem.text or "" for elem in root.iter(NS_A + "t"))
    return "\n".join(texts)


def color_hues() -> list[float]:
    # Collapse the palette's light and dark shades into three hue families.
    return list(PALETTE_HUES)


def check_hues(path: Path, tolerance: float, limit: float) -> tuple[bool, float, Counter[str]]:
    counts: Counter[str] = Counter()
    palette_hues = color_hues()
    with Image.open(path) as source:
        image = source.convert("RGB")
        image.thumbnail((1200, 1200))
        hsv = np.asarray(image.convert("HSV"), dtype=np.uint8)
    angle = hsv[:, :, 0].astype(np.float32) * (360.0 / 256.0)
    chromatic = (hsv[:, :, 1] >= 51) & (hsv[:, :, 2] >= 46)
    distances = np.stack([np.abs((angle - ref + 180.0) % 360.0 - 180.0) for ref in palette_hues])
    expected = np.min(distances, axis=0) <= tolerance
    counts["palette"] = int(np.count_nonzero(chromatic & expected))
    counts["unexpected"] = int(np.count_nonzero(chromatic & ~expected))
    total = counts["palette"] + counts["unexpected"]
    fraction = counts["unexpected"] / total if total else 0.0
    return fraction <= limit, fraction, counts


def candidate_pngs(root: Path, output_dir: Path) -> list[Path]:
    images = []
    for path in root.rglob("*.png"):
        if output_dir == path or output_dir in path.parents:
            continue
        lower = path.stem.lower()
        if any(marker in lower for marker in GRAY_MARKERS):
            continue
        if any(token in lower for token in ("contact_sheet", "montage", "sprite")):
            continue
        images.append(path)
    return sorted(images)


def make_contact_sheets(images: list[Path], output_dir: Path) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    result = []
    cell_w, cell_h, label_h = 400, 270, 30
    for page, start in enumerate(range(0, len(images), 20), 1):
        canvas = Image.new("RGB", (cell_w * 4, (cell_h + label_h) * 5), "white")
        draw = ImageDraw.Draw(canvas)
        for slot, path in enumerate(images[start:start + 20]):
            col, row = slot % 4, slot // 4
            x, y = col * cell_w, row * (cell_h + label_h)
            try:
                with Image.open(path) as source:
                    thumb = source.convert("RGB")
                    thumb.thumbnail((cell_w - 16, cell_h - 16))
                canvas.paste(thumb, (x + (cell_w - thumb.width) // 2, y + (cell_h - thumb.height) // 2))
                draw.text((x + 8, y + cell_h), path.name[:58], fill="#1A1A1A")
            except OSError as exc:
                draw.text((x + 8, y + 10), f"ERROR: {path.name}: {exc}", fill="#9E3A34")
        target = output_dir / f"contact_sheet_{page:02d}.png"
        canvas.save(target, dpi=(150, 150))
        result.append(target)
    return result


def is_gray_companion(path: Path) -> Path:
    return path.with_name(f"{path.stem}_gray.png")


def source_files(root: Path) -> list[Path]:
    allowed = {".py", ".json", ".drawio", ".xml"}
    return sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in allowed
                  and not any(part in SKIP_SOURCE_PARTS for part in p.parts))


def main() -> int:
    args = parse_args()
    root = args.root.expanduser().resolve()
    output_dir = (args.output_dir or root / "_audit").expanduser().resolve()
    toolkit = args.toolkit.expanduser().resolve()
    if not root.is_dir():
        print(f"FAIL root directory not found: {root}")
        return 2
    failures: list[str] = []

    print(f"Figure root: {root}")
    print("\n[1] Font-size scan")
    sources = source_files(root)
    source_count = 0
    for path in sources:
        if path.name == Path(__file__).name:
            continue
        values, parse_errors = scan_font_sizes(path) if path.suffix.lower() == ".py" else ([], [])
        failures.extend(parse_errors)
        if values:
            source_count += 1
            median, minimum = statistics.median(values), min(values)
            status = "OK" if median >= 8.0 and minimum >= 7.0 else "FAIL"
            print(f"{status} {path.relative_to(root)} explicit n={len(values)} median={median:.2f} pt min={minimum:.2f} pt")
            if status == "FAIL":
                failures.append(f"font baseline failed: {path}")
    if source_count == 0:
        print("NOTE no literal fontsize values found in source. PPTX font sizes are checked below.")

    print("\n[2] Source noise scan")
    noise_hits = 0
    for path in sources:
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeError) as exc:
            failures.append(f"cannot read {path}: {exc}")
            continue
        for line_no, line in enumerate(lines, 1):
            for match in NOISE_RE.finditer(line):
                noise_hits += 1
                failures.append(f"noise marker {path.relative_to(root)}:{line_no}: {match.group(0)}")
    print(f"{'OK' if noise_hits == 0 else 'FAIL'} matches={noise_hits} regex=port/url/python-filename/TODO/TBD/FIXME")

    images = candidate_pngs(root, output_dir)
    print(f"\n[3] Palette hue scan ({len(images)} PNG files)")
    if not images:
        failures.append("no color PNG files found for hue audit")
    for path in images:
        try:
            okay, fraction, _ = check_hues(path, args.hue_tolerance, args.unexpected_hue_limit)
        except OSError as exc:
            failures.append(f"cannot read image {path}: {exc}")
            continue
        status = "OK" if okay else "FAIL"
        print(f"{status} {path.relative_to(root)} unexpected-hue={fraction:.3%}")
        if not okay:
            failures.append(f"unexpected hue fraction {fraction:.3%}: {path}")

    print("\n[4] Required companion files")
    wide_images: list[Path] = []
    for image in images:
        try:
            with Image.open(image) as source:
                dpi = source.info.get("dpi")
                width, height = source.size
            if not dpi or min(float(dpi[0]), float(dpi[1])) < 299.0:
                failures.append(f"PNG resolution below 300 DPI or missing metadata: {image.relative_to(root)} ({dpi})")
            if height and width / height > 2.5:
                wide_images.append(image)
                print(f"NOTE wide aspect {width / height:.2f}:1: {image.relative_to(root)}")
        except (OSError, TypeError, ValueError, IndexError) as exc:
            failures.append(f"cannot inspect PNG metadata {image.relative_to(root)}: {exc}")
        for suffix, label in ((".pdf", "PDF"), (".svg", "SVG"), (".pptx", "PPTX")):
            partner = image.with_suffix(suffix)
            if not partner.is_file():
                failures.append(f"missing {label} companion for {image.relative_to(root)}: {partner.name}")
        gray = is_gray_companion(image)
        if not gray.is_file():
            failures.append(f"missing grayscale companion for {image.relative_to(root)}: {gray.name}")
    print(f"Checked {len(images)} PNG figure outputs for PDF/SVG/PPTX/grayscale companions.")
    if wide_images:
        readmes = [root / "README.md", root.parent / "README.md"]
        readme = next((path for path in readmes if path.is_file()), None)
        readme_text = readme.read_text(encoding="utf-8") if readme else ""
        if "100%" not in readme_text or "版心" not in readme_text:
            failures.append("wide figures found (aspect >2.5) but README lacks the 100% page-width recommendation")

    print("\n[5] Contact sheet")
    sheets = make_contact_sheets(images, output_dir) if images else []
    for sheet in sheets:
        print(f"CREATED {sheet}")

    print("\n[6] PPTX audits")
    pptx_files = sorted(root.rglob("*.pptx"))
    if not pptx_files:
        failures.append("no PPTX files found")
    if not toolkit.is_file():
        failures.append(f"method_pptx_toolkit.py not found: {toolkit}")
    else:
        for pptx in pptx_files:
            proc = subprocess.run(
                [sys.executable, str(toolkit), "audit", "--pptx", str(pptx)],
                capture_output=True, text=True, check=False,
            )
            output = (proc.stdout + proc.stderr).strip()
            print(output or f"exit={proc.returncode}: {pptx}")
            okay = proc.returncode == 0 and "[OK]" in output and "order_err=0" in output and "PingFang=0" in output
            if not okay:
                failures.append(f"PPTX audit failed: {pptx}")
            try:
                embedded_text = extract_pptx_text(pptx)
                for match in NOISE_RE.finditer(embedded_text):
                    failures.append(f"PPTX noise marker {pptx.relative_to(root)}: {match.group(0)}")
                sizes = extract_pptx_font_sizes(pptx)
                if sizes:
                    med, low = statistics.median(sizes), min(sizes)
                    print(f"FONT {pptx.relative_to(root)} n={len(sizes)} median={med:.2f} pt min={low:.2f} pt")
                    if med < 8.0 or low < 7.0:
                        failures.append(f"PPTX font-size baseline failed: {pptx} (median {med:.2f}, min {low:.2f})")
            except (OSError, zipfile.BadZipFile, ET.ParseError) as exc:
                failures.append(f"cannot inspect PPTX text sizes {pptx}: {exc}")

    print("\n--- Summary ---")
    print(f"images={len(images)} contact_sheets={len(sheets)} pptx={len(pptx_files)} source_noise_hits={noise_hits}")
    if failures:
        for item in failures:
            print(f"FAIL {item}")
        print(f"RESULT FAIL ({len(failures)} issue(s))")
        return 1
    print("RESULT PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
