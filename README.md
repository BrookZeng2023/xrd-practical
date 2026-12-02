# xrd-practical

[English](README.en.md) | 中文

碱金属卤化物（LiF、NaCl、KCl、RbCl）XRD 实验的一键分析：数据放进文件夹，跑一条命令，出峰位、晶格常数、物相、RIR 与 Rietveld 质量分数、图和表。

```mermaid
flowchart LR
    D[("数据文件夹<br/>.xy / .csv")] --> C{2θ 跨度}
    C -- "< 10°" --> S["单晶峰扫描<br/>lmfit 拟合"]
    C -- "≥ 10°" --> P["粉末图谱<br/>寻峰 + 物相匹配"]
    S --> A["2θ · FWHM · a ± Δa"]
    P --> R["RIR 半定量"]
    P --> G["GSAS-II Rietveld"]
    A & R & G --> O[("summary.md · CSV · JSON · PNG")]
```

## 快速开始

```bash
uv sync
xrdp demo --out demo-data          # 生成已知答案的模拟数据
xrdp run demo-data --out results   # 一键分析
```

## 输出示例

下图来自 `xrdp demo`：LiF:NaCl = 30:70 的模拟粉末，加一条 11 点的 LiF (002) 扫描。

| 单晶峰扫描 → 晶格常数 | 物相鉴定 |
|---|---|
| ![峰拟合](docs/images/scan_fit.png) | ![物相](docs/images/phase_id.png) |

![Rietveld 精修](docs/images/rietveld_fit.png)

| 物相 | 真值 wt% | RIR wt% | Rietveld wt% |
|---|---|---|---|
| LiF | 30 | 27.1 | 31.3 ± 0.5 |
| NaCl | 70 | 72.9 | 68.7 ± 0.5 |

LiF (002)：2θ = 44.950°，a = 4.030 ± 0.026 Å。

## 命令

| 命令 | 作用 |
|---|---|
| `xrdp run <文件夹> --out <目录>` | 全部分析 |
| `xrdp run … --no-rietveld` | 不用 GSAS-II |
| `xrdp predict 4.03 204 --surface 001` | 预测 2θ 和偏角 |
| `xrdp search a.xy Li Na K Rb F Cl` | QualX3 + COD 候选检索 |

文件名带晶面（`LiF_002.xy`）时自动算晶格常数。

## Rietveld 需要 GSAS-II

```bash
brew install gcc                    # Linux: apt install gfortran
git clone https://github.com/AdvancedPhotonSource/GSAS-II
uv pip install ./GSAS-II
```

## 注意

- `cu_ka_lab.instprm` 是通用起始值，未针对具体仪器标定。
- RIR 是半定量，误差约 ±10%（相对）。
- 方法细节、参考结构来源、开发说明见 [English README](README.en.md)。

MIT 许可。GSAS-II、QualX3 为独立程序，本仓库不分发。
