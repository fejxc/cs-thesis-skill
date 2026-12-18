#!/usr/bin/env python3
"""Reusable PPTX/OOXML toolkit for CS thesis chapter method architecture diagrams.

Provides five practical, atomic-safe operations distilled from real CS thesis
method-figure workflows:
  1. audit         - Deep ZIP CRC-32, PIL image, rId, ECMA-376 rPr child-order,
                     font, AlternateContent, lock-file, and XML SHA-256 audit.
  2. fix-fonts     - Atomically normalize Chinese/Latin serif fonts (default:
                     Songti SC + Times New Roman) in strict ECMA-376 order
                     (<a:latin> -> <a:ea> -> <a:cs>), skipping emoji runs.
  3. render-latex  - Render 600 DPI transparent tightly-cropped STIX LaTeX PNGs.
  4. extract-slide - Extract a single slide cleanly for QA rendering & backups.
  5. merge         - Losslessly merge clean single-slide PPTX decks atomically.
  6. demo          - Generate an editable 20x8 in publication-grade CS method
                     architecture figure from a JSON template.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import posixpath
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path
from typing import Any, Iterable

A_NS = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
R_NS = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
P_NS = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
MC_NS = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"

# Elements that MUST come AFTER <a:latin>, <a:ea>, <a:cs> per ECMA-376 CT_TextCharacterProperties
_RPR_AFTER_FONTS = frozenset({"sym", "hlinkClick", "hlinkMouseOver", "rtl", "extLst"})
_FONT_TAGS = ("latin", "ea", "cs")

# Simple heuristic to detect emoji-only runs so we do not break color emoji glyphs
_EMOJI_RE = re.compile(
    r"^[\s\U0001F300-\U0001FAFF\u2600-\u27BF\uFE0E\uFE0F\u200D]+$"
)


def is_emoji_only(text: str) -> bool:
    return bool(text) and bool(_EMOJI_RE.match(text))


def _get_etree():
    from lxml import etree
    return etree


def set_rpr_fonts_strict(
    rpr: Any,
    cn_font: str = "Songti SC",
    latin_font: str = "Times New Roman",
) -> None:
    """Set <a:latin>, <a:ea>, <a:cs> in strict ECMA-376 child order on rPr/endParaRPr."""
    etree = _get_etree()
    for tag in _FONT_TAGS:
        for existing in list(rpr.findall(f"{A_NS}{tag}")):
            rpr.remove(existing)

    insert_idx = len(rpr)
    for idx, child in enumerate(rpr):
        if etree.QName(child).localname in _RPR_AFTER_FONTS:
            insert_idx = idx
            break

    for offset, (tag, face) in enumerate(
        (("latin", latin_font), ("ea", cn_font), ("cs", latin_font))
    ):
        el = etree.Element(f"{A_NS}{tag}")
        el.set("typeface", face)
        rpr.insert(insert_idx + offset, el)


def check_rpr_order(rpr: Any) -> bool:
    """Return True if <a:latin>, <a:ea>, <a:cs> follow strict ECMA-376 order."""
    etree = _get_etree()
    children = [etree.QName(c).localname for c in rpr]
    font_positions = [children.index(t) for t in _FONT_TAGS if t in children]
    if font_positions != sorted(font_positions):
        return False
    after_positions = [children.index(t) for t in _RPR_AFTER_FONTS if t in children]
    if font_positions and after_positions and max(font_positions) > min(after_positions):
        return False
    return True


def verify_pptx_zip_and_media(pptx_path: Path) -> tuple[list[str], int]:
    """Validate ZIP CRC-32 and decode all media images via PIL (if installed)."""
    etree = _get_etree()
    errors: list[str] = []
    media_count = 0
    try:
        from PIL import Image  # type: ignore
    except ImportError:
        Image = None

    with zipfile.ZipFile(pptx_path, "r") as zf:
        bad = zf.testzip()
        if bad is not None:
            errors.append(f"ZIP CRC-32 failure on entry: {bad}")

        all_names = set(zf.namelist())
        for name in sorted(all_names):
            if name.startswith("ppt/media/"):
                media_count += 1
                data = zf.read(name)
                if Image is not None and Path(name).suffix.lower() in {
                    ".png",
                    ".jpg",
                    ".jpeg",
                    ".bmp",
                    ".gif",
                    ".webp",
                    ".tif",
                    ".tiff",
                }:
                    try:
                        with Image.open(io.BytesIO(data)) as img:
                            img.verify()
                    except Exception as exc:
                        errors.append(f"Corrupt media image {name}: {exc}")

            if name.endswith(".rels"):
                rels_root = etree.fromstring(zf.read(name))
                base_dir = posixpath.dirname(posixpath.dirname(name))
                for rel in rels_root:
                    if rel.get("TargetMode") == "External":
                        continue
                    target = rel.get("Target", "")
                    if not target or target.startswith("#"):
                        continue
                    resolved = posixpath.normpath(
                        target.lstrip("/")
                        if target.startswith("/")
                        else posixpath.join(base_dir, target)
                    )
                    if resolved not in all_names:
                        errors.append(f"Broken relationship in {name}: {rel.get('Id')} -> {resolved}")

    return errors, media_count


def atomic_save_presentation(prs, target_path: Path) -> None:
    """Save python-pptx Presentation via temp file + full CRC/media verification + os.replace."""
    target_path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_str = tempfile.mkstemp(
        prefix=".tmp_method_", suffix=".pptx", dir=str(target_path.parent)
    )
    os.close(fd)
    tmp_path = Path(tmp_str)
    try:
        prs.save(str(tmp_path))
        errors, _ = verify_pptx_zip_and_media(tmp_path)
        if errors:
            raise RuntimeError("Atomic save validation failed:\n  " + "\n  ".join(errors))
        os.replace(str(tmp_path), str(target_path))
    finally:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)


def check_lock_file(pptx_path: Path) -> Path | None:
    lock = pptx_path.parent / f"~${pptx_path.name}"
    return lock if lock.exists() else None


def cmd_audit(args: argparse.Namespace) -> int:
    etree = _get_etree()
    pptx_path = Path(args.pptx).resolve()
    if not pptx_path.exists():
        print(f"[ERROR] File not found: {pptx_path}", file=sys.stderr)
        return 1

    lock = check_lock_file(pptx_path)
    if lock:
        print(
            f"[WARN] Active PowerPoint lock file detected: {lock.name}\n"
            "       Close the open PowerPoint window WITHOUT saving before reopening!"
        )

    errors, media_count = verify_pptx_zip_and_media(pptx_path)

    slide_reports: list[str] = []
    schema_errors = 0
    alt_content_total = 0

    with zipfile.ZipFile(pptx_path, "r") as zf:
        slide_names = sorted(
            [
                n
                for n in zf.namelist()
                if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)
            ],
            key=lambda s: int(re.search(r"(\d+)\.xml$", s).group(1)),
        )
        for sname in slide_names:
            raw = zf.read(sname)
            sha = hashlib.sha256(raw).hexdigest()[:12]
            root = etree.fromstring(raw)

            rprs = root.findall(f".//{A_NS}rPr") + root.findall(f".//{A_NS}endParaRPr")
            bad_order = 0
            pingfang = 0
            ea_fonts: dict[str, int] = {}
            for rpr in rprs:
                if not check_rpr_order(rpr):
                    bad_order += 1
                ea = rpr.find(f"{A_NS}ea")
                if ea is not None:
                    face = ea.get("typeface", "")
                    ea_fonts[face] = ea_fonts.get(face, 0) + 1
                    if "PingFang" in face:
                        pingfang += 1
                for t in ("latin", "cs"):
                    el = rpr.find(f"{A_NS}{t}")
                    if el is not None and "PingFang" in el.get("typeface", ""):
                        pingfang += 1

            alt_cnt = len(root.findall(f".//{MC_NS}AlternateContent"))
            alt_content_total += alt_cnt
            schema_errors += bad_order
            pics = len(root.findall(f".//{P_NS}pic"))
            shapes = len(root.findall(f".//{P_NS}sp"))
            slide_reports.append(
                f"  - {sname} [sha={sha}]: sp={shapes}, pic={pics}, rPr={len(rprs)}, "
                f"order_err={bad_order}, PingFang={pingfang}, AltContent={alt_cnt}, ea={ea_fonts}"
            )

    print(f"Audit report for: {pptx_path.name} ({pptx_path.stat().st_size:,} bytes)")
    print(f"  Slides: {len(slide_reports)} | Media files verified: {media_count}")
    for line in slide_reports:
        print(line)

    if alt_content_total:
        print(
            f"[NOTE] Found {alt_content_total} <mc:AlternateContent> blocks. "
            "Verify no English fallback raster ghosts remain when viewed in QuickLook/Keynote."
        )

    if schema_errors:
        errors.append(f"{schema_errors} <a:rPr>/<a:endParaRPr> elements violate ECMA-376 child order")

    if errors:
        print("\n[FAILED] Issues detected:")
        for e in errors:
            print(f"  - {e}")
        return 1

    print("\n[OK] Zero ZIP CRC-32, media, relationship, or ECMA-376 rPr order errors.")
    return 0


def parse_slide_indices(spec: str | None, total: int) -> set[int]:
    if not spec:
        return set(range(1, total + 1))
    result: set[int] = set()
    for token in spec.split(","):
        token = token.strip()
        if not token:
            continue
        idx = int(token)
        if not (1 <= idx <= total):
            raise ValueError(f"Slide index {idx} out of range 1..{total}")
        result.add(idx)
    return result


def cmd_fix_fonts(args: argparse.Namespace) -> int:
    etree = _get_etree()
    pptx_path = Path(args.pptx).resolve()
    if not pptx_path.exists():
        print(f"[ERROR] File not found: {pptx_path}", file=sys.stderr)
        return 1

    lock = check_lock_file(pptx_path)
    if lock:
        print(
            f"[WARN] Active lock file {lock.name} detected. Atomic save will protect disk integrity, "
            "but close PowerPoint WITHOUT saving before reopening."
        )

    if not args.no_backup:
        bak = pptx_path.with_suffix(".bak.pptx")
        shutil.copy2(pptx_path, bak)
        print(f"[BACKUP] Saved backup to {bak.name}")

    with zipfile.ZipFile(pptx_path, "r") as zin:
        slide_names = sorted(
            [n for n in zin.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)],
            key=lambda s: int(re.search(r"(\d+)\.xml$", s).group(1)),
        )
        targets = parse_slide_indices(args.slides, len(slide_names))
        target_xmls = {f"ppt/slides/slide{i}.xml" for i in targets}

        fd, tmp_str = tempfile.mkstemp(
            prefix=".tmp_fonts_", suffix=".pptx", dir=str(pptx_path.parent)
        )
        os.close(fd)
        tmp_path = Path(tmp_str)
        updated_runs = 0
        try:
            with zipfile.ZipFile(tmp_path, "w", compression=zipfile.ZIP_DEFLATED) as zout:
                for info in zin.infolist():
                    data = zin.read(info.filename)
                    if info.filename in target_xmls:
                        root = etree.fromstring(data)
                        for run in root.findall(f".//{A_NS}r"):
                            t_el = run.find(f"{A_NS}t")
                            if t_el is not None and is_emoji_only(t_el.text or ""):
                                continue
                            rpr = run.find(f"{A_NS}rPr")
                            if rpr is None:
                                rpr = etree.Element(f"{A_NS}rPr")
                                run.insert(0, rpr)
                            set_rpr_fonts_strict(rpr, args.cn_font, args.latin_font)
                            updated_runs += 1
                        for ep in root.findall(f".//{A_NS}endParaRPr"):
                            set_rpr_fonts_strict(ep, args.cn_font, args.latin_font)
                        data = etree.tostring(
                            root, xml_declaration=True, encoding="UTF-8", standalone=True
                        )
                    zout.writestr(info, data)

            errors, _ = verify_pptx_zip_and_media(tmp_path)
            if errors:
                raise RuntimeError("Post-fix validation failed:\n  " + "\n  ".join(errors))
            os.replace(str(tmp_path), str(pptx_path))
        finally:
            if tmp_path.exists():
                tmp_path.unlink(missing_ok=True)

    print(
        f"[OK] Normalized {updated_runs} text runs on slides {sorted(targets)} to "
        f"EA='{args.cn_font}', Latin/CS='{args.latin_font}' (atomic save verified)."
    )
    return 0


def cmd_render_latex(args: argparse.Namespace) -> int:
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import numpy as np
        from PIL import Image
    except ImportError as exc:
        print(
            f"[ERROR] render-latex requires matplotlib, numpy, and Pillow: {exc}",
            file=sys.stderr,
        )
        return 1

    expr = args.expr.strip()
    if not (expr.startswith("$") and expr.endswith("$")):
        expr = f"${expr}$"

    plt.rcParams["mathtext.fontset"] = args.fontset
    fig = plt.figure(figsize=(8, 2), dpi=args.dpi)
    fig.patch.set_alpha(0.0)
    fig.text(
        0.5,
        0.5,
        expr,
        fontsize=args.fontsize,
        color=args.color,
        ha="center",
        va="center",
    )
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=args.dpi, transparent=True, pad_inches=0.05)
    plt.close(fig)
    buf.seek(0)

    img = Image.open(buf).convert("RGBA")
    arr = np.asarray(img)
    alpha = arr[:, :, 3]
    ys, xs = np.where(alpha > 5)
    if len(xs) == 0 or len(ys) == 0:
        print("[ERROR] Rendered formula is blank — check LaTeX syntax.", file=sys.stderr)
        return 1

    pad = max(4, args.pad)
    x0, x1 = max(0, int(xs.min()) - pad), min(img.width, int(xs.max()) + pad + 1)
    y0, y1 = max(0, int(ys.min()) - pad), min(img.height, int(ys.max()) + pad + 1)
    cropped = img.crop((x0, y0, x1, y1))

    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cropped.save(out_path)
    print(f"[OK] Rendered LaTeX formula ({cropped.width}x{cropped.height} px, {args.fontset}) -> {out_path}")
    return 0


def cmd_extract_slide(args: argparse.Namespace) -> int:
    from pptx import Presentation

    src = Path(args.pptx).resolve()
    out = Path(args.out).resolve()
    prs = Presentation(str(src))
    total = len(prs.slides)
    idx0 = args.slide - 1
    if not (0 <= idx0 < total):
        print(f"[ERROR] Slide {args.slide} out of range 1..{total}", file=sys.stderr)
        return 1

    sld_id_lst = prs.slides._sldIdLst
    for i, sld_id in enumerate(list(sld_id_lst)):
        if i != idx0:
            r_id = sld_id.get(f"{R_NS}id")
            prs.part.drop_rel(r_id)
            sld_id_lst.remove(sld_id)

    atomic_save_presentation(prs, out)
    print(f"[OK] Extracted slide {args.slide}/{total} -> {out}")
    return 0


def cmd_merge(args: argparse.Namespace) -> int:
    """Losslessly merge single-slide PPTX files sharing the same master/layout."""
    etree = _get_etree()
    from pptx import Presentation

    slide_files = [Path(p).resolve() for p in args.slides]
    if not slide_files:
        print("[ERROR] Provide at least one input PPTX.", file=sys.stderr)
        return 1

    for sf in slide_files:
        errs, _ = verify_pptx_zip_and_media(sf)
        if errs:
            print(f"[ERROR] Input slide {sf} failed integrity check:\n  " + "\n  ".join(errs), file=sys.stderr)
            return 1

    base_prs = Presentation(str(slide_files[0]))
    if len(base_prs.slides) != 1:
        print(f"[ERROR] Expected 1 slide in {slide_files[0]}, got {len(base_prs.slides)}", file=sys.stderr)
        return 1

    for sf in slide_files[1:]:
        src_prs = Presentation(str(sf))
        if len(src_prs.slides) != 1:
            print(f"[ERROR] Expected 1 slide in {sf}, got {len(src_prs.slides)}", file=sys.stderr)
            return 1
        src_slide = src_prs.slides[0]
        dst_layout = base_prs.slides[0].slide_layout
        new_slide = base_prs.slides.add_slide(dst_layout)

        # Clear placeholder shapes on new slide
        for sp in list(new_slide.shapes._spTree):
            tag = etree.QName(sp).localname
            if tag not in {"nvGrpSpPr", "grpSpPr"}:
                new_slide.shapes._spTree.remove(sp)

        # Copy non-layout/non-notes relationships and build rId remap
        rid_map: dict[str, str] = {}
        for r_id, rel in src_slide.part.rels.items():
            if rel.reltype.endswith("/slideLayout") or rel.reltype.endswith("/notesSlide"):
                continue
            if rel.is_external:
                new_rid = new_slide.part.relate_to(rel.target_ref, rel.reltype, is_external=True)
            else:
                # Re-add binary image/media parts via package image store for clean dedup & naming
                if rel.reltype.endswith("/image"):
                    blob = rel.target_part.blob
                    image_part, new_rid = new_slide.part.get_or_add_image_part(io.BytesIO(blob))
                else:
                    new_rid = new_slide.part.relate_to(rel.target_part, rel.reltype)
            rid_map[r_id] = new_rid

        # Clone shape tree elements and remap embedded rIds
        for el in src_slide.shapes._spTree:
            tag = etree.QName(el).localname
            if tag in {"nvGrpSpPr", "grpSpPr"}:
                continue
            cloned = etree.fromstring(etree.tostring(el))
            for node in cloned.iter():
                for attr_name, attr_val in list(node.attrib.items()):
                    if attr_val in rid_map and attr_name.startswith(R_NS):
                        node.set(attr_name, rid_map[attr_val])
            new_slide.shapes._spTree.append(cloned)

    out = Path(args.out).resolve()
    atomic_save_presentation(base_prs, out)
    print(f"[OK] Losslessly merged {len(slide_files)} clean slides -> {out}")
    return 0


# ---------------------------------------------------------------------------
# Demo generator: 20.0 x 8.0 in publication-grade CS Method Architecture PPTX
# ---------------------------------------------------------------------------
def _set_no_shadow(shape) -> None:
    etree = _get_etree()
    sp_pr = shape._element.spPr
    for ef in list(sp_pr.findall(f"{A_NS}effectLst")):
        sp_pr.remove(ef)
    etree.SubElement(sp_pr, f"{A_NS}effectLst")


def _add_round_box(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    fill_rgb,
    line_rgb=None,
    line_pt: float = 1.5,
    adj: float = 0.10,
    dash: str | None = None,
):
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.util import Inches, Pt

    shp = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    if shp.adjustments:
        shp.adjustments[0] = adj
    if fill_rgb is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill_rgb
    if line_rgb is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line_rgb
        shp.line.width = Pt(line_pt)
        if dash:
            etree = _get_etree()
            ln = shp._element.spPr.find(f"{A_NS}ln")
            if ln is not None:
                pd = etree.SubElement(ln, f"{A_NS}prstDash")
                pd.set("val", dash)
    _set_no_shadow(shp)
    return shp


def _add_rect(slide, x, y, w, h, fill_rgb, line_rgb=None, line_pt=1.0):
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.util import Inches, Pt

    shp = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_rgb
    if line_rgb is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line_rgb
        shp.line.width = Pt(line_pt)
    _set_no_shadow(shp)
    return shp


def _add_textbox(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    lines: list[tuple[str, float, bool, object]],
    align=None,
    cn_font: str = "Songti SC",
    latin_font: str = "Times New Roman",
):
    from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
    from pptx.util import Inches, Pt

    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    target_align = align if align is not None else PP_ALIGN.CENTER

    for idx, (text, sz, bold, color) in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = target_align
        run = p.add_run()
        run.text = text
        run.font.size = Pt(sz)
        run.font.bold = bold
        run.font.color.rgb = color
        if not is_emoji_only(text):
            rpr = run._r.get_or_add_rPr()
            set_rpr_fonts_strict(rpr, cn_font, latin_font)
    return tb


def _add_arrow(
    slide,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    color,
    pt: float = 1.5,
    dash: str | None = None,
    sz: str = "lg",
):
    from pptx.enum.shapes import MSO_CONNECTOR
    from pptx.util import Inches, Pt

    conn = slide.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2)
    )
    conn.line.color.rgb = color
    conn.line.width = Pt(pt)
    ln = conn._element.spPr.find(f"{A_NS}ln")
    if ln is not None:
        etree = _get_etree()
        if dash:
            pd = etree.SubElement(ln, f"{A_NS}prstDash")
            pd.set("val", dash)
        te = etree.SubElement(ln, f"{A_NS}tailEnd")
        te.set("type", "triangle")
        te.set("w", sz)
        te.set("len", sz)
    _set_no_shadow(conn)
    return conn


def _add_block_arrow(slide, x: float, y: float, w: float, h: float, fill_rgb, line_rgb):
    """Exact 7-point polygon block arrow (consistent across PowerPoint & QuickLook)."""
    from pptx.util import Inches, Pt

    shaft_h = h * 0.44
    head_w = min(h * 0.85, w * 0.16)
    y_top = (h - shaft_h) / 2.0
    y_bot = y_top + shaft_h
    x_neck = w - head_w
    pts = [
        (0.0, y_top),
        (x_neck, y_top),
        (x_neck, 0.0),
        (w, h / 2.0),
        (x_neck, h),
        (x_neck, y_bot),
        (0.0, y_bot),
    ]
    fb = slide.shapes.build_freeform(Inches(x + pts[0][0]), Inches(y + pts[0][1]))
    fb.add_line_segments([(Inches(x + px), Inches(y + py)) for px, py in pts[1:]], close=True)
    shp = fb.convert_to_shape()
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_rgb
    shp.line.color.rgb = line_rgb
    shp.line.width = Pt(1.0)
    _set_no_shadow(shp)
    return shp


def _add_polyline_arrow(slide, points: list[tuple[float, float]], color, pt: float = 1.5, dash: str | None = None):
    from pptx.util import Inches, Pt

    fb = slide.shapes.build_freeform(Inches(points[0][0]), Inches(points[0][1]))
    fb.add_line_segments([(Inches(px), Inches(py)) for px, py in points[1:]], close=False)
    shp = fb.convert_to_shape()
    shp.fill.background()
    shp.line.color.rgb = color
    shp.line.width = Pt(pt)
    ln = shp._element.spPr.find(f"{A_NS}ln")
    if ln is not None:
        etree = _get_etree()
        if dash:
            pd = etree.SubElement(ln, f"{A_NS}prstDash")
            pd.set("val", dash)
        te = etree.SubElement(ln, f"{A_NS}tailEnd")
        te.set("type", "triangle")
        te.set("w", "lg")
        te.set("len", "lg")
    _set_no_shadow(shp)
    return shp


def cmd_demo(args: argparse.Namespace) -> int:
    etree = _get_etree()
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.enum.text import PP_ALIGN
    from pptx.util import Inches, Pt

    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))

    # Locked academic palette (harmonized across method chapters)
    C_BLACK = RGBColor(0x18, 0x1A, 0x1F)
    C_DARK = RGBColor(0x2F, 0x3A, 0x4A)
    C_GRAY = RGBColor(0x64, 0x70, 0x80)
    C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
    C_POLICY_BG = RGBColor(0xC7, 0xD5, 0xED)
    C_REF_BG = RGBColor(0xEC, 0xF1, 0xF9)
    C_BLUE_STEP = RGBColor(0xA1, 0xB8, 0xE1)
    C_BLUE_EDGE = RGBColor(0x2F, 0x55, 0x97)
    C_BLUE_SOFT = RGBColor(0xEE, 0xF4, 0xFC)
    C_ROSE_BAR = RGBColor(0xF9, 0xDE, 0xDC)
    C_ROSE_LN = RGBColor(0xC9, 0x62, 0x5B)
    C_ROSE_TXT = RGBColor(0x8C, 0x26, 0x20)
    C_CORAL_BG = RGBColor(0xFD, 0xEC, 0xE8)
    C_CORAL_LN = RGBColor(0xD8, 0x4F, 0x3D)
    C_RED = RGBColor(0xB8, 0x1D, 0x18)
    C_GREEN_PNL = RGBColor(0xF6, 0xFB, 0xF3)
    C_GREEN_LN = RGBColor(0x70, 0xAD, 0x47)
    C_GREEN_TXT = RGBColor(0x3B, 0x6E, 0x22)
    C_GREEN_PILL = RGBColor(0xE8, 0xF4, 0xE1)
    C_BLUSH_BG = RGBColor(0xFF, 0xF5, 0xF5)
    C_ORANGE_BG = RGBColor(0xFA, 0xD8, 0xC1)
    C_ORANGE_LN = RGBColor(0xED, 0x7D, 0x31)

    prs = Presentation()
    prs.slide_width = Inches(20.0)
    prs.slide_height = Inches(8.0)
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # Top dashed green optimization feedback loop
    _add_polyline_arrow(
        slide,
        [(17.40, 1.05), (17.40, 0.36), (10.72, 0.36), (10.72, 2.86)],
        color=C_GREEN_LN,
        pt=1.6,
        dash="dash",
    )
    _add_round_box(slide, 12.10, 0.16, 4.10, 0.40, fill_rgb=C_GREEN_PILL, line_rgb=C_GREEN_LN, line_pt=1.0, adj=0.4)
    _add_textbox(
        slide,
        12.16,
        0.18,
        3.98,
        0.36,
        [(cfg["feedback_loop_title"], 12.5, True, C_GREEN_TXT)],
    )

    # Far-left Input Node u
    ov = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.24), Inches(2.90), Inches(0.76), Inches(0.76))
    ov.fill.solid()
    ov.fill.fore_color.rgb = C_ORANGE_BG
    ov.line.color.rgb = C_ORANGE_LN
    ov.line.width = Pt(1.5)
    _set_no_shadow(ov)
    _add_textbox(slide, 0.24, 2.90, 0.76, 0.76, [("u", 16.0, True, C_BLACK)])
    _add_textbox(slide, 0.08, 3.70, 1.08, 0.34, [(cfg["input_node_label"], 11.0, True, C_DARK)])
    _add_arrow(slide, 1.02, 3.28, 1.24, 3.28, color=C_BLACK, pt=1.5)

    # Bottom-left 0.5pt lgDashDotDot Legend box (aligned with blush panel y=5.00..7.72)
    _add_round_box(
        slide,
        0.18,
        5.00,
        3.10,
        2.72,
        fill_rgb=C_WHITE,
        line_rgb=C_BLACK,
        line_pt=0.5,
        adj=0.06,
        dash="lgDashDotDot",
    )
    _add_textbox(slide, 0.30, 5.14, 2.86, 0.34, [("图例说明", 11.8, True, C_BLACK)], align=PP_ALIGN.LEFT)
    dot_colors = [C_BLUE_STEP, C_REF_BG, C_CORAL_LN, C_GREEN_LN]
    for i, item in enumerate(cfg["legend"][:4]):
        ly = 5.62 + i * 0.48
        _add_rect(slide, 0.32, ly + 0.08, 0.20, 0.16, fill_rgb=dot_colors[i], line_rgb=C_DARK, line_pt=0.6)
        _add_textbox(slide, 0.60, ly, 2.60, 0.34, [(item, 9.6, False, C_DARK)], align=PP_ALIGN.LEFT)

    # Left-Center Big Panel (x=1.28..9.36, y=1.05..4.68 for upper chain + y=4.95..7.72 for snapshots)
    lp = cfg["left_panel"]
    _add_round_box(slide, 1.28, 1.05, 8.08, 3.63, fill_rgb=C_BLUE_SOFT, line_rgb=C_BLUE_EDGE, line_pt=1.5, adj=0.04)
    _add_textbox(slide, 1.44, 1.12, 7.76, 0.42, [(lp["title"], 14.5, True, C_BLUE_EDGE)], align=PP_ALIGN.LEFT)

    # 7-point custom block timeline arrow
    _add_block_arrow(slide, 1.54, 1.62, 7.56, 0.36, fill_rgb=C_POLICY_BG, line_rgb=C_BLUE_EDGE)
    _add_textbox(slide, 3.80, 1.64, 3.10, 0.30, [(lp.get("timeline_label", "时序演化轨迹 t"), 10.5, True, C_BLUE_EDGE)])

    col_xs = [2.42, 4.34, 6.26, 8.18]
    for idx, step in enumerate(lp["steps"][:4]):
        cx = col_xs[idx]
        hi = bool(step.get("highlight"))
        fill_c = C_CORAL_BG if hi else C_WHITE
        edge_c = C_CORAL_LN if hi else C_BLUE_EDGE
        _add_round_box(slide, cx - 0.84, 2.12, 1.68, 1.44, fill_rgb=fill_c, line_rgb=edge_c, line_pt=(1.6 if hi else 1.2), adj=0.10)
        _add_textbox(
            slide,
            cx - 0.80,
            2.18,
            1.60,
            0.32,
            [(step["step_label"], 10.5, True, C_RED if hi else C_BLUE_EDGE)],
        )
        summary_lines = [(ln, 10.0, hi, C_RED if hi else C_DARK) for ln in step["summary"].splitlines()]
        _add_textbox(slide, cx - 0.80, 2.54, 1.60, 0.56, summary_lines)
        _add_round_box(
            slide,
            cx - 0.72,
            3.18,
            1.44,
            0.28,
            fill_rgb=C_CORAL_LN if hi else C_BLUE_STEP,
            line_rgb=C_RED if hi else C_BLUE_EDGE,
            line_pt=0.9,
            adj=0.25,
        )
        _add_textbox(slide, cx - 0.70, 3.19, 1.40, 0.26, [(step["chip"], 9.5, True, C_WHITE if hi else C_BLACK)])
        if idx < 3:
            _add_arrow(slide, cx + 0.86, 2.84, col_xs[idx + 1] - 0.86, 2.84, color=C_BLUE_EDGE, pt=1.25, sz="sm")

    # Wide rose bar: multi-turn reasoning chain
    _add_round_box(slide, 1.54, 3.92, 7.56, 0.52, fill_rgb=C_ROSE_BAR, line_rgb=C_ROSE_LN, line_pt=1.35, adj=0.22)
    _add_textbox(slide, 1.64, 3.96, 7.36, 0.44, [(lp["chain_bar_label"], 12.5, True, C_ROSE_TXT)])
    for cx in col_xs:
        _add_arrow(slide, cx, 3.90, cx, 3.58, color=C_BLACK, pt=1.2, sz="sm")

    # Bottom mini graph snapshots inside blush panel (x=3.52..9.36, y=5.00..7.72)
    _add_round_box(slide, 3.52, 5.00, 5.84, 2.72, fill_rgb=C_BLUSH_BG, line_rgb=None, adj=0.05)
    _add_textbox(slide, 3.68, 5.10, 5.50, 0.36, [(lp.get("sub_title", "动态演化邻域序列（t₁ → t₄）"), 12.2, True, C_ROSE_TXT)], align=PP_ALIGN.LEFT)
    snap_xs = [4.26, 5.68, 7.10, 8.52]
    sub_items = lp.get("sub_items")
    for i, sx in enumerate(snap_xs):
        if sub_items and i < len(sub_items):
            item = sub_items[i]
            hi = bool(item.get("highlight", False))
            t_lbl = item.get("title", f"t{i + 1}")
            s_lbl = item.get("sub", "")
        else:
            hi = i == 2
            t_lbl = f"t{i + 1}"
            s_lbl = "演化峰 ↑" if hi else f"{i + 2} 节点"
        oval = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(sx - 0.58), Inches(5.68), Inches(1.16), Inches(1.68))
        oval.fill.solid()
        oval.fill.fore_color.rgb = C_CORAL_BG if hi else C_WHITE
        oval.line.color.rgb = C_CORAL_LN if hi else C_DARK
        oval.line.width = Pt(1.35 if hi else 1.0)
        ln = oval._element.spPr.find(f"{A_NS}ln")
        if ln is not None:
            pd = etree.SubElement(ln, f"{A_NS}prstDash")
            pd.set("val", "dash")
        _set_no_shadow(oval)
        _add_textbox(
            slide,
            sx - 0.52,
            5.86,
            1.04,
            1.30,
            [(t_lbl, 11.5, True, C_RED if hi else C_DARK), (s_lbl, 9.8, hi, C_RED if hi else C_GRAY)],
        )
        if i < 3:
            _add_arrow(slide, sx + 0.60, 6.52, snap_xs[i + 1] - 0.60, 6.52, color=C_BLUE_EDGE, pt=1.15, sz="sm")
    _add_arrow(slide, 6.44, 4.98, 6.44, 4.70, color=C_BLACK, pt=1.35, sz="sm")

    # Middle Column: Twin Student / Teacher Boxes + Distribution Alignment
    mm = cfg["middle_models"]
    _add_arrow(slide, 9.38, 3.60, 9.72, 3.35, color=C_BLACK, pt=1.5)
    _add_arrow(slide, 9.38, 4.10, 9.72, 5.10, color=C_BLACK, pt=1.5)

    # Student box
    _add_round_box(slide, 9.74, 2.88, 2.02, 1.12, fill_rgb=C_POLICY_BG, line_rgb=C_BLACK, line_pt=1.5, adj=0.12)
    _add_textbox(
        slide,
        9.82,
        2.96,
        1.86,
        0.96,
        [(mm["student_title"], 12.0, True, C_BLACK), (mm["student_sub"], 9.5, False, C_BLUE_EDGE)],
    )
    if mm.get("student_badge"):
        _add_textbox(slide, 11.34, 2.74, 0.48, 0.30, [(mm["student_badge"], 9.0, True, C_RED)])

    # Shared pill
    _add_round_box(slide, 9.94, 4.16, 1.62, 0.30, fill_rgb=C_BLUE_SOFT, line_rgb=C_BLUE_EDGE, line_pt=0.9, adj=0.35)
    _add_textbox(slide, 9.96, 4.17, 1.58, 0.28, [(mm["shared_pill"], 9.5, True, C_BLUE_EDGE)])

    # Teacher box
    _add_round_box(slide, 9.74, 4.62, 2.02, 1.12, fill_rgb=C_REF_BG, line_rgb=C_BLACK, line_pt=1.5, adj=0.12)
    _add_textbox(
        slide,
        9.82,
        4.70,
        1.86,
        0.96,
        [(mm["teacher_title"], 12.0, True, C_BLACK), (mm["teacher_sub"], 9.5, False, C_GRAY)],
    )
    if mm.get("teacher_badge"):
        _add_textbox(slide, 11.34, 4.48, 0.48, 0.30, [(mm["teacher_badge"], 9.0, True, C_BLUE_EDGE)])

    # Alignment box
    _add_arrow(slide, 11.78, 3.44, 12.18, 4.02, color=C_BLACK, pt=1.5)
    _add_arrow(slide, 11.78, 5.18, 12.18, 4.60, color=C_BLACK, pt=1.5)
    _add_round_box(slide, 12.20, 3.12, 2.48, 2.40, fill_rgb=C_WHITE, line_rgb=C_BLUE_EDGE, line_pt=1.4, adj=0.08)
    _add_textbox(slide, 12.28, 3.20, 2.32, 0.34, [(mm["align_title"], 12.0, True, C_BLUE_EDGE)])
    # Pictorial mini KL bars (normal token low vs turning token high)
    _add_round_box(slide, 12.36, 3.64, 2.16, 0.56, fill_rgb=C_BLUE_SOFT, line_rgb=C_BLUE_EDGE, line_pt=0.8, adj=0.15)
    _add_textbox(slide, 12.42, 3.68, 2.04, 0.48, [(mm.get("align_top", "常规词元 · 低散度"), 9.8, False, C_DARK)])
    _add_round_box(slide, 12.36, 4.30, 2.16, 0.56, fill_rgb=C_CORAL_BG, line_rgb=C_CORAL_LN, line_pt=1.0, adj=0.15)
    _add_textbox(slide, 12.42, 4.34, 2.04, 0.48, [(mm.get("align_bot", "转折词元 · 高散度 ↑"), 9.8, True, C_RED)])
    _add_round_box(slide, 12.44, 5.00, 2.00, 0.36, fill_rgb=C_GREEN_PILL, line_rgb=C_GREEN_LN, line_pt=0.85, adj=0.35)
    _add_textbox(slide, 12.48, 5.02, 1.92, 0.32, [(mm["align_pill"], 9.5, True, C_GREEN_TXT)])

    # Arrow to Right Featured Green Panel
    _add_arrow(slide, 14.70, 4.32, 15.04, 4.32, color=C_GREEN_LN, pt=1.6)

    # Right Featured Green Panel (x=15.06..19.82, y=1.05..7.72)
    rp = cfg["right_panel"]
    _add_round_box(slide, 15.06, 1.05, 4.76, 6.67, fill_rgb=C_GREEN_PNL, line_rgb=C_GREEN_LN, line_pt=1.75, adj=0.04)
    _add_textbox(slide, 15.22, 1.12, 4.44, 0.40, [(rp["title"], 14.5, True, C_GREEN_TXT)], align=PP_ALIGN.LEFT)

    # Sub-card 1: Stage-level evolution weighting
    _add_round_box(slide, 15.22, 1.58, 4.44, 1.54, fill_rgb=C_WHITE, line_rgb=C_GREEN_LN, line_pt=1.0, adj=0.08)
    _add_textbox(slide, 15.34, 1.62, 3.00, 0.30, [(rp["card1_title"], 11.8, True, C_GREEN_TXT)], align=PP_ALIGN.LEFT)
    _add_round_box(slide, 18.64, 1.64, 0.90, 0.25, fill_rgb=C_ORANGE_BG, line_rgb=C_ORANGE_LN, line_pt=0.8, adj=0.35)
    _add_textbox(slide, 18.66, 1.65, 0.86, 0.23, [(rp["card1_badge"], 9.0, True, C_DARK)])
    base_y = 2.86
    for i, bar in enumerate(rp["card1_bars"][:4]):
        bh = float(bar["height"]) * 0.84
        bx = 15.46 + i * 0.48
        peak = bool(bar.get("peak"))
        _add_rect(
            slide,
            bx,
            base_y - bh,
            0.30,
            bh,
            fill_rgb=C_CORAL_LN if peak else C_BLUE_STEP,
            line_rgb=C_RED if peak else C_BLUE_EDGE,
            line_pt=0.9,
        )
        _add_textbox(slide, bx - 0.04, base_y + 0.02, 0.38, 0.22, [(bar["label"], 9.5, peak, C_RED if peak else C_DARK)])
    _add_round_box(slide, 17.64, 2.18, 1.72, 0.38, fill_rgb=C_ORANGE_BG, line_rgb=C_ORANGE_LN, line_pt=0.85, adj=0.35)
    _add_textbox(slide, 17.68, 2.20, 1.64, 0.34, [(rp["card1_tag"], 10.0, True, C_BLACK)])

    # Sub-card 2: Token-level semantic turning-point heatmap
    _add_round_box(slide, 15.22, 3.22, 4.44, 1.88, fill_rgb=C_WHITE, line_rgb=C_GREEN_LN, line_pt=1.0, adj=0.08)
    _add_textbox(slide, 15.34, 3.26, 3.00, 0.30, [(rp["card2_title"], 11.8, True, C_GREEN_TXT)], align=PP_ALIGN.LEFT)
    _add_round_box(slide, 18.64, 3.28, 0.90, 0.25, fill_rgb=C_CORAL_BG, line_rgb=C_CORAL_LN, line_pt=0.8, adj=0.35)
    _add_textbox(slide, 18.66, 3.29, 0.86, 0.23, [(rp["card2_badge"], 9.0, True, C_RED)])
    heat_pal = [
        RGBColor(0xF2, 0xF5, 0xFA),
        RGBColor(0xFA, 0xEC, 0xD8),
        RGBColor(0xFA, 0xCB, 0xB4),
        RGBColor(0xEE, 0x7A, 0x64),
        RGBColor(0xC0, 0x22, 0x1A),
    ]
    bar_heights = [0.08, 0.14, 0.20, 0.30, 0.38]
    for ci, tok in enumerate(rp["card2_tokens"][:6]):
        lvl = max(0, min(4, int(tok["level"])))
        cx0 = 15.34 + ci * 0.71
        _add_round_box(slide, cx0, 3.66, 0.64, 0.32, fill_rgb=heat_pal[lvl], line_rgb=C_DARK, line_pt=0.8, adj=0.22)
        _add_textbox(slide, cx0, 3.67, 0.64, 0.30, [(tok["text"], 9.8, lvl >= 3, C_WHITE if lvl >= 3 else C_DARK)])
        bh = bar_heights[lvl]
        _add_rect(slide, cx0 + 0.16, 4.46 - bh, 0.32, bh, fill_rgb=heat_pal[lvl], line_rgb=C_DARK, line_pt=0.6)
    _add_rect(slide, 15.34, 4.46, 4.20, 0.015, fill_rgb=C_GRAY, line_rgb=None)
    _add_round_box(slide, 16.58, 4.62, 1.72, 0.34, fill_rgb=C_CORAL_BG, line_rgb=C_CORAL_LN, line_pt=0.8, adj=0.35)
    _add_textbox(slide, 16.62, 4.64, 1.64, 0.30, [(rp["card2_tag"], 9.8, True, C_RED)])

    # Sub-card 3: 2D Matrix Contrast + Final Objective Pill
    _add_round_box(slide, 15.22, 5.20, 4.44, 2.38, fill_rgb=C_WHITE, line_rgb=C_GREEN_LN, line_pt=1.0, adj=0.08)
    _add_textbox(slide, 15.34, 5.24, 3.40, 0.30, [(rp["card3_title"], 11.8, True, C_GREEN_TXT)], align=PP_ALIGN.LEFT)

    # Left card: Uniform baseline
    _add_round_box(slide, 15.34, 5.62, 1.92, 0.74, fill_rgb=C_BLUSH_BG, line_rgb=C_ROSE_LN, line_pt=0.85, adj=0.12)
    _add_textbox(
        slide,
        15.38,
        5.66,
        0.92,
        0.64,
        [(rp["baseline_label"], 9.2, True, C_RED), (rp["baseline_sub"], 8.5, False, C_GRAY)],
        align=PP_ALIGN.LEFT,
    )
    for rr in range(3):
        for cc in range(5):
            _add_rect(
                slide,
                16.30 + cc * 0.175,
                5.72 + rr * 0.18,
                0.15,
                0.145,
                fill_rgb=C_POLICY_BG,
                line_rgb=C_BLUE_EDGE,
                line_pt=0.45,
            )

    _add_arrow(slide, 17.30, 5.99, 17.56, 5.99, color=C_GREEN_LN, pt=1.4, sz="sm")

    # Right card: Dual-granularity focus
    _add_round_box(slide, 17.60, 5.62, 1.94, 0.74, fill_rgb=C_GREEN_PNL, line_rgb=C_GREEN_LN, line_pt=0.95, adj=0.12)
    _add_textbox(
        slide,
        17.64,
        5.66,
        0.90,
        0.64,
        [(rp["method_label"], 9.2, True, C_GREEN_TXT), (rp["method_sub"], 8.5, True, C_GREEN_TXT)],
        align=PP_ALIGN.LEFT,
    )
    grid = [[0, 0, 1, 1, 0], [0, 1, 2, 3, 1], [1, 2, 4, 4, 2]]
    for rr in range(3):
        for cc in range(5):
            lvl = grid[rr][cc]
            _add_rect(
                slide,
                18.56 + cc * 0.175,
                5.72 + rr * 0.18,
                0.15,
                0.145,
                fill_rgb=heat_pal[lvl],
                line_rgb=C_RED if lvl >= 3 else C_GRAY,
                line_pt=0.45,
            )

    # Objective pill
    _add_round_box(slide, 15.34, 6.56, 4.20, 0.84, fill_rgb=C_GREEN_PILL, line_rgb=C_GREEN_LN, line_pt=1.25, adj=0.16)
    _add_textbox(slide, 15.44, 6.64, 4.00, 0.68, [(rp["loss_text"], 11.5, True, C_BLACK)])

    out_path = Path(args.out).resolve()
    atomic_save_presentation(prs, out_path)
    print(f"[OK] Generated editable CS method architecture demo -> {out_path}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="PPTX/OOXML toolkit for CS thesis chapter method architecture diagrams."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_audit = sub.add_parser("audit", help="Deep ZIP CRC-32, media, rId, rPr order, and font audit")
    p_audit.add_argument("--pptx", required=True, help="Path to target .pptx file")
    p_audit.set_defaults(func=cmd_audit)

    p_fix = sub.add_parser("fix-fonts", help="Atomically normalize Chinese/Latin fonts in strict ECMA-376 order")
    p_fix.add_argument("--pptx", required=True, help="Path to target .pptx file")
    p_fix.add_argument("--cn-font", default="Songti SC", help="East Asian serif font (default: Songti SC)")
    p_fix.add_argument("--latin-font", default="Times New Roman", help="Latin/CS serif font (default: Times New Roman)")
    p_fix.add_argument("--slides", default=None, help="Comma-separated 1-based slide indices (default: all)")
    p_fix.add_argument("--no-backup", action="store_true", help="Skip creating .bak.pptx backup")
    p_fix.set_defaults(func=cmd_fix_fonts)

    p_tex = sub.add_parser("render-latex", help="Render 600 DPI transparent tightly-cropped STIX LaTeX PNG")
    p_tex.add_argument("--expr", required=True, help="LaTeX math expression")
    p_tex.add_argument("--out", required=True, help="Output PNG path")
    p_tex.add_argument("--dpi", type=int, default=600, help="Output DPI (default: 600)")
    p_tex.add_argument("--fontset", default="stix", help="matplotlib mathtext fontset (default: stix)")
    p_tex.add_argument("--fontsize", type=float, default=20.0, help="Font size in points")
    p_tex.add_argument("--color", default="#181A1F", help="Formula text color hex")
    p_tex.add_argument("--pad", type=int, default=8, help="Transparent padding pixels around crop")
    p_tex.set_defaults(func=cmd_render_latex)

    p_ext = sub.add_parser("extract-slide", help="Extract one slide cleanly for QA rendering or backup")
    p_ext.add_argument("--pptx", required=True, help="Source multi-slide .pptx")
    p_ext.add_argument("--slide", type=int, required=True, help="1-based slide index")
    p_ext.add_argument("--out", required=True, help="Output single-slide .pptx")
    p_ext.set_defaults(func=cmd_extract_slide)

    p_merge = sub.add_parser("merge", help="Losslessly merge clean single-slide .pptx files atomically")
    p_merge.add_argument("--slides", nargs="+", required=True, help="Ordered list of clean single-slide .pptx paths")
    p_merge.add_argument("--out", required=True, help="Output merged .pptx path")
    p_merge.set_defaults(func=cmd_merge)

    p_demo = sub.add_parser("demo", help="Generate editable 20x8 in CS method architecture demo from JSON")
    p_demo.add_argument("--config", required=True, help="Path to template JSON config")
    p_demo.add_argument("--out", required=True, help="Output .pptx path")
    p_demo.set_defaults(func=cmd_demo)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
