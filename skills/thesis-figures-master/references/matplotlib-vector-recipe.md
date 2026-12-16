# 中文矢量实验图重绘、案例 PPTX 汉化与 `\flushbottom` 留白视觉质检指南

## 一、`Songti SC + Times New Roman` 学术矢量实验图重绘配方

严禁把原论文里字号参差、纯英文、不同配色的 `matplotlib` 导出 PDF 直接拼进中文学位论文。标准做法是**直接读取原绘图脚本中的真实数据数组**，按以下统一配置重新生成 300 DPI 纯矢量 PDF：

```python
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

plt.rcParams["pdf.fonttype"] = 42          # 嵌入 TrueType 矢量字体，拒绝 Type 3 锯齿
plt.rcParams["ps.fonttype"] = 42
plt.rcParams["axes.unicode_minus"] = False # 正常渲染负号
plt.rcParams["mathtext.fontset"] = "stix"  # 数学公式采用 STIX，与 Times New Roman 完美融合

zh_reg  = font_manager.FontProperties(fname="/System/Library/Fonts/Supplemental/Songti.ttc")
en_reg  = font_manager.FontProperties(family="Times New Roman")
en_bold = font_manager.FontProperties(family="Times New Roman", weight="bold")
```

**统一低饱和学术配色建议**：
- 红/蓝/绿三指标柱状或折线主色：`#D95F59`（深标 `#A93226`）、`#4A89C7`（深标 `#1F5A96`）、`#43A074`（深标 `#1E6B47`）；
- 对比曲线双色（本文 vs 拼接基线）：珊瑚玫红 `#D94E78`（实线）vs 灰紫 `#68449B`（虚线）；
- 边框与网格：深炭灰坐标轴 `#1F2937`（隐藏 `top`/`right` 非双轴边框），浅蓝灰虚线网格 `#CBD5E1`，共享图例统一采用圆角白底框置顶居中（`fig.legend(..., bbox_to_anchor=(0.50, 1.00))`）。

---

## 二、四类多子图高频文字碰撞及精准解法（必过 160 DPI PNG 目视验收）

| 图表类型 | 常见视觉碰撞坑 | 精准消除配方 |
|---|---|---|
| **气泡面积刻度图例 + 多面板散点曲线** | 左侧独立气泡刻度子图顶部标题（如 `累计词元量`）压到最大气泡顶部边缘 | 将 5 档气泡纵坐标下移收敛至 `[0.08, 0.65]`，标题置 `y=1.00` 与 `0.87`，留出 ≥0.12 垂直白空 |
| **带水平参考线的消融柱状图** | ① 参考线数值贴在柱顶上方与某根高柱的数据标注相撞；② 参考线直接从数值文字中间穿过 | ① 将 `xlim` 右侧扩展约 `0.85` 单位作为**专用参考线数值区**，统一在 `x = N - 0.56` 处左对齐书写并加纯白底框 `bbox=dict(facecolor="white", edgecolor="none", pad=1.2)`；② 若某根柱顶高度距顶部实线不足满幅的 `8%`，将该柱数据标注内收至柱顶内侧并加半透明白底框 |
| **双 `y` 轴参数敏感性折线图** | 左右两轴默认量程导致 AUC 曲线与 Recall 曲线在右侧子图几乎重合，两组折点数值上下撞车 | 刻意拉错左右两轴 `ylim` 映射高度（如适当拉高右轴上限使 Recall 曲线稳稳位于 AUC 曲线下方），同时令上方曲线标注 `va="bottom"`（`+5.5pt`）、下方曲线标注 `va="top"`（`-13pt`） |
| **双 `y` 轴分组柱状图 + 双基线虚线** | 红蓝两条“最强基线”参考线在纵向位置相近，若都右对齐写在同一侧会上下叠字 | 将左轴基线文字置左边界上方（`x=-0.42, ha="left", va="bottom"`），右轴基线文字置右边界下方（`x=N-0.58, ha="right", va="top"`），均配白底框 |

---

## 三、定性案例 `.pptx` 原稿保护与高精汉化裁边流水线

对于词云图、高维特征 t-SNE 演化图等由原论文 `.pptx` 排布的定性案例图：
1. **绝不直接改原稿**：将原 `.pptx` 复制到独立工作目录（如 `case_zh/Case_study_*_zh.pptx`）；
2. **原生 XML 定点汉化与 `<a:rPr>` 排序**：仅遍历目标英文标签（如 `Normal users → 正常用户`、`Defaulting users → 违约用户`、`User A → 用户 A`），将全文本写入首 run 并清理多余 run，按 ECMA-376 顺序重建 `<a:latin typeface="Times New Roman"/>`、`<a:ea typeface="Songti SC"/>`、`<a:cs typeface="Times New Roman"/>`，保留原位置、字号与粗细；
3. **工具箱审计 + 原生裁边**：运行 `python3 scripts/method_pptx_toolkit.py audit --pptx <file>` 确认 `order_err=0` 与 0 媒体损坏；由 PowerPoint 导出原生 PDF 后用 Ghostscript `bbox` 无损裁边（`pad=5.0pt`），渲染 160 DPI PNG 逐像素确认中文字体与对齐零瑕疵。

---

## 四、交付前的图片质量门禁（Word 流程版）

原仓库 LaTeX 流程中的 `\FloatBarrier` 锁图与 `\flushbottom` 拼图检查不适用于 Word 论文，此处替换为 Word 流程等价门禁：

1. **每张图定稿前必过 160 DPI PNG 逐像素目视验收**：文字零压线、参考线零穿字、图例零遮挡，任何轻微碰撞立即重调至零瑕疵；
2. **中英文与正负号抽查**：负号正常渲染（`axes.unicode_minus=False`）、中文非方框豆腐字、数学公式 STIX 与 Times New Roman 风格融合无违和；
3. **插入 Word 后由 zstu-thesis-docx-skill 复核**：图题编号、字体字号、段前后间距、分图 (a)(b)(c) 题注符合浙理工模板；正文交叉引用（REF 域）指向正确题注（SEQ 域）。
