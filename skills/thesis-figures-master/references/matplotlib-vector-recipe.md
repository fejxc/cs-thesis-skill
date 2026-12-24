# 中文矢量实验图重绘、案例 PPTX 汉化与 `\flushbottom` 留白视觉质检指南

> **色板与字符口径更新**：本文中的旧红蓝绿、紫色和橙色建议不再作为当前项目色板。全篇统一使用技能主文档规定的藏青、青绿、砖红三色板。字号中位数至少 8.0 pt、最小字号至少 7.0 pt；禁止 `•`、`–`，小于等于写作 `\leq`。交付必须生成 1:1 原生 PPTX 并通过批量审计。


## 一、`Songti SC + Times New Roman` 学术矢量实验图重绘配方

严禁把原论文里字号参差、纯英文、不同配色的 `matplotlib` 导出 PDF 直接拼进中文学位论文。标准做法是**直接读取原绘图脚本中的真实数据数组**，按以下统一配置重新生成 300 DPI 纯矢量 PDF：

```python
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

SONGTI_PATH = "/System/Library/Fonts/Supplemental/Songti.ttc"
if os.path.exists(SONGTI_PATH):
    font_manager.fontManager.addfont(SONGTI_PATH)

plt.rcParams["pdf.fonttype"] = 42          # 嵌入 TrueType 矢量字体，拒绝 Type 3 锯齿
plt.rcParams["ps.fonttype"] = 42
plt.rcParams["font.family"] = ["Times New Roman", "Songti SC"]  # 列表逐字形回退，杜绝中文缺字告警
plt.rcParams["axes.unicode_minus"] = False # 正常渲染负号
plt.rcParams["mathtext.fontset"] = "stix"  # 数学公式采用 STIX，与 Times New Roman 完美融合
```

> **⚠️ `matplotlib 3.7` 中文 + LaTeX 数学混排避坑**：切忌在同一标签字符串中同时写 `$...$` 与汉字（如 `r"$\lambda_1$ 取值"` 或 `r"反向 KL $D_{\mathrm{KL}}$"`），STIX mathtext 解析器会接管整串字符导致中文全部变成方框！正确做法：纯数学坐标轴只写 `r"$\lambda_1$"`，中英混排图例/纵轴写作纯文本 `"平均反向 KL 散度（nats）"` 或 `"教师模型（27B）"`，即可实现 **0 告警、0 缺字**。
>
> **⚠️ `Songti SC` 缺 en-dash `–` (`U+2013`) 告警**：在含中文标签的 `Songti SC` 文本中写 en-dash `–`（如 `"1–100"`）会触发 `Glyph 8211 missing`；一律改用 ASCII 短横线 `-`（如 `"1-100"`），确保终端输出 **0 `UserWarning`**。

**原论文风格忠实复刻与独立代码归档规范**：
- 若要求"参考原论文 Figure X"，保留原图布局骨架与视觉风格，仅做三件事：① 替换为最新实验数据并完整展示全部数据集（如 `2×4` 全矩阵，绝不偷懒只画一半）；② 修复原代码历史 Bug（如柱组偏移、子图数据集名称张冠李戴的笔误，以及聚类散点图对 `np.random` RNG 调用次序的精确复现）；③ 统一中文字体与学术配色；
- **独立代码目录镜像归档**：将全部绘图脚本按原论文子目录结构（如 `noise/`、`ablation/`、`parameter/`、`case_study/`）归档至独立代码文件夹，方便日后随时一键微调重出。

**鲁棒性对比图"同骨架同色配对 + 基线去点虚线"法则**：
- 同一子图内同时绘制多个骨架模型的"本文抗噪曲线"与"均匀/无加权基线"时，**同骨架共享同一高辨识色系**（如钢蓝 `#2B6CB0`、翡翠绿 `#2A8C6A`、珊瑚红 `#D64541`）；
- **前景 vs 背景分层**：本文曲线用不透明实线 + 星标（`ls="-", marker="*", lw=2.2, alpha=0.98`）；对应基线用**同色半透明无数据点虚线**（`ls="--", lw=1.7, alpha=0.45`，不加 `marker`）退居背景，既一眼看清抗噪趋势，又能逐骨架量出领先幅度。

**统一低饱和学术配色建议**：
- 红/蓝/绿三指标柱状或折线主色：`#D95F59`（深标 `#A93226`）、`#4A89C7`（深标 `#1F5A96`）、`#43A074`（深标 `#1E6B47`）；
- 对比曲线双色（本文 vs 拼接基线）：珊瑚玫红 `#D94E78`（实线）vs 灰紫 `#68449B`（虚线）；
- 边框与网格：深炭灰坐标轴 `#1F2937`（隐藏 `top`/`right` 非双轴边框），浅蓝灰虚线网格 `#CBD5E1`，共享图例统一采用圆角白底框置顶居中（`fig.legend(..., bbox_to_anchor=(0.50, 1.00))`）。

---

## 二、四类多子图高频文字碰撞及精准解法（必过 160 DPI PNG 目视验收）

| 图表类型 | 常见视觉碰撞坑 | 精准消除配方 |
|---|---|---|
| **气泡面积刻度图例 + 多面板散点曲线** | 左侧独立气泡刻度子图顶部标题（如 `累计词元量`）压到最大气泡顶部边缘 | 将 5 档气泡纵坐标下移收敛至 `[0.08, 0.65]`，标题置 `y=1.00` 与 `0.87`，留出 ≥0.12 垂直白空 |
| **带水平参考线的消融柱状图** | ① 右侧偏大 `xlim` 使整排柱子偏左显瘦；② 参考线数值与高柱标注相撞或被参考线穿过 | ① 采用**严格对称居中** `xlim(-0.85, n - 1 + 0.85)` 与饱满柱宽 `bar_w = 0.84`；② 上/下水平参考线数值徽标统一右对齐置于图外侧并加纯白底框 `bbox=dict(facecolor="white", edgecolor="none", pad=1.2)`；③ 若柱顶距参考线过近，将该柱标注内收至柱顶内侧并加半透明白底框 |
| **仅两个单模块消融的柱状图** | 只有两根消融柱时画面空疏，加入参考线又容易造成拥挤 | 若已有基线和完整方法的实测结果，可并列呈现基线、去除模块 A、去除模块 B、完整方法四组。统一坐标范围和柱宽，不增加推测数据；若比较条件不一致，改用表格或分面图 |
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
