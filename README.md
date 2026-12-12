# xrd-practical

[English](README.en.md) | 中文

把衍射仪导出的数据放进一个文件夹，双击一下，就能拿到峰位、晶格常数、物相、含量、图和表。不需要会写代码。

```mermaid
flowchart LR
    A["① 安装<br/>复制一行命令"] --> B["② 双击桌面<br/>「XRD 分析」"] --> C["③ 选数据文件夹"] --> D["④ 结果文件夹<br/>自动打开"]
```

## ① 安装（只做一次，约 5 分钟）

**Mac**：打开「终端」（启动台搜 "终端"），粘贴下面这行，回车。

```sh
curl -LsSf https://raw.githubusercontent.com/BrookZeng2023/xrd-practical/main/install.sh | sh
```

**Windows**：开始菜单搜 "PowerShell"，打开后粘贴下面这行，回车。

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://raw.githubusercontent.com/BrookZeng2023/xrd-practical/main/install.ps1 | iex"
```

它会自动下载并装好全部组件，都装在你自己的用户目录里。Windows 上装 QualX3 时可能弹出一次系统授权窗口（VC++ 运行库），点「是」即可。

```mermaid
flowchart LR
    I(["安装命令"]) --> P["Python 与本软件"]
    I --> G["GSAS-II<br/>Rietveld 精修"]
    I --> Q["QualX3<br/>物相检索"]
    I --> C["COD 数据库<br/>约 320 MB"]
    I --> S["桌面图标<br/>「XRD 分析」"]
```

看到 `Setup complete.` 就装好了。

## ② 分析数据

1. 把仪器导出的数据文件放进同一个文件夹。
2. 双击桌面上的 **「XRD 分析」**，选这个文件夹。
3. 等进度结束，结果文件夹会自动打开（就在数据文件夹里的 `xrdp-results`）。

**能直接读的格式**

| 来源 | 扩展名 |
|---|---|
| 通用文本 | `.xy` `.xye` `.csv` `.txt` `.dat` |
| PANalytical | `.xrdml` |
| Bruker | `.raw` `.brml` |
| Rigaku | `.ras` `.rasx` |
| GSAS / Topas / Fit2D | `.fxye` `.gsa` `.gss` `.gda` `.chi` |

**小技巧**：单晶峰扫描的文件名里写上晶面，比如 `LiF_002.xy`，就会自动算出晶格常数。

## ③ 你会得到什么

下图来自自带的模拟数据（LiF : NaCl = 30 : 70，加一条 LiF (002) 单晶扫描），答案已知，可以用来对照。

| 单晶峰拟合 → 晶格常数 | 物相鉴定 |
|---|---|
| ![峰拟合](docs/images/scan_fit.png) | ![物相](docs/images/phase_id.png) |

![Rietveld 精修](docs/images/rietveld_fit.png)

| 物相 | 真值 wt% | RIR 半定量 | Rietveld 精修 |
|---|---|---|---|
| LiF | 30 | 31.4 | 31.3 ± 0.5 |
| NaCl | 70 | 68.6 | 68.7 ± 0.5 |

```mermaid
flowchart LR
    R[("xrdp-results")] --> M["summary.md<br/>汇总表"]
    R --> F["figures/<br/>300 dpi 图"]
    R --> T["scans.csv · phases.csv<br/>可用 Excel 打开"]
    R --> V["rietveld/<br/>GSAS-II 工程与拟合图"]
```

## 需要注意

- 自带的仪器参数 `cu_ka_lab.instprm` 是通用起始值，没有针对某台仪器标定。
- `xrdp search` 调用 QualX3 检索 COD 候选卡片，不读取 GUI 的质量分数。`xrdp run` 用 SciPy 寻峰、pymatgen 计算参考谱和相对刚玉的 I/Ic，独立做 RIR 半定量。GSAS-II 的 Rietveld 精修单独输出。
- RIR 对扣背景后的 Cu Kα 双峰积分，从实测峰到预计 Kα₂ 两侧各留 1.5 倍实测半高全宽。按参考强度从高到低检查，跳过与其他相干扰线积分区间重叠的峰。邻峰宽度缺失时保守地保留至少 1° 间隔。任一相无独立峰时不输出整组 RIR 比例。
- `summary.md` 和 `results.json` 的 `rir_lines` 记录实际选峰和校准输入。示例的误差只适用于该模拟，择优取向、微吸收与邻峰都可能影响真实样品。
- 自带的参考结构只有 LiF、NaCl、KCl、RbCl 和刚玉。其他物质需要另外提供 CIF（见英文说明）。

作图规范（尺寸、字号、坐标、配色、Rietveld 四要素）见 [docs/figure-style.md](docs/figure-style.md)，可在代码里用 `tests/test_figure_style.py` 自查。

## 引用

本软件只负责把下面这些工具串起来。用到结果时，请引用对应的原始工作：

| 工具 | 用途 | 引用 |
|---|---|---|
| GSAS-II | Rietveld 精修、读取仪器格式 | Toby, B. H. & Von Dreele, R. B. (2013). *J. Appl. Cryst.* **46**, 544–549. [doi:10.1107/S0021889813003531](https://doi.org/10.1107/S0021889813003531) |
| QualX | 物相检索 | Altomare, A. et al. (2015). *J. Appl. Cryst.* **48**, 598–603. [doi:10.1107/S1600576715002319](https://doi.org/10.1107/S1600576715002319) |
| COD | 参考数据库 | Gražulis, S. et al. (2012). *Nucleic Acids Res.* **40**, D420–D427. [doi:10.1093/nar/gkr900](https://doi.org/10.1093/nar/gkr900) |
| QualX 版 COD 库 | QualX 用的数据库文件 | Cuocci, C., Moliterni, A. & Altomare, A. (2026). Zenodo. [doi:10.5281/zenodo.23297506](https://doi.org/10.5281/zenodo.23297506) |
| pymatgen | 计算参考图谱与 I/Ic | Ong, S. P. et al. (2013). *Comput. Mater. Sci.* **68**, 314–319. [doi:10.1016/j.commatsci.2012.10.028](https://doi.org/10.1016/j.commatsci.2012.10.028) |
| lmfit | 单晶峰拟合 | Newville, M. et al. lmfit-py. [doi:10.5281/zenodo.11813](https://doi.org/10.5281/zenodo.11813) |
| pybaselines | 背景扣除 | Erb, D. pybaselines. [doi:10.5281/zenodo.5608581](https://doi.org/10.5281/zenodo.5608581) |

## 许可

本软件采用 MIT 许可。GSAS-II（Argonne 开源许可）、QualX3（GPL-3.0）和 COD 数据库（CC BY 4.0）都是独立作品，安装时从它们的官方发布地址下载，本仓库不包含它们的代码或数据。
