# PPTX / OOXML 深度工程排雷与全链路校验手册

在用 `python-pptx` / `lxml` 自动化生成、汉化或增量修改多页学术方法图时，以下 6 类工程陷阱极具隐蔽性（往往脚本零报错，但打开 PowerPoint 后字体退化、英文残留或整页丢图）。本手册给出根因定位与标准解法。

---

## 坑 1：ECMA-376 `<a:rPr>` 子节点乱序导致 PowerPoint 静默吞掉宋体（高危！）

### 现象
脚本已经把中文设为 `Songti SC`，QuickLook 看起来好像生效了，但用户用 Microsoft PowerPoint 打开并按一次保存后，克隆页面上的中文**突然全部退回默认无衬线体**，而纯新建页面却安然无恙。

### 根因
依据 OOXML ECMA-376 `CT_TextCharacterProperties`（`<a:rPr>` 与 `<a:endParaRPr>`）的严格 XSD 序列规范，字体相关子元素必须按以下绝对顺序排列：
1. 线条与填充：`<a:ln>`, `<a:noFill>` / `<a:solidFill>` / `<a:gradFill>`, `<a:effectLst>`, `<a:highlight>`, 下划线元素
2. 拉丁字体：**`<a:latin typeface="Times New Roman"/>`**
3. 东亚字体：**`<a:ea typeface="Songti SC"/>`**
4. 复杂脚本：**`<a:cs typeface="Times New Roman"/>`**
5. 尾部元素：`<a:sym>`, `<a:hlinkClick>`, `<a:hlinkMouseOver>`, `<a:rtl>`, `<a:extLst>`

如果克隆的旧英文形状里原本就有 `<a:latin>` 和 `<a:cs>`，脚本偷懒执行 `etree.SubElement(rPr, f"{A_NS}ea")`，就会生成非法顺序 `['solidFill', 'latin', 'cs', 'ea']`。PowerPoint 加载时严格校验 schema，遇到越序的 `<a:ea>` 会**直接静默丢弃**！

### 标准解法
1. 先删除该 `<a:rPr>`（及 `<a:endParaRPr>`）内所有已有的 `<a:latin>`、`<a:ea>`、`<a:cs>`（顺便清除遗留的 `panose`/`pitchFamily`/`charset` 脏属性）；
2. 找到第一个尾部元素（`sym` / `hlinkClick` / `hlinkMouseOver` / `rtl` / `extLst`）的索引（若不存在则取末尾）；
3. 在该位置依次插入全新的 `<a:latin>` → `<a:ea>` → `<a:cs>`；
4. **注意跳过纯 Emoji 文本 run**（如 `🔥`、`❄️`），避免破坏彩色表情符号渲染。

可直接使用配套工具一键修复并验证：
```bash
python3 scripts/method_pptx_toolkit.py fix-fonts \
  --pptx figures/method_figures.pptx \
  --cn-font "Songti SC" --latin-font "Times New Roman"
```

---

## 坑 2：`<mc:AlternateContent>` 暗藏英文位图幽灵

### 现象
明明已经遍历所有 `slide.shapes` 把英文全翻译成中文了，但用 QuickLook、Keynote 或部分老版本 PowerPoint 打开，某些带数学符号的文本框依然显示着**原版英文截图**！

### 根因
PowerPoint 在保存含公式（`oMath`）或新版特效的文本框时，会把形状包裹在 `<mc:AlternateContent>` 中：`<mc:Choice>` 里是可编辑矢量 XML，而 `<mc:Fallback>` 里藏着一张**当时英文状态下的静态位图截图**。如果只改了 `<mc:Choice>` 里的文字而未拆包或同步清理 `<mc:Fallback>`，不支持该 `Requires` 特性的渲染器就会直接显示旧英文图。

### 标准解法
- 用 `scripts/method_pptx_toolkit.py audit` 扫描是否存在 `<mc:AlternateContent>` 节点；
- 汉化这类形状时，将其从 `<mc:AlternateContent>` 中提取并原生重建（文本用原生多段 `<a:p>` + 规范下标，复杂公式改用高清 STIX PNG），彻底消灭英文幽灵。

---

## 坑 3：高清 LaTeX 公式嵌图（避开裸 `<a14:m>` 与 `cm` 字体 `!` 乱码）

### 避坑要点
1. **不要手写裸 `<a14:m>` XML**：`python-pptx` 缺少完整的 Office Math 包装上下文，手插 `<a14:m>` 极易导致整张卡片在 QuickLook 或 WPS 中完全不可见；
2. **首选 `matplotlib` + `mathtext.fontset='stix'`（600 DPI 透明底紧裁 PNG）**：
   - `STIXGeneral` 衬线字形与 `Times New Roman` 高度匹配，融入中文宋体 + Times 图面毫无违和感；
   - **重要实测坑**：`matplotlib` 的 `cm`（Computer Modern）字库在渲染含高分式的 `\left( ... \right)` 时，右括号偶发退化为感叹号 `!`；切换至 `stix` 即可完美规避；
3. **Shell 引号坑**：在 bash 中内联调用 Python 渲染含 `$...$` 的 LaTeX 字符串时，务必使用**单引号 heredoc**（`<< 'PYEOF'`）或通过命令行单引号传参，防止 bash 将 `$D_`、`$c_` 展开为空变量。

---

## 坑 4：跨渲染器几何畸变与图标文字裁切

1. **宽块状箭头（`MSO_SHAPE.RIGHT_ARROW`）畸变**：在 macOS QuickLook 中标准预设块箭头的箭头长度和比例常常失真；需要绘制多条一致的宽时间轴箭头时，建议用精确的 **7 顶点自定义多边形（`custGeom`）** 绘制，确保 PowerPoint / Keynote / QuickLook 像素级一致。
2. **圆角框内 `margin_left` 图标避让导致右侧文字裁切**：把图标贴在圆角框左侧后，若试图靠增大圆角框自身的 `margin_left` 把文字推到右侧，QuickLook/PowerPoint 常常按原始框宽折行或把末字挤贴右边框；**正确做法**是让背景圆角框留空不写字，在图标右侧额外放置一个坐标精确的独立居中 `textbox`。
3. **多行文本务必拆分为独立 `<a:p>` 段落**：不要在单个 `add_run().text` 中塞入 `\n`（容易导致行距与对齐失效），每一行文本应独立 `add_paragraph()`。
4. **渲染工具互补**：macOS `qlmanage -t -s 2400` 速度极快、适合快速迭代自检，但会跳过部分 PowerPoint 三次贝塞尔 `<a:custGeom>` 曲线与预设大括号（`leftBrace`/`bracePair`）；终稿交付前建议同时用 PowerPoint / Keynote / LibreOffice 打开核对真实全保真渲染。

---

## 坑 5：PowerPoint 并发打开写坏 ZIP 媒体（`Bad CRC-32` 丢图灾难与防线！）

### 事故还原
用户反馈：“我打开 `method_figures.pptx`，怎么有好多图标和公式显示不出来？”
深查 ZIP 内部后，往往发现几十张 `ppt/media/image*.png` 报 **`Bad CRC-32`** 错误！

### 根因
当 Microsoft PowerPoint 正打开目标 `.pptx`（同目录存在 `~$<文件名>.pptx` 锁文件）时，它以惰性方式按旧文件偏移引用磁盘上的媒体字节流。如果脚本此时直接 `prs.save(target_path)` 覆盖原文件，随后 PowerPoint 触发自动保存或关闭回写，就会把错位后的字节写回 ZIP 包，瞬间毁坏大量图片流——PowerPoint 再次打开时便静默跳过这些损坏图片。

### 四重铁律防线
1. **强制原子写入（Atomic Save）**：
   任何修改 `.pptx` 的脚本严禁直接 `prs.save(target_path)`！必须按以下顺序执行：
   ```python
   tmp_path = target_path + ".tmp.atomic"
   prs.save(tmp_path)
   # 校验 ZIP CRC-32 与所有图片可解码性
   assert zipfile.ZipFile(tmp_path).testzip() is None
   os.replace(tmp_path, target_path)  # 原子替换 inode，绝不破坏正在读取的旧句柄
   ```
2. **每页黄金单页备份**：每验收定稿一页，立即通过 `extract-slide` 留存一份零损坏的独立单页备份（`slide1.pptx` … `slideN.pptx`）。一旦主文件意外被外部软件写坏，10 秒即可通过 `merge` 命令无损恢复全部页面。
3. **锁定页 SHA-256 哈希守卫**：在局部更新某一页前后，自动比对其余已锁定页面的 `ppt/slides/slide*.xml` 哈希值，确保零误伤。
4. **锁文件强提醒**：`audit` 检测到 `~$<文件名>.pptx` 时，立即向用户发出醒目提示——**切勿点击 PowerPoint 的“保存”，必须不保存直接关闭旧窗口后再重新双击打开新文件**。
