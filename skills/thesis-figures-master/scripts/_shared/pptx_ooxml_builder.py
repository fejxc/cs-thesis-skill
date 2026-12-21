#!/usr/bin/env python3
"""
Zero-dependency (lxml + zipfile) ECMA-376 OOXML .pptx builder for CS thesis figures.
Produces 100% native editable PowerPoint slides (20.0 x 8.0 in) with:
  - Strict <a:rPr> font order: <a:latin> -> <a:ea> -> <a:cs> (Times New Roman + Songti SC)
  - Zero default drop shadows (<a:effectLst/>)
  - Native rounded rectangles, rectangles, ovals, trapezoids, straight connectors
  - Embedded 600 DPI STIX formula / vector chart PNGs with clean .rels registration
  - Passes method_pptx_toolkit.py audit with 0 CRC / media / rId / rPr errors.
"""
from __future__ import annotations

import io
import os
import tempfile
import zipfile
from pathlib import Path
from lxml import etree

A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"

A = f"{{{A_NS}}}"
R = f"{{{R_NS}}}"
P = f"{{{P_NS}}}"

EMU_PER_INCH = 914400
EMU_PER_PT = 12700

def _hex(c: str) -> str:
    return c.lstrip("#").upper()


class NativePPTXSlide:
    def __init__(self, width_in: float = 20.0, height_in: float = 8.0, shell_pptx: Path | None = None):
        self.width_in = width_in
        self.height_in = height_in
        self.shell_pptx = (
            Path(shell_pptx).expanduser()
            if shell_pptx
            else Path(__file__).with_name("blank_native_shell.pptx")
        )
        self._next_id = 10
        self._shapes: list[etree._Element] = []
        self._media: list[tuple[str, bytes, str]] = []  # (filename, png_bytes, rId)
        self._next_rid = 10

    def _alloc_id(self) -> str:
        val = str(self._next_id)
        self._next_id += 1
        return val

    def _make_rpr(self, size_pt: float, bold: bool, color_hex: str, cn_font: str = "Songti SC", latin_font: str = "Times New Roman"):
        rpr = etree.Element(f"{A}rPr")
        rpr.set("lang", "zh-CN")
        rpr.set("sz", str(int(round(size_pt * 100))))
        rpr.set("b", "1" if bold else "0")
        rpr.set("dirty", "0")
        sf = etree.SubElement(rpr, f"{A}solidFill")
        clr = etree.SubElement(sf, f"{A}srgbClr")
        clr.set("val", _hex(color_hex))
        # Strict ECMA-376 order: latin -> ea -> cs
        for tag, face in (("latin", latin_font), ("ea", cn_font), ("cs", latin_font)):
            el = etree.SubElement(rpr, f"{A}{tag}")
            el.set("typeface", face)
        return rpr

    def add_shape(
        self,
        prst: str,
        x: float,
        y: float,
        w: float,
        h: float,
        fill: str | None = "#FFFFFF",
        line: str | None = "#11161D",
        line_pt: float = 1.25,
        dash: str | None = None,
        adj: float | None = None,
        lines: list[tuple[str, float, bool, str]] | None = None,
        align: str = "ctr",
        valign: str = "ctr",
    ):
        sid = self._alloc_id()
        sp = etree.Element(f"{P}sp")
        nv = etree.SubElement(sp, f"{P}nvSpPr")
        cNvPr = etree.SubElement(nv, f"{P}cNvPr")
        cNvPr.set("id", sid)
        cNvPr.set("name", f"Shape_{sid}")
        etree.SubElement(nv, f"{P}cNvSpPr")
        etree.SubElement(nv, f"{P}nvPr")

        spPr = etree.SubElement(sp, f"{P}spPr")
        xfrm = etree.SubElement(spPr, f"{A}xfrm")
        off = etree.SubElement(xfrm, f"{A}off")
        off.set("x", str(int(round(x * EMU_PER_INCH))))
        off.set("y", str(int(round(y * EMU_PER_INCH))))
        ext = etree.SubElement(xfrm, f"{A}ext")
        ext.set("cx", str(int(round(w * EMU_PER_INCH))))
        ext.set("cy", str(int(round(h * EMU_PER_INCH))))

        prstGeom = etree.SubElement(spPr, f"{A}prstGeom")
        prstGeom.set("prst", prst)
        avLst = etree.SubElement(prstGeom, f"{A}avLst")
        if adj is not None and prst == "roundRect":
            gd = etree.SubElement(avLst, f"{A}gd")
            gd.set("name", "adj")
            gd.set("fmla", f"val {int(round(adj * 100000))}")

        if fill is None:
            etree.SubElement(spPr, f"{A}noFill")
        else:
            sf = etree.SubElement(spPr, f"{A}solidFill")
            clr = etree.SubElement(sf, f"{A}srgbClr")
            clr.set("val", _hex(fill))

        ln = etree.SubElement(spPr, f"{A}ln")
        if line is None:
            etree.SubElement(ln, f"{A}noFill")
        else:
            ln.set("w", str(int(round(line_pt * EMU_PER_PT))))
            lsf = etree.SubElement(ln, f"{A}solidFill")
            lclr = etree.SubElement(lsf, f"{A}srgbClr")
            lclr.set("val", _hex(line))
            if dash:
                pd = etree.SubElement(ln, f"{A}prstDash")
                pd.set("val", dash)

        # Zero shadow
        etree.SubElement(spPr, f"{A}effectLst")

        txBody = etree.SubElement(sp, f"{P}txBody")
        bodyPr = etree.SubElement(txBody, f"{A}bodyPr")
        bodyPr.set("wrap", "square")
        bodyPr.set("anchor", valign)
        bodyPr.set("lIns", "36000")
        bodyPr.set("rIns", "36000")
        bodyPr.set("tIns", "18000")
        bodyPr.set("bIns", "18000")
        etree.SubElement(txBody, f"{A}lstStyle")

        if lines:
            for text, sz, bold, col in lines:
                p_el = etree.SubElement(txBody, f"{A}p")
                pPr = etree.SubElement(p_el, f"{A}pPr")
                pPr.set("algn", align)
                r_el = etree.SubElement(p_el, f"{A}r")
                r_el.append(self._make_rpr(sz, bold, col))
                t_el = etree.SubElement(r_el, f"{A}t")
                t_el.text = text
                ep = self._make_rpr(sz, bold, col)
                ep.tag = f"{A}endParaRPr"
                p_el.append(ep)
        else:
            p_el = etree.SubElement(txBody, f"{A}p")
            ep = self._make_rpr(10.0, False, "#11161D")
            ep.tag = f"{A}endParaRPr"
            p_el.append(ep)

        self._shapes.append(sp)
        return sp

    def add_textbox(self, x, y, w, h, lines, align="ctr", valign="ctr"):
        return self.add_shape("rect", x, y, w, h, fill=None, line=None, lines=lines, align=align, valign=valign)

    def add_connector(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        color: str = "#11161D",
        line_pt: float = 1.5,
        dash: str | None = None,
        arrow_end: bool = True,
        arrow_sz: str = "med",
    ):
        sid = self._alloc_id()
        cxn = etree.Element(f"{P}cxnSp")
        nv = etree.SubElement(cxn, f"{P}nvCxnSpPr")
        cNvPr = etree.SubElement(nv, f"{P}cNvPr")
        cNvPr.set("id", sid)
        cNvPr.set("name", f"Connector_{sid}")
        etree.SubElement(nv, f"{P}cNvCxnSpPr")
        etree.SubElement(nv, f"{P}nvPr")

        spPr = etree.SubElement(cxn, f"{P}spPr")
        xfrm = etree.SubElement(spPr, f"{A}xfrm")
        if x2 < x1:
            xfrm.set("flipH", "1")
        if y2 < y1:
            xfrm.set("flipV", "1")
        off = etree.SubElement(xfrm, f"{A}off")
        off.set("x", str(int(round(min(x1, x2) * EMU_PER_INCH))))
        off.set("y", str(int(round(min(y1, y2) * EMU_PER_INCH))))
        ext = etree.SubElement(xfrm, f"{A}ext")
        ext.set("cx", str(max(1, int(round(abs(x2 - x1) * EMU_PER_INCH)))))
        ext.set("cy", str(max(1, int(round(abs(y2 - y1) * EMU_PER_INCH)))))

        prstGeom = etree.SubElement(spPr, f"{A}prstGeom")
        prstGeom.set("prst", "straightConnector1")
        etree.SubElement(prstGeom, f"{A}avLst")

        ln = etree.SubElement(spPr, f"{A}ln")
        ln.set("w", str(int(round(line_pt * EMU_PER_PT))))
        lsf = etree.SubElement(ln, f"{A}solidFill")
        lclr = etree.SubElement(lsf, f"{A}srgbClr")
        lclr.set("val", _hex(color))
        if dash:
            pd = etree.SubElement(ln, f"{A}prstDash")
            pd.set("val", dash)
        if arrow_end:
            te = etree.SubElement(ln, f"{A}tailEnd")
            te.set("type", "triangle")
            te.set("w", arrow_sz)
            te.set("len", arrow_sz)
        etree.SubElement(spPr, f"{A}effectLst")

        self._shapes.append(cxn)
        return cxn

    def add_polyline(self, pts: list[tuple[float, float]], color: str = "#11161D", line_pt: float = 1.5, dash: str | None = None, arrow_sz: str = "med"):
        for i in range(len(pts) - 1):
            self.add_connector(
                pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1],
                color=color, line_pt=line_pt, dash=dash,
                arrow_end=(i == len(pts) - 2), arrow_sz=arrow_sz,
            )

    def add_image_png(self, png_bytes: bytes, x: float, y: float, w: float, h: float, name: str = "Image"):
        rid = f"rId{self._next_rid}"
        self._next_rid += 1
        fname = f"image_{self._next_rid}.png"
        self._media.append((fname, png_bytes, rid))

        sid = self._alloc_id()
        pic = etree.Element(f"{P}pic")
        nv = etree.SubElement(pic, f"{P}nvPicPr")
        cNvPr = etree.SubElement(nv, f"{P}cNvPr")
        cNvPr.set("id", sid)
        cNvPr.set("name", f"{name}_{sid}")
        cNvPicPr = etree.SubElement(nv, f"{P}cNvPicPr")
        etree.SubElement(cNvPicPr, f"{A}picLocks").set("noChangeAspect", "1")
        etree.SubElement(nv, f"{P}nvPr")

        blipFill = etree.SubElement(pic, f"{P}blipFill")
        blip = etree.SubElement(blipFill, f"{A}blip")
        blip.set(f"{R}embed", rid)
        stretch = etree.SubElement(blipFill, f"{A}stretch")
        etree.SubElement(stretch, f"{A}fillRect")

        spPr = etree.SubElement(pic, f"{P}spPr")
        xfrm = etree.SubElement(spPr, f"{A}xfrm")
        off = etree.SubElement(xfrm, f"{A}off")
        off.set("x", str(int(round(x * EMU_PER_INCH))))
        off.set("y", str(int(round(y * EMU_PER_INCH))))
        ext = etree.SubElement(xfrm, f"{A}ext")
        ext.set("cx", str(int(round(w * EMU_PER_INCH))))
        ext.set("cy", str(int(round(h * EMU_PER_INCH))))
        prstGeom = etree.SubElement(spPr, f"{A}prstGeom")
        prstGeom.set("prst", "rect")
        etree.SubElement(prstGeom, f"{A}avLst")
        etree.SubElement(spPr, f"{A}effectLst")

        self._shapes.append(pic)
        return pic

    def save(self, out_path: Path) -> None:
        out_path = Path(out_path).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)

        if not self.shell_pptx.is_file():
            raise FileNotFoundError(
                f"PPTX shell template not found: {self.shell_pptx}. "
                "Pass shell_pptx explicitly or restore blank_native_shell.pptx."
            )

        with zipfile.ZipFile(self.shell_pptx, "r") as zin:
            pres_xml = etree.fromstring(zin.read("ppt/presentation.xml"))
            sldSz = pres_xml.find(f"{P}sldSz")
            if sldSz is not None:
                sldSz.set("cx", str(int(round(self.width_in * EMU_PER_INCH))))
                sldSz.set("cy", str(int(round(self.height_in * EMU_PER_INCH))))

            # Clean slide1.xml keeping cSld/spTree header
            slide_xml = etree.fromstring(zin.read("ppt/slides/slide1.xml"))
            spTree = slide_xml.find(f".//{P}spTree")
            for child in list(spTree):
                tag = etree.QName(child).localname
                if tag not in {"nvGrpSpPr", "grpSpPr"}:
                    spTree.remove(child)
            for sh in self._shapes:
                spTree.append(sh)

            # Update slide1.xml.rels (keep slideLayout rel, add image rels)
            rels_xml = etree.fromstring(zin.read("ppt/slides/_rels/slide1.xml.rels"))
            for rel in list(rels_xml):
                if not rel.get("Type", "").endswith("/slideLayout"):
                    rels_xml.remove(rel)
            for fname, _, rid in self._media:
                rel = etree.SubElement(rels_xml, f"{{{REL_NS}}}Relationship")
                rel.set("Id", rid)
                rel.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image")
                rel.set("Target", f"../media/{fname}")

            # Ensure PNG default in [Content_Types].xml
            ct_xml = etree.fromstring(zin.read("[Content_Types].xml"))
            has_png = any(
                el.get("Extension", "").lower() == "png"
                for el in ct_xml.findall(f"{{{CT_NS}}}Default")
            )
            if not has_png:
                d = etree.SubElement(ct_xml, f"{{{CT_NS}}}Default")
                d.set("Extension", "png")
                d.set("ContentType", "image/png")

            fd, tmp_str = tempfile.mkstemp(prefix=".tmp_ooxml_", suffix=".pptx", dir=str(out_path.parent))
            os.close(fd)
            tmp_path = Path(tmp_str)
            try:
                with zipfile.ZipFile(tmp_path, "w", compression=zipfile.ZIP_DEFLATED) as zout:
                    for info in zin.infolist():
                        if info.filename.startswith("ppt/media/"):
                            continue  # drop old shell media
                        if info.filename == "ppt/presentation.xml":
                            data = etree.tostring(pres_xml, xml_declaration=True, encoding="UTF-8", standalone=True)
                        elif info.filename == "ppt/slides/slide1.xml":
                            data = etree.tostring(slide_xml, xml_declaration=True, encoding="UTF-8", standalone=True)
                        elif info.filename == "ppt/slides/_rels/slide1.xml.rels":
                            data = etree.tostring(rels_xml, xml_declaration=True, encoding="UTF-8", standalone=True)
                        elif info.filename == "[Content_Types].xml":
                            data = etree.tostring(ct_xml, xml_declaration=True, encoding="UTF-8", standalone=True)
                        else:
                            data = zin.read(info.filename)
                        zout.writestr(info, data)

                    for fname, png_bytes, _ in self._media:
                        zout.writestr(f"ppt/media/{fname}", png_bytes)

                os.replace(str(tmp_path), str(out_path))
            finally:
                if tmp_path.exists():
                    tmp_path.unlink(missing_ok=True)


def render_stix_formula_png(expr: str, fontsize: float = 18.0, color: str = "#11161D", dpi: int = 600, bold: bool = False) -> tuple[bytes, float]:
    """Render tight-cropped 600 DPI transparent STIX formula (and mixed CN+math) PNG; returns (png_bytes, aspect_w_over_h)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    import numpy as np
    from PIL import Image

    if "$" not in expr:
        expr = f"${expr}$"

    # Resolve installed fonts by family name so this shared module does not
    # depend on one user's macOS font paths.
    for family in ("Songti SC", "SimSun", "Times New Roman"):
        try:
            font_manager.findfont(family, fallback_to_default=False)
        except ValueError:
            pass
    plt.rcParams["font.family"] = ["Songti SC", "SimSun", "Times New Roman"]
    plt.rcParams["mathtext.fontset"] = "stix"
    plt.rcParams["axes.unicode_minus"] = False

    fig = plt.figure(figsize=(10, 2.0), dpi=dpi)
    fig.patch.set_alpha(0.0)
    fig.text(
        0.5, 0.5, expr,
        fontsize=fontsize, color=color,
        fontweight=("bold" if bold else "normal"),
        ha="center", va="center",
    )
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, transparent=True, pad_inches=0.04)
    plt.close(fig)
    buf.seek(0)

    img = Image.open(buf).convert("RGBA")
    arr = np.asarray(img)
    ys, xs = np.where(arr[:, :, 3] > 5)
    pad = 8
    x0, x1 = max(0, int(xs.min()) - pad), min(img.width, int(xs.max()) + pad + 1)
    y0, y1 = max(0, int(ys.min()) - pad), min(img.height, int(ys.max()) + pad + 1)
    crop = img.crop((x0, y0, x1, y1))
    out = io.BytesIO()
    crop.save(out, format="PNG")
    return out.getvalue(), crop.width / max(1, crop.height)
