#!/usr/bin/env python3
"""
1:1 Matplotlib Figure -> Native Editable OOXML PPTX Exporter.

Converts every drawn Matplotlib artist in exact zorder sequence into native
editable PowerPoint OOXML elements (zero external dependencies beyond lxml/PIL/matplotlib):
  - Rectangle / FancyBboxPatch -> native <p:sp> rect / roundRect
  - Circle / Ellipse -> native <p:sp> ellipse
  - Polygon / PathPatch / Arc -> native <p:sp> custGeom (closed/open path)
  - Line2D (2 pts) -> native <p:cxnSp> straightConnector1
  - Line2D (>2 pts) -> native <p:sp> custGeom polyline
  - FancyArrowPatch -> native <p:cxnSp> straightConnector1 with triangle arrowheads
  - Text (plain) -> native editable textbox (Times New Roman + Songti SC, strict rPr order)
  - Text (mathtext $...$) -> 600 DPI transparent STIX formula PNG at exact bounding box
"""
from __future__ import annotations

import io
from pathlib import Path
from typing import Iterable

import matplotlib.colors as mcolors
import numpy as np
from lxml import etree
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.patches import (
    Arc,
    Circle,
    Ellipse,
    FancyArrowPatch,
    FancyBboxPatch,
    PathPatch,
    Polygon,
    Rectangle,
    Wedge,
)
from matplotlib.path import Path as MplPath
from matplotlib.text import Text
from PIL import Image

try:
    from .pptx_ooxml_builder import (
        A, EMU_PER_INCH, EMU_PER_PT, NativePPTXSlide, P, _hex,
        render_stix_formula_png,
    )
except ImportError:  # Support direct execution from this directory.
    from pptx_ooxml_builder import (
        A, EMU_PER_INCH, EMU_PER_PT, NativePPTXSlide, P, _hex,
        render_stix_formula_png,
    )


def _rgba_to_hex_and_alpha(color) -> tuple[str | None, float]:
    if color is None:
        return None, 0.0
    if isinstance(color, str) and color.lower() == "none":
        return None, 0.0
    try:
        r, g, b, a = mcolors.to_rgba(color)
    except Exception:
        return None, 0.0
    if a <= 0.005:
        return None, 0.0
    hx = f"{int(round(r * 255)):02X}{int(round(g * 255)):02X}{int(round(b * 255)):02X}"
    return hx, float(a)


def _dash_from_ls(ls) -> str | None:
    if isinstance(ls, str):
        mapping = {
            "-": None,
            "solid": None,
            "--": "dash",
            "dashed": "dash",
            ":": "dot",
            "dotted": "dot",
            "-.": "dashDot",
            "dashdot": "dashDot",
        }
        return mapping.get(ls, None)
    if isinstance(ls, tuple) and len(ls) == 2 and ls[1] is not None:
        seq = list(ls[1])
        if len(seq) >= 2:
            if seq[0] <= 2.0:
                return "dot"
            return "dash"
    return None


def _add_solid_fill(parent: etree._Element, hex_color: str, alpha: float = 1.0):
    sf = etree.SubElement(parent, f"{A}solidFill")
    clr = etree.SubElement(sf, f"{A}srgbClr")
    clr.set("val", _hex(hex_color))
    if alpha < 0.995:
        al = etree.SubElement(clr, f"{A}alpha")
        al.set("val", str(int(round(max(0.0, min(1.0, alpha)) * 100000))))


def _add_ln(spPr: etree._Element, edge_hex: str | None, edge_alpha: float, lw_pt: float, dash: str | None = None, arrow_end: bool = False, arrow_start: bool = False, arrow_sz: str = "sm"):
    ln = etree.SubElement(spPr, f"{A}ln")
    if edge_hex is None or lw_pt <= 0.0:
        etree.SubElement(ln, f"{A}noFill")
        return ln
    ln.set("w", str(max(1, int(round(lw_pt * EMU_PER_PT)))))
    ln.set("cap", "flat")
    ln.set("cmpd", "sng")
    _add_solid_fill(ln, edge_hex, edge_alpha)
    if dash:
        pd = etree.SubElement(ln, f"{A}prstDash")
        pd.set("val", dash)
    if arrow_start:
        he = etree.SubElement(ln, f"{A}headEnd")
        he.set("type", "triangle")
        he.set("w", arrow_sz)
        he.set("len", arrow_sz)
    if arrow_end:
        te = etree.SubElement(ln, f"{A}tailEnd")
        te.set("type", "triangle")
        te.set("w", arrow_sz)
        te.set("len", arrow_sz)
    return ln


def _make_cust_geom_shape(
    slide: NativePPTXSlide,
    pts_in: list[tuple[float, float]],
    closed: bool,
    fill_hex: str | None,
    fill_alpha: float,
    edge_hex: str | None,
    edge_alpha: float,
    lw_pt: float,
    dash: str | None = None,
    name: str = "Poly",
):
    if len(pts_in) < 2:
        return None
    xs = [p[0] for p in pts_in]
    ys = [p[1] for p in pts_in]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    w = max(0.002, max_x - min_x)
    h = max(0.002, max_y - min_y)

    # Use integer coordinate space 0..100000
    scale_x = 100000.0
    scale_y = 100000.0

    def px(x):
        return str(int(round((x - min_x) / w * scale_x)))

    def py(y):
        return str(int(round((y - min_y) / h * scale_y)))

    sid = slide._alloc_id()
    sp = etree.Element(f"{P}sp")
    nv = etree.SubElement(sp, f"{P}nvSpPr")
    cNvPr = etree.SubElement(nv, f"{P}cNvPr")
    cNvPr.set("id", sid)
    cNvPr.set("name", f"{name}_{sid}")
    etree.SubElement(nv, f"{P}cNvSpPr")
    etree.SubElement(nv, f"{P}nvPr")

    spPr = etree.SubElement(sp, f"{P}spPr")
    xfrm = etree.SubElement(spPr, f"{A}xfrm")
    off = etree.SubElement(xfrm, f"{A}off")
    off.set("x", str(int(round(min_x * EMU_PER_INCH))))
    off.set("y", str(int(round(min_y * EMU_PER_INCH))))
    ext = etree.SubElement(xfrm, f"{A}ext")
    ext.set("cx", str(max(1, int(round(w * EMU_PER_INCH)))))
    ext.set("cy", str(max(1, int(round(h * EMU_PER_INCH)))))

    cust = etree.SubElement(spPr, f"{A}custGeom")
    etree.SubElement(cust, f"{A}avLst")
    etree.SubElement(cust, f"{A}gdLst")
    etree.SubElement(cust, f"{A}ahLst")
    etree.SubElement(cust, f"{A}cxnLst")
    rect = etree.SubElement(cust, f"{A}rect")
    rect.set("l", "0")
    rect.set("t", "0")
    rect.set("r", "100000")
    rect.set("b", "100000")
    pathLst = etree.SubElement(cust, f"{A}pathLst")
    p_el = etree.SubElement(pathLst, f"{A}path")
    p_el.set("w", "100000")
    p_el.set("h", "100000")

    mt = etree.SubElement(p_el, f"{A}moveTo")
    pt0 = etree.SubElement(mt, f"{A}pt")
    pt0.set("x", px(pts_in[0][0]))
    pt0.set("y", py(pts_in[0][1]))
    for x, y in pts_in[1:]:
        lt = etree.SubElement(p_el, f"{A}lnTo")
        pt = etree.SubElement(lt, f"{A}pt")
        pt.set("x", px(x))
        pt.set("y", py(y))
    if closed:
        etree.SubElement(p_el, f"{A}close")

    if fill_hex is not None and closed:
        _add_solid_fill(spPr, fill_hex, fill_alpha)
    else:
        etree.SubElement(spPr, f"{A}noFill")

    _add_ln(spPr, edge_hex, edge_alpha, lw_pt, dash=dash)
    etree.SubElement(spPr, f"{A}effectLst")

    # Empty txBody keeps PowerPoint happy
    txBody = etree.SubElement(sp, f"{P}txBody")
    etree.SubElement(txBody, f"{A}bodyPr")
    etree.SubElement(txBody, f"{A}lstStyle")
    p_tx = etree.SubElement(txBody, f"{A}p")
    ep = slide._make_rpr(8.0, False, "#11161D")
    ep.tag = f"{A}endParaRPr"
    p_tx.append(ep)

    slide._shapes.append(sp)
    return sp


def _add_native_rect(
    slide: NativePPTXSlide,
    x: float,
    y: float,
    w: float,
    h: float,
    prst: str,
    fill_hex: str | None,
    fill_alpha: float,
    edge_hex: str | None,
    edge_alpha: float,
    lw_pt: float,
    dash: str | None = None,
    adj: float | None = None,
    name: str = "Rect",
):
    sid = slide._alloc_id()
    sp = etree.Element(f"{P}sp")
    nv = etree.SubElement(sp, f"{P}nvSpPr")
    cNvPr = etree.SubElement(nv, f"{P}cNvPr")
    cNvPr.set("id", sid)
    cNvPr.set("name", f"{name}_{sid}")
    etree.SubElement(nv, f"{P}cNvSpPr")
    etree.SubElement(nv, f"{P}nvPr")

    spPr = etree.SubElement(sp, f"{P}spPr")
    xfrm = etree.SubElement(spPr, f"{A}xfrm")
    off = etree.SubElement(xfrm, f"{A}off")
    off.set("x", str(int(round(x * EMU_PER_INCH))))
    off.set("y", str(int(round(y * EMU_PER_INCH))))
    ext = etree.SubElement(xfrm, f"{A}ext")
    ext.set("cx", str(max(1, int(round(w * EMU_PER_INCH)))))
    ext.set("cy", str(max(1, int(round(h * EMU_PER_INCH)))))

    prstGeom = etree.SubElement(spPr, f"{A}prstGeom")
    prstGeom.set("prst", prst)
    avLst = etree.SubElement(prstGeom, f"{A}avLst")
    if adj is not None and prst == "roundRect":
        gd = etree.SubElement(avLst, f"{A}gd")
        gd.set("name", "adj")
        gd.set("fmla", f"val {int(round(max(0.0, min(0.5, adj)) * 100000))}")

    if fill_hex is None:
        etree.SubElement(spPr, f"{A}noFill")
    else:
        _add_solid_fill(spPr, fill_hex, fill_alpha)

    _add_ln(spPr, edge_hex, edge_alpha, lw_pt, dash=dash)
    etree.SubElement(spPr, f"{A}effectLst")

    txBody = etree.SubElement(sp, f"{P}txBody")
    etree.SubElement(txBody, f"{A}bodyPr")
    etree.SubElement(txBody, f"{A}lstStyle")
    p_tx = etree.SubElement(txBody, f"{A}p")
    ep = slide._make_rpr(8.0, False, "#11161D")
    ep.tag = f"{A}endParaRPr"
    p_tx.append(ep)

    slide._shapes.append(sp)
    return sp


def _add_native_text_or_math(
    slide: NativePPTXSlide,
    txt: Text,
    renderer,
    fig_h_in: float,
    to_in,
    scale_pt: float,
    dpi_for_math: int = 600,
):
    s = txt.get_text()
    if not s or not s.strip():
        return
    if not txt.get_visible():
        return

    color_hex, color_alpha = _rgba_to_hex_and_alpha(txt.get_color())
    if color_hex is None:
        return
    fsize_pt = float(txt.get_fontsize()) * scale_pt
    weight = txt.get_weight()
    bold = weight in ("bold", "semibold", "heavy", "black", 600, 700, 800, 900)
    ha = txt.get_ha()
    va = txt.get_va()

    # Exact bounding box in display pixels -> slide inches
    bbox = txt.get_window_extent(renderer=renderer)
    x0_in, y0_in = to_in(bbox.x0, bbox.y1)  # top-left
    x1_in, y1_in = to_in(bbox.x1, bbox.y0)  # bottom-right
    w_in = max(0.02, x1_in - x0_in)
    h_in = max(0.02, y1_in - y0_in)

    # Check if text has Matplotlib mathtext ($...$)
    if "$" in s:
        try:
            png_bytes, aspect = render_stix_formula_png(
                s, fontsize=max(12.0, fsize_pt * 1.8), color=f"#{color_hex}", dpi=dpi_for_math, bold=bold
            )
            # Fit cleanly inside rendered bbox preserving exact aspect ratio
            if w_in / h_in > aspect:
                ih = h_in * 0.98
                iw = ih * aspect
            else:
                iw = w_in * 0.98
                ih = iw / max(0.05, aspect)
            # Respect alignment
            if ha == "left":
                ix = x0_in
            elif ha == "right":
                ix = x1_in - iw
            else:
                ix = x0_in + (w_in - iw) / 2.0
            if va == "top":
                iy = y0_in
            elif va == "bottom":
                iy = y1_in - ih
            else:
                iy = y0_in + (h_in - ih) / 2.0
            slide.add_image_png(png_bytes, ix, iy, iw, ih, name="Formula")
            return
        except Exception:
            pass

    # Optional text bbox background (e.g., threshold badge on dashed line)
    bp = txt.get_bbox_patch()
    if bp is not None and bp.get_visible():
        bfc, bfa = _rgba_to_hex_and_alpha(bp.get_facecolor())
        bec, bea = _rgba_to_hex_and_alpha(bp.get_edgecolor())
        blw = float(bp.get_linewidth()) * scale_pt
        pad_x, pad_y = 0.03, 0.015
        _add_native_rect(
            slide, x0_in - pad_x, y0_in - pad_y, w_in + 2 * pad_x, h_in + 2 * pad_y,
            "rect", bfc, bfa, bec, bea, blw, dash=_dash_from_ls(bp.get_linestyle()), name="TextBg",
        )

    # Expand box horizontally slightly so PowerPoint font metrics never wrap single-line labels
    extra_w = max(0.14, w_in * 0.16)
    extra_h = max(0.05, h_in * 0.22)
    if ha == "left":
        bx = x0_in
        bw = w_in + extra_w
        algn = "l"
    elif ha == "right":
        bx = x0_in - extra_w
        bw = w_in + extra_w
        algn = "r"
    else:
        bx = x0_in - extra_w / 2.0
        bw = w_in + extra_w
        algn = "ctr"

    by = y0_in - extra_h / 2.0
    bh = h_in + extra_h

    raw_lines = s.split("\n")
    lines = [(ln, fsize_pt, bold, color_hex) for ln in raw_lines]

    sid = slide._alloc_id()
    sp = etree.Element(f"{P}sp")
    nv = etree.SubElement(sp, f"{P}nvSpPr")
    cNvPr = etree.SubElement(nv, f"{P}cNvPr")
    cNvPr.set("id", sid)
    cNvPr.set("name", f"Text_{sid}")
    cNvSpPr = etree.SubElement(nv, f"{P}cNvSpPr")
    cNvSpPr.set("txBox", "1")
    etree.SubElement(nv, f"{P}nvPr")

    spPr = etree.SubElement(sp, f"{P}spPr")
    xfrm = etree.SubElement(spPr, f"{A}xfrm")
    off = etree.SubElement(xfrm, f"{A}off")
    off.set("x", str(int(round(bx * EMU_PER_INCH))))
    off.set("y", str(int(round(by * EMU_PER_INCH))))
    ext = etree.SubElement(xfrm, f"{A}ext")
    ext.set("cx", str(max(1, int(round(bw * EMU_PER_INCH)))))
    ext.set("cy", str(max(1, int(round(bh * EMU_PER_INCH)))))

    prstGeom = etree.SubElement(spPr, f"{A}prstGeom")
    prstGeom.set("prst", "rect")
    etree.SubElement(prstGeom, f"{A}avLst")
    etree.SubElement(spPr, f"{A}noFill")
    ln = etree.SubElement(spPr, f"{A}ln")
    etree.SubElement(ln, f"{A}noFill")
    etree.SubElement(spPr, f"{A}effectLst")

    txBody = etree.SubElement(sp, f"{P}txBody")
    bodyPr = etree.SubElement(txBody, f"{A}bodyPr")
    bodyPr.set("wrap", "none")
    bodyPr.set("anchor", "ctr")
    bodyPr.set("lIns", "0")
    bodyPr.set("rIns", "0")
    bodyPr.set("tIns", "0")
    bodyPr.set("bIns", "0")
    etree.SubElement(txBody, f"{A}lstStyle")

    for ln_txt, sz, bld, col in lines:
        p_el = etree.SubElement(txBody, f"{A}p")
        pPr = etree.SubElement(p_el, f"{A}pPr")
        pPr.set("algn", algn)
        r_el = etree.SubElement(p_el, f"{A}r")
        r_el.append(slide._make_rpr(sz, bld, col))
        t_el = etree.SubElement(r_el, f"{A}t")
        t_el.text = ln_txt
        ep = slide._make_rpr(sz, bld, col)
        ep.tag = f"{A}endParaRPr"
        p_el.append(ep)

    slide._shapes.append(sp)


def _path_to_subpaths_in(path: MplPath, trans, to_in) -> list[tuple[list[tuple[float, float]], bool]]:
    """Sample a Matplotlib Path into one or more polyline subpaths in slide inches."""
    verts_disp = trans.transform(path.vertices)
    codes = path.codes
    if codes is None:
        pts = [to_in(v[0], v[1]) for v in verts_disp]
        return [(pts, False)] if len(pts) >= 2 else []

    subpaths = []
    cur = []
    i = 0
    n = len(verts_disp)
    while i < n:
        c = codes[i]
        if c == MplPath.MOVETO:
            if len(cur) >= 2:
                subpaths.append((cur, False))
            cur = [to_in(verts_disp[i][0], verts_disp[i][1])]
            i += 1
        elif c == MplPath.LINETO:
            cur.append(to_in(verts_disp[i][0], verts_disp[i][1]))
            i += 1
        elif c == MplPath.CURVE3 and i + 1 < n and len(cur) >= 1:
            p0 = cur[-1]
            p1 = to_in(verts_disp[i][0], verts_disp[i][1])
            p2 = to_in(verts_disp[i + 1][0], verts_disp[i + 1][1])
            for t in np.linspace(0.0, 1.0, 10)[1:]:
                x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
                y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
                cur.append((float(x), float(y)))
            i += 2
        elif c == MplPath.CURVE4 and i + 2 < n and len(cur) >= 1:
            p0 = cur[-1]
            p1 = to_in(verts_disp[i][0], verts_disp[i][1])
            p2 = to_in(verts_disp[i + 1][0], verts_disp[i + 1][1])
            p3 = to_in(verts_disp[i + 2][0], verts_disp[i + 2][1])
            for t in np.linspace(0.0, 1.0, 12)[1:]:
                x = (1 - t) ** 3 * p0[0] + 3 * (1 - t) ** 2 * t * p1[0] + 3 * (1 - t) * t ** 2 * p2[0] + t ** 3 * p3[0]
                y = (1 - t) ** 3 * p0[1] + 3 * (1 - t) ** 2 * t * p1[1] + 3 * (1 - t) * t ** 2 * p2[1] + t ** 3 * p3[1]
                cur.append((float(x), float(y)))
            i += 3
        elif c == MplPath.CLOSEPOLY:
            if len(cur) >= 2:
                subpaths.append((cur, True))
            cur = []
            i += 1
        else:
            i += 1
    if len(cur) >= 2:
        subpaths.append((cur, False))
    return subpaths


def export_figure_to_pptx(
    fig: Figure,
    ax: Axes,
    out_path: Path,
    slide_width_in: float = 16.0,
    shell_pptx: Path | None = None,
) -> None:
    """
    Export the exact rendered Matplotlib figure (all shapes, arrows, curves,
    vector strips, badges, text, and STIX formulas) 1:1 into a native editable PPTX.
    """
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()

    ax_bbox = ax.get_window_extent(renderer=renderer)
    fig_w_px = max(1.0, ax_bbox.width)
    fig_h_px = max(1.0, ax_bbox.height)
    aspect = fig_h_px / fig_w_px
    slide_h_in = slide_width_in * aspect

    # Scale factor from Matplotlib points to slide points
    fig_w_in_mpl = fig_w_px / fig.dpi
    scale_pt = slide_width_in / max(0.1, fig_w_in_mpl)

    def to_in(x_px: float, y_px: float) -> tuple[float, float]:
        sx = (x_px - ax_bbox.x0) / fig_w_px * slide_width_in
        sy = (ax_bbox.y1 - y_px) / fig_h_px * slide_h_in
        return float(sx), float(sy)

    slide = NativePPTXSlide(
        width_in=slide_width_in,
        height_in=slide_h_in,
        shell_pptx=shell_pptx,
    )

    # Collect all artists in deterministic (zorder, insertion_order)
    items = []
    idx = 0
    for p in ax.patches:
        if p.get_visible():
            items.append((float(p.get_zorder()), idx, "patch", p))
            idx += 1
    for ln in ax.lines:
        if ln.get_visible():
            items.append((float(ln.get_zorder()), idx, "line", ln))
            idx += 1
    for t in ax.texts:
        if t.get_visible():
            items.append((float(t.get_zorder()), idx, "text", t))
            idx += 1

    items.sort(key=lambda it: (it[0], it[1]))

    for _, _, kind, artist in items:
        if kind == "patch":
            fc_hex, fc_a = _rgba_to_hex_and_alpha(artist.get_facecolor())
            ec_hex, ec_a = _rgba_to_hex_and_alpha(artist.get_edgecolor())
            lw_pt = float(artist.get_linewidth()) * scale_pt
            dash = _dash_from_ls(artist.get_linestyle())

            if isinstance(artist, FancyArrowPatch):
                # Read endpoints from arrow's _posA_posB or path vertices
                if getattr(artist, "_posA_posB", None) is not None:
                    pA, pB = artist._posA_posB
                    x1_px, y1_px = artist.get_transform().transform(pA)
                    x2_px, y2_px = artist.get_transform().transform(pB)
                else:
                    verts = artist.get_path().vertices
                    x1_px, y1_px = artist.get_transform().transform(verts[0])
                    x2_px, y2_px = artist.get_transform().transform(verts[-1])
                x1, y1 = to_in(x1_px, y1_px)
                x2, y2 = to_in(x2_px, y2_px)
                arrowstyle = str(artist.get_arrowstyle())
                both = "<->" in arrowstyle or "|-|" in arrowstyle
                slide.add_connector(
                    x1, y1, x2, y2,
                    color=f"#{ec_hex}" if ec_hex else "#11161D",
                    line_pt=max(0.6, lw_pt),
                    dash=dash,
                    arrow_end=True,
                    arrow_sz="sm",
                )
                if both:
                    # Also add reverse headEnd on the last created cxnSp
                    last_ln = slide._shapes[-1].find(f".//{A}ln")
                    if last_ln is not None:
                        he = etree.Element(f"{A}headEnd")
                        he.set("type", "triangle")
                        he.set("w", "sm")
                        he.set("len", "sm")
                        last_ln.insert(0, he)

            elif isinstance(artist, Rectangle):
                bb = artist.get_window_extent(renderer=renderer)
                x0, y0 = to_in(bb.x0, bb.y1)
                x1, y1 = to_in(bb.x1, bb.y0)
                _add_native_rect(
                    slide, x0, y0, max(0.004, x1 - x0), max(0.004, y1 - y0),
                    "rect", fc_hex, fc_a, ec_hex, ec_a, lw_pt, dash=dash, name="Rect",
                )

            elif isinstance(artist, FancyBboxPatch):
                bb = artist.get_window_extent(renderer=renderer)
                x0, y0 = to_in(bb.x0, bb.y1)
                x1, y1 = to_in(bb.x1, bb.y0)
                w, h = max(0.004, x1 - x0), max(0.004, y1 - y0)
                _add_native_rect(
                    slide, x0, y0, w, h,
                    "roundRect", fc_hex, fc_a, ec_hex, ec_a, lw_pt, dash=dash, adj=0.06, name="RoundRect",
                )

            elif isinstance(artist, (Circle, Ellipse)):
                bb = artist.get_window_extent(renderer=renderer)
                x0, y0 = to_in(bb.x0, bb.y1)
                x1, y1 = to_in(bb.x1, bb.y0)
                _add_native_rect(
                    slide, x0, y0, max(0.004, x1 - x0), max(0.004, y1 - y0),
                    "ellipse", fc_hex, fc_a, ec_hex, ec_a, lw_pt, dash=dash, name="Ellipse",
                )

            elif isinstance(artist, Polygon):
                verts = artist.get_transform().transform(artist.get_xy())
                pts_in = [to_in(v[0], v[1]) for v in verts]
                _make_cust_geom_shape(
                    slide, pts_in, True, fc_hex, fc_a, ec_hex, ec_a, lw_pt, dash=dash, name="Polygon",
                )

            elif isinstance(artist, (Arc, Wedge, PathPatch)):
                trans = artist.get_transform()
                path = artist.get_path()
                subpaths = _path_to_subpaths_in(path, trans, to_in)
                for pts_in, closed in subpaths:
                    _make_cust_geom_shape(
                        slide, pts_in, closed and not isinstance(artist, Arc),
                        fc_hex if not isinstance(artist, Arc) else None, fc_a,
                        ec_hex, ec_a, lw_pt, dash=dash, name="PathShape",
                    )

        elif kind == "line":
            lc_hex, lc_a = _rgba_to_hex_and_alpha(artist.get_color())
            lw_pt = float(artist.get_linewidth()) * scale_pt
            dash = _dash_from_ls(artist.get_linestyle())
            xdata = np.asarray(artist.get_xdata(), dtype=float)
            ydata = np.asarray(artist.get_ydata(), dtype=float)
            if len(xdata) < 2 or lc_hex is None:
                continue
            pts_disp = artist.get_transform().transform(np.column_stack([xdata, ydata]))
            pts_in = [to_in(p[0], p[1]) for p in pts_disp]
            if len(pts_in) == 2:
                slide.add_connector(
                    pts_in[0][0], pts_in[0][1], pts_in[1][0], pts_in[1][1],
                    color=f"#{lc_hex}",
                    line_pt=max(0.45, lw_pt),
                    dash=dash,
                    arrow_end=False,
                )
            else:
                _make_cust_geom_shape(
                    slide, pts_in, False, None, 0.0, lc_hex, lc_a, max(0.45, lw_pt), dash=dash, name="Curve",
                )

        elif kind == "text":
            _add_native_text_or_math(slide, artist, renderer, slide_h_in, to_in, scale_pt)

    slide.save(out_path)
