"""
Shared top-venue (ACL/SIGIR/NeurIPS) vector visual primitives for thesis architecture
and mechanism figures (v5 style, unified with fig2-1_sym_vs_asym).
"""
from __future__ import annotations

import numpy as np
from matplotlib.patches import Rectangle, FancyArrowPatch, Circle, Polygon, Ellipse, Arc

# Restrained academic palette (100% unified with fig2-1 and thesis XY plots)
INK = "#1A1A1A"
SUB = "#404040"
MUTED = "#6B7280"
LINE = "#262626"
RULE = "#C5CCD6"
BG_PANEL = "#F8FAFC"
BG_SOFT = "#F3F5F8"
BG_HEAD = "#E8EFF6"
NAVY = "#1F4E79"
NAVY_MID = "#4E79A7"
NAVY_LIGHT = "#9CB8D4"
NAVY_PALE = "#DCE6F1"
TEAL = "#216E65"
TEAL_MID = "#4F9A90"
TEAL_PALE = "#E6F2F0"
BRICK = "#9E3A34"
BRICK_LIGHT = "#D58B84"
BRICK_PALE = "#FBF3F2"
WHITE = "#FFFFFF"


def box(ax, x, y, w, h, fc=WHITE, ec=LINE, lw=0.85, ls="-", z=2):
    p = Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, linewidth=lw, linestyle=ls, zorder=z)
    ax.add_patch(p)
    return p


def arr(ax, x1, y1, x2, y2, color=LINE, lw=1.0, ls="-", z=5, ms=7.6, both=False):
    style = (
        f"<|-|>,head_length={ms*0.50},head_width={ms*0.26}"
        if both
        else f"-|>,head_length={ms*0.54},head_width={ms*0.28}"
    )
    a = FancyArrowPatch(
        (x1, y1), (x2, y2),
        arrowstyle=style, color=color, linewidth=lw, linestyle=ls,
        zorder=z, shrinkA=0, shrinkB=0,
    )
    ax.add_patch(a)
    return a


def draw_doc_sheet(ax, x, y, w, h, fc=WHITE, ec=LINE, lw=0.85, fold=0.12,
                   lines=True, highlight_band=None, z=3):
    """Folded-corner legal document sheet, optionally with a highlighted middle fact band."""
    pts = [(x, y), (x + w, y), (x + w, y + h - fold), (x + w - fold, y + h), (x, y + h)]
    ax.add_patch(Polygon(pts, closed=True, facecolor=fc, edgecolor=ec, linewidth=lw, zorder=z))
    fold_pts = [(x + w - fold, y + h), (x + w - fold, y + h - fold), (x + w, y + h - fold)]
    ax.add_patch(Polygon(fold_pts, closed=True, facecolor=BG_SOFT, edgecolor=ec, linewidth=lw * 0.75, zorder=z + 0.1))
    if highlight_band is not None:
        f0, f1, hfc, hec = highlight_band
        ax.add_patch(Rectangle(
            (x + w * 0.08, y + h * f0), w * 0.84, h * (f1 - f0),
            facecolor=hfc, edgecolor=hec, linewidth=0.55, zorder=z + 0.15,
        ))
    if lines:
        for idx, frac in enumerate([0.74, 0.56, 0.40, 0.22]):
            ly = y + h * frac
            lx_end = x + w * (0.58 if idx == 0 else (0.78 if idx < 3 else 0.54))
            lcol = NAVY if (highlight_band and highlight_band[0] <= frac <= highlight_band[1]) else RULE
            ax.plot([x + w * 0.16, lx_end], [ly, ly], color=lcol, lw=0.85, zorder=z + 0.25)


def draw_corpus_stack(ax, x, y, w, h, ec=LINE, highlight_band=None, z=3):
    """3-sheet stacked corpus icon representing 55,192 legal documents."""
    for dx, dy, fc, zz in [
        (0.09, 0.09, BG_SOFT, z),
        (0.045, 0.045, BG_PANEL, z + 0.3),
        (0.0, 0.0, WHITE, z + 0.6),
    ]:
        is_top = zz > z + 0.4
        draw_doc_sheet(
            ax, x + dx, y + dy, w, h, fc=fc, ec=ec, lw=0.78, fold=0.10,
            lines=is_top, highlight_band=(highlight_band if is_top else None), z=zz,
        )


def draw_padlock(ax, cx, cy, scale=1.0, color=MUTED, z=6):
    """Pure vector padlock icon (zero emoji)."""
    bw, bh = 0.18 * scale, 0.14 * scale
    ax.add_patch(Arc((cx, cy + bh * 0.42), bw * 0.68, bh * 0.95, angle=0, theta1=0, theta2=180,
                     color=color, linewidth=1.15 * scale, zorder=z))
    ax.add_patch(Rectangle((cx - bw / 2, cy - bh * 0.52), bw, bh,
                           facecolor=WHITE, edgecolor=color, linewidth=1.0 * scale, zorder=z + 0.1))
    ax.add_patch(Circle((cx, cy - bh * 0.05), 0.022 * scale, facecolor=color, edgecolor="none", zorder=z + 0.2))


def draw_vector_strip(ax, x, y, w, h, shades, ec=NAVY, z=4):
    """Multi-cell shaded embedding vector strip."""
    n = len(shades)
    cw = w / n
    for i, col in enumerate(shades):
        box(ax, x + i * cw, y, cw, h, fc=col, ec=ec, lw=0.42, z=z)
    box(ax, x, y, w, h, fc="none", ec=ec, lw=0.75, z=z + 0.2)


def draw_index_cylinder(ax, x, y, w, h, fc_body, fc_top, ec, ls="-", row_colors=None, z=3):
    """Crisp 3D cylinder vector/posting index bank."""
    eh = min(0.15, h * 0.22)
    ax.add_patch(Ellipse((x + w / 2, y + eh / 2), w, eh, facecolor=fc_body, edgecolor=ec, lw=0.85, ls=ls, zorder=z))
    ax.add_patch(Rectangle((x, y + eh / 2), w, h - eh, facecolor=fc_body, edgecolor="none", zorder=z + 0.1))
    ax.plot([x, x], [y + eh / 2, y + h - eh / 2], color=ec, lw=0.85, ls=ls, zorder=z + 0.3)
    ax.plot([x + w, x + w], [y + eh / 2, y + h - eh / 2], color=ec, lw=0.85, ls=ls, zorder=z + 0.3)
    ax.add_patch(Ellipse((x + w / 2, y + h - eh / 2), w, eh, facecolor=fc_top, edgecolor=ec, lw=0.85, ls=ls, zorder=z + 0.4))
    if row_colors:
        rx, rw = x + w * 0.10, w * 0.80
        rh = min(0.075, (h - eh * 1.6) / (len(row_colors) * 1.7))
        step = (h - eh * 1.55) / max(len(row_colors), 1)
        for idx, shades in enumerate(row_colors):
            ry = y + h - eh - 0.08 - (idx + 0.6) * step
            draw_vector_strip(ax, rx, ry, rw, rh, shades, ec=ec, z=z + 0.5)


def draw_inverted_index_icon(ax, x, y, w, h, color=TEAL, z=4):
    """Crisp mini inverted-index icon: 3 term keys -> linked posting blocks."""
    box(ax, x, y, w, h, fc=WHITE, ec=RULE, lw=0.65, z=z)
    row_ys = [y + h * 0.74, y + h * 0.46, y + h * 0.18]
    rh = h * 0.17
    lens = [3, 2, 3]
    for r_idx, (ry, n_post) in enumerate(zip(row_ys, lens)):
        # Term box
        tw = w * 0.24
        box(ax, x + w * 0.06, ry, tw, rh, fc=TEAL_PALE, ec=color, lw=0.55, z=z + 0.1)
        # Arrow tick
        ax.plot([x + w * 0.30, x + w * 0.38], [ry + rh / 2, ry + rh / 2], color=color, lw=0.65, zorder=z + 0.2)
        # Posting blocks
        pw = w * 0.14
        pgap = w * 0.05
        for p_idx in range(n_post):
            px = x + w * 0.40 + p_idx * (pw + pgap)
            fc = color if (r_idx == 0 and p_idx == 0) or (r_idx == 1 and p_idx == 1) else TEAL_MID
            box(ax, px, ry, pw, rh, fc=fc, ec=color, lw=0.45, z=z + 0.15)


def draw_dirichlet_curve_icon(ax, x, y, w, h, color=NAVY_MID, z=4):
    """Crisp mini smoothed probability distribution icon for QLD Dirichlet LM."""
    box(ax, x, y, w, h, fc=WHITE, ec=RULE, lw=0.65, z=z)
    # Mini axes
    ax.plot([x + w * 0.10, x + w * 0.92], [y + h * 0.18, y + h * 0.18], color=SUB, lw=0.6, zorder=z + 0.1)
    ax.plot([x + w * 0.10, x + w * 0.10], [y + h * 0.18, y + h * 0.86], color=SUB, lw=0.6, zorder=z + 0.1)
    xs = np.linspace(0, 1, 40)
    # Raw spiky curve (dashed light)
    ys_raw = 0.08 + 0.72 * np.exp(-((xs - 0.35) / 0.13) ** 2) + 0.22 * np.exp(-((xs - 0.75) / 0.10) ** 2)
    # Smoothed Dirichlet curve (solid)
    ys_sm = 0.22 + 0.46 * np.exp(-((xs - 0.42) / 0.24) ** 2) + 0.18 * np.exp(-((xs - 0.76) / 0.20) ** 2)
    px = x + w * (0.12 + 0.78 * xs)
    ax.plot(px, y + h * (0.18 + 0.64 * ys_raw), color=RULE, lw=0.85, ls="--", zorder=z + 0.15)
    ax.fill_between(px, y + h * 0.18, y + h * (0.18 + 0.64 * ys_sm), color=NAVY_PALE, alpha=0.85, zorder=z + 0.18)
    ax.plot(px, y + h * (0.18 + 0.64 * ys_sm), color=color, lw=1.1, zorder=z + 0.25)


def draw_truncation_bar(ax, x, y, w, h, keep_frac=0.28, label_keep="512", label_drop="截断丢弃", z=4):
    """Visual token window truncation bar showing 512-token kept vs truncated tail."""
    kw = w * keep_frac
    box(ax, x, y, kw, h, fc=BRICK, ec=BRICK, lw=0.6, z=z)
    box(ax, x + kw, y, w - kw, h, fc=BRICK_PALE, ec=BRICK_LIGHT, lw=0.6, ls="--", z=z)
    # Cut marker vertical line
    ax.plot([x + kw, x + kw], [y - h * 0.18, y + h * 1.18], color=BRICK, lw=1.1, zorder=z + 0.3)
    ax.text(x + kw / 2, y + h / 2, label_keep, ha="center", va="center", fontsize=5.8, fontweight="bold", color=WHITE, zorder=z + 0.4)
    ax.text(x + kw + (w - kw) / 2, y + h / 2, label_drop, ha="center", va="center", fontsize=5.8, color=BRICK, zorder=z + 0.4)


def draw_rank_strip(ax, x, y, w, h, cells, ec=LINE, z=4):
    """Horizontal Top-K ranked list visual strip.
    cells: list of color codes ('rel3', 'rel2', 'unjudged', 'noise') left-to-right (Rank 1 -> K).
    """
    cmap = {
        "rel3": NAVY,
        "rel2": NAVY_MID,
        "rel1": NAVY_LIGHT,
        "unjudged": "#E5E7EB",
        "noise": BRICK,
        "noise_soft": BRICK_LIGHT,
    }
    n = len(cells)
    cw = w / n
    for i, c in enumerate(cells):
        box(ax, x + i * cw, y, cw, h, fc=cmap.get(c, c), ec=WHITE, lw=0.35, z=z)
    box(ax, x, y, w, h, fc="none", ec=ec, lw=0.75, z=z + 0.2)


def draw_stop_badge(ax, cx, cy, r=0.11, color=BRICK, z=6):
    """Clean geometric stop/prune circle with cross X (no emoji)."""
    ax.add_patch(Circle((cx, cy), r, facecolor=BRICK_PALE, edgecolor=color, lw=1.0, zorder=z))
    d = r * 0.46
    ax.plot([cx - d, cx + d], [cy - d, cy + d], color=color, lw=1.15, zorder=z + 0.1)
    ax.plot([cx - d, cx + d], [cy + d, cy - d], color=color, lw=1.15, zorder=z + 0.1)


def draw_lora_trapezoids(ax, cx, y_bot, y_top, w_wide=0.44, w_narrow=0.16, z=4):
    """Genuine LoRA low-rank bottleneck (A down-proj -> r -> B up-proj)."""
    ym = (y_bot + y_top) / 2
    gap = 0.035
    pA = [
        (cx - w_wide / 2, y_bot),
        (cx + w_wide / 2, y_bot),
        (cx + w_narrow / 2, ym - gap / 2),
        (cx - w_narrow / 2, ym - gap / 2),
    ]
    ax.add_patch(Polygon(pA, closed=True, facecolor=NAVY_PALE, edgecolor=NAVY, lw=0.8, zorder=z))
    ax.text(cx, (y_bot + ym - gap / 2) / 2, r"$A$", ha="center", va="center", fontsize=6.4, fontweight="bold", color=NAVY, zorder=z + 0.2)
    pB = [
        (cx - w_narrow / 2, ym + gap / 2),
        (cx + w_narrow / 2, ym + gap / 2),
        (cx + w_wide / 2, y_top),
        (cx - w_wide / 2, y_top),
    ]
    ax.add_patch(Polygon(pB, closed=True, facecolor=NAVY, edgecolor=NAVY, lw=0.8, zorder=z))
    ax.text(cx, (ym + gap / 2 + y_top) / 2, r"$B$", ha="center", va="center", fontsize=6.4, fontweight="bold", color=WHITE, zorder=z + 0.2)


def draw_transformer_layers(ax, x, y, w, h, frozen=False, z=3):
    """3 stacked Transformer encoder slabs."""
    n = 3
    gap = 0.04
    sh = (h - gap * (n - 1)) / n
    labels = ["Transformer 1", "···", "Transformer L"]
    for i in range(n):
        sy = y + i * (sh + gap)
        fc = BG_SOFT if frozen else (NAVY_PALE if i == 2 else BG_HEAD)
        ec = MUTED if frozen else NAVY
        ls = "--" if frozen else "-"
        box(ax, x, sy, w, sh, fc=fc, ec=ec, lw=0.6, ls=ls, z=z)
        ax.text(x + w / 2, sy + sh / 2, labels[i], ha="center", va="center",
                fontsize=5.8, color=(MUTED if frozen else NAVY), zorder=z + 0.2)
