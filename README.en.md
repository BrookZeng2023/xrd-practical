# xrd-practical

English | [中文](README.md)

Put the files from the diffractometer in a folder, double-click, and get peak positions, lattice
parameters, phases, weight fractions, figures and tables. No coding needed.

```mermaid
flowchart LR
    A["① Install<br/>paste one line"] --> B["② Double-click<br/>“XRD 分析” on the Desktop"] --> C["③ Choose the<br/>data folder"] --> D["④ Results folder<br/>opens by itself"]
```

## ① Install (once, about 5 minutes)

**macOS**: open Terminal, paste this line, press Return.

```sh
curl -LsSf https://raw.githubusercontent.com/BrookZeng2023/xrd-practical/main/install.sh | sh
```

**Windows**: open PowerShell from the Start menu, paste this line, press Enter.

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://raw.githubusercontent.com/BrookZeng2023/xrd-practical/main/install.ps1 | iex"
```

Everything goes into your user folder. On Windows the QualX3 installer may ask once for permission to install the VC++ runtime; click Yes.

```mermaid
flowchart LR
    I(["installer"]) --> P["Python + xrd-practical"]
    I --> G["GSAS-II<br/>Rietveld"]
    I --> Q["QualX3<br/>phase search"]
    I --> C["COD database<br/>~320 MB"]
    I --> S["Desktop icon"]
```

It is finished when it prints `Setup complete.`

## ② Analyse

1. Put the exported data files in one folder.
2. Double-click **“XRD 分析”** on the Desktop and choose that folder.
3. The results folder (`xrdp-results`, inside the data folder) opens when it is done.

| Source | Extensions |
|---|---|
| Plain text | `.xy` `.xye` `.csv` `.txt` `.dat` |
| PANalytical | `.xrdml` |
| Bruker | `.raw` `.brml` |
| Rigaku | `.ras` `.rasx` |
| GSAS / Topas / Fit2D | `.fxye` `.gsa` `.gss` `.gda` `.chi` |

Name single-crystal peak scans after the reflection (`LiF_002.xy`) to get the lattice parameter.

## ③ Output

From the bundled synthetic data (LiF:NaCl 30:70 plus an 11-point LiF (002) scan), known answers:

| Peak scan → lattice parameter | Phase identification |
|---|---|
| ![scan](docs/images/scan_fit.png) | ![phases](docs/images/phase_id.png) |

![Rietveld fit](docs/images/rietveld_fit.png)

| Phase | True wt% | RIR | Rietveld |
|---|---|---|---|
| LiF | 30 | 31.4 | 31.3 ± 0.5 |
| NaCl | 70 | 68.6 | 68.7 ± 0.5 |

```
xrdp-results/
  summary.md          tables for every file, plus warnings (unexplained peaks, failed fits)
  scans.csv           peak scans: 2θ, error, FWHM, a ± error
  phases.csv          powder phases: match score, RIR wt%, Rietveld wt% ± σ, wR
  results.json        everything above, machine-readable
  figures/*.png       300 dpi plots
  rietveld/<file>/    GSAS-II project (.gpx), listing (.lst), rietveld_fit.png, gsas2.log
```

## Command line

```bash
xrdp run data/                         # same as the Desktop icon, without the folder dialog
xrdp run data/ --no-rietveld           # skip GSAS-II
xrdp run data/ --refs my_cifs/         # your own reference CIFs (must include corundum.cif)
xrdp predict 4.03 204 --surface 001    # 2θ of LiF (204) and its tilt from (001)
xrdp search sampleA.xy Li Na K Rb F Cl # QualX3 + COD candidates restricted to these elements
xrdp demo --out demo-data/             # synthetic files with known answers
xrdp setup [--no-qualx] [--force]      # (re)install GSAS-II, QualX3, COD, Desktop icon
```

Each file is classified by its 2θ span: under 10° is a single-crystal peak scan (Gaussian fit; lattice
parameter if the file name has the reflection), otherwise a powder pattern (peak search, match against
`--refs`, RIR, and Rietveld).

## Method notes and limits

- **Search and quantification.** Only `xrdp search` calls QualX3 for COD candidates. `xrdp run` finds
  peaks with SciPy and calculates reference lines and I/Ic relative to corundum with pymatgen.
- **RIR.** The default screen uses the strongest isolated line per phase (relative intensity ≥15%).
  Integrate the background-subtracted Cu Kα pair from 1.5 measured FWHM below the peak to
  1.5 FWHM above the predicted Kα2 position. Reject truncated windows and windows overlapping
  another phase's lines (≥5%) at either predicted or measured positions. Allow at least 1° clearance
  when a neighbour's width is unknown. These are heuristics for Cu radiation. No mixture estimate
  is reported if any matched phase lacks an isolated line. Scale each area to the 100% line, divide
  by I/Ic and normalise. Inspect `summary.md` and `results.json` (`rir_lines`) for the actual inputs.
  Texture and microabsorption are ignored. The synthetic benchmark does not bound real-data errors.
- **Rietveld.** Background (6-term Chebyshev), phase scales, cell, sample displacement and U, V, W are
  refined in sequence. Rock-salt atomic positions are fixed by symmetry; thermal parameters are not refined.
- **Instrument parameters.** `cu_ka_lab.instprm` is a generic Cu Kα1/Kα2 Bragg-Brentano starting point,
  **not calibrated** for any diffractometer. For absolute widths, refine it against a standard (Si, LaB6).
- **Benchmark** (`tests/test_pipeline.py`): synthetic 30:70 LiF:NaCl with Kα2 and Poisson noise gives
  Rietveld within ±3 wt% and RIR within ±10 % relative; an 11-point scan recovers 2θ within 0.05°.
- **Reference structures** in `src/xrd_practical/data/refs/` come from `scripts/make_refs.py`
  (standard room-temperature lattice constants).

The figure standard (sizes, fonts, axes, colours, the four Rietveld elements) is in
[docs/figure-style.md](docs/figure-style.md), enforced by `tests/test_figure_style.py`.

## How the third-party programs are installed

`xrdp setup` downloads official releases into a per-user folder (`XRDP_HOME` overrides it):

| Program | Source | Pinned |
|---|---|---|
| GSAS-II | GitHub source tarball + official prebuilt binaries (GSAS-II-buildtools v1.0.1); no compiler | commit `660e83b` |
| QualX3 | GitHub release v1.1.0 (`.dmg` / `.AppImage` / Windows installer) | SHA-256 |
| COD for QualX | Zenodo record 23297507, `cod_inorg.zip`; placed where QualX looks (`~/QualXDB`) | MD5 |

QualX3 is published for Apple-silicon Macs, x86-64 Linux and Windows. Python 3.12 or 3.13
(the versions GSAS-II ships binaries for with NumPy 2).

## Development

```bash
uv sync --extra dev
uv run xrdp setup --no-qualx --no-shortcut   # GSAS-II for the Rietveld tests
uv run pytest
uv run ruff check . && uv run ruff format --check . && uv run mypy && uv run lint-imports
```

Layers (`domain` ← `adapters` ← `application` ← `interfaces`) are enforced by import-linter;
`application` uses adapters only through the protocols in `application/ports.py`.

## Citation

This package only glues the following together. Please cite the original work you rely on:

- **GSAS-II**: Toby, B. H. & Von Dreele, R. B. (2013). *J. Appl. Cryst.* **46**, 544–549. [doi:10.1107/S0021889813003531](https://doi.org/10.1107/S0021889813003531)
- **QualX**: Altomare, A., Corriero, N., Cuocci, C., Falcicchio, A., Moliterni, A. & Rizzi, R. (2015). *J. Appl. Cryst.* **48**, 598–603. [doi:10.1107/S1600576715002319](https://doi.org/10.1107/S1600576715002319)
- **COD**: Gražulis, S. et al. (2012). *Nucleic Acids Res.* **40**, D420–D427. [doi:10.1093/nar/gkr900](https://doi.org/10.1093/nar/gkr900)
- **COD databases for QualX**: Cuocci, C., Moliterni, A. & Altomare, A. (2026). Zenodo. [doi:10.5281/zenodo.23297506](https://doi.org/10.5281/zenodo.23297506)
- **pymatgen**: Ong, S. P. et al. (2013). *Comput. Mater. Sci.* **68**, 314–319. [doi:10.1016/j.commatsci.2012.10.028](https://doi.org/10.1016/j.commatsci.2012.10.028)
- **lmfit**: Newville, M. et al. [doi:10.5281/zenodo.11813](https://doi.org/10.5281/zenodo.11813)
- **pybaselines**: Erb, D. [doi:10.5281/zenodo.5608581](https://doi.org/10.5281/zenodo.5608581)

## Licence

MIT, see [LICENSE](LICENSE). GSAS-II (Argonne open-source licence), QualX3 (GPL-3.0) and the COD
database (CC BY 4.0) are separate works, downloaded from their official sources at install time;
none of their code or data is in this repository.
