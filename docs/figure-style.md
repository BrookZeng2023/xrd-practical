# 作图规范

适用于本软件输出的全部图。目标是能直接放进实验报告或期刊，不需要再改。规则在代码里只有一处：`src/xrd_practical/adapters/report_out/style.py`；改那里，所有图一起变。

**尺寸和字号的权威不在本仓库**：图的宽度、字号、面板标签服从 Nature Portfolio 制图规范，数值由 `~/Brook/Repos/brook-infra/components/documents/brook-format`（`standard.json` 的 `figure.production`）持有。本仓库的常量只是它的镜像，`tests/test_figure_style.py::test_geometry_matches_the_brook_format_standard` 会在两边不一致时报错。改尺寸先改 brook-format 的素材与 `distill.json`、重新蒸馏，再改这里。

## 依据

- Nature Portfolio 制图规范（经 brook-format 的 `figure.production`）：单栏 89 mm、双栏 183 mm、高不超过 170 mm、图内正文 5–7 pt、面板标签 8 pt 加粗直立小写；图按最终尺寸制作，不用后期缩放。
- Rietveld 图的通行画法（Toby & Von Dreele, *J. Appl. Cryst.* 2013, 46, 544）：观测点、计算线、差值曲线、各相 Bragg 位置四周要素齐全。
- 晶体学惯例：晶面指数 (*hkl*) 斜体；*2θ* 的 θ 斜体。

## 尺寸

| 项目 | 值 | 代码 |
|---|---|---|
| 单栏宽 | 89 mm | `COLUMN_MM` |
| 双栏宽（Rietveld、粉末图） | 183 mm | `PAGE_MM` |
| 图内正文字号 | 6 pt（规范区间 5–7 pt） | `BASE_FONT_PT` |
| 坐标轴标题 | 7 pt，加粗 | `LABEL_FONT_PT` |
| 字高下限 | 5 pt（1.76 mm） | `MIN_PRINTED_PT` |
| 线宽 | 0.8 pt | `LINE_PT` |
| Rietveld 观测点 | 2.8 pt（≈1 mm） | `MARKER_PT` |
| 字体 | Arial（退到 Helvetica、DejaVu Sans） | `SANS_FAMILIES` |
| 分辨率 | 300 dpi PNG | `DPI` |

图按最终印刷宽度生成，不靠后期缩放；字号是物理尺寸，只跟图的宽度挂钩。

## 坐标轴

- 四边全框；刻度只在下边、左边，朝内；有主刻度和次刻度。
- 横轴统一写 *2**θ***（°），斜体、加粗；纵轴写 Intensity (counts)，归一化后写 (a.u.)。
- 横轴顶格：粉末图和 Rietveld 图统一 20°–90°，两端不留白；数据范围更窄时贴着数据画。
- 坐标轴线和刻度一律黑色，不用灰色。

## 文字

- 英文用 Arial（缺字体时依次退到 Helvetica、DejaVu Sans）。Nature 要求统一的无衬线字体。
- 文件名不以原名出现：下划线改成空格，`LiF_002` 写成 LiF (002)，化学式计数用真下标，如 LiF₃₀ NaCl₇₀、Al₂O₃。
- 图内不写图题；图题放图外（Markdown 表格或正文）。

## 颜色

- 分类色固定顺序，不循环：蓝 `#2a78d6`、橙 `#eb6834`、青绿 `#1baf7a`、黄 `#eda100`、品红 `#e87ba4`、绿 `#008300`、紫 `#6250d6`、红 `#e34948`。
- 颜色不是唯一标识：物相名直接写在刻度行右侧，图例同时给出文字。
- 不用渐变、阴影、3D、双纵轴。

## Rietveld 图

1. 观测值用小空心圈，计算值用蓝色实线，共用同一强度标尺。
2. 差值曲线画在数据下方并纵向错开，不压数据。
3. 每个物相一行 Bragg 位置刻度，行右端写相名。
4. 左上角写样品名、*R*_wp 和 GOF。

## 自查

```bash
uv run pytest tests/test_figure_style.py   # 尺寸、边框、刻度、字号、标记尺寸
uv run python scripts/readme_figures.py    # 重新生成本页示例图
```

`style.check()` 把能机器检查的条款（全框、上/右无刻度、黑色轴、加粗轴标题、调色板不重复、最小字高）变成断言，任何人改样式都会先撞到测试。