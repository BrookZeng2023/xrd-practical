# xrd-practical

一句话：把衍射仪导出的数据文件夹一键跑成峰位、晶格常数、物相、含量与图表，给不会写代码的使用者用（教学 XRD 实验）。

## 归属

- 负责人：ne01.cam。2026-12-28 由 Brook 从已结清的 xrd.cam 移交，随 NE.01 表征技术一并归属。
- **发布权限：需 Brook 逐次确认。** 这是公开仓 `github.com/BrookZeng2023/xrd-practical`，且 `install.sh` / `install.ps1` 直接从 `raw.githubusercontent.com/BrookZeng2023/xrd-practical/main/` 拉取，**push 到 main 等于立即对公众发布**，没有中间灰度。拿到仓库维护职责不等于拿到 push 授权。
- 上游依赖：GSAS-II 由 `xrdp setup` 装官方预编译二进制（不需编译器），QualX3 与 COD 数据库（约 320 MB）同为 setup 步骤产物。物相检索靠 QualX3，Rietveld 靠 GSAS-II，两者缺一个则对应功能降级但主流程仍可跑（CI 用 `--no-qualx` 验证这条路径）。
- 历史稿、实验原始数据与 12-07 实验交接单在案例仓 `~/Brook/Repos/brook-cases/cases/xrd-report/`（交接单 `inputs/xrd-handover-2026-12-07.md`），不在本仓，也不该搬进来。

## 怎么验

工程用 uv，不用裸 pip。

- 质量门（等同 CI `quality` job）：`uv run ruff check .` · `uv run ruff format --check .` · `uv run mypy` · `uv run lint-imports`，另有 `uv lock --check` 确认锁文件未漂。
- 单测：`uv run pytest -q`。只覆盖关键契约与失败路径；`@pytest.mark.gsas` 与 `@pytest.mark.qualx` 两类需要本地装了对应软件，默认环境跑不了就跳过，别为了跑通去装。
- 端到端（唯一能证明用户真能用的一条）：`uv run xrdp setup --no-qualx --no-shortcut` 后 `uv run xrdp demo --out demo --xrdml` 再 `uv run xrdp run demo`，产出落在 `demo/xrdp-results/`，`summary.md` 里必须有 `Rietveld wR`。
- 安装器：`install.sh`（macOS/Linux，`sh install.sh --no-qualx --no-shortcut`）与 `install.ps1`（Windows PowerShell）。CI 的 `installer` job 直接在 checkout 上跑这两个脚本，用 `XRDP_SOURCE` 指向 checkout、`XRDP_HOME` 指向临时目录，不碰真实用户目录。本地复现同理，**不要拿自己的 `~` 试**。
- 三平台矩阵：ubuntu / macos / windows × Python 3.12 / 3.13，`test` 与 `installer` 两个 job 都是全矩阵。本地只能在当前平台验一部分，跨平台的问题留给 CI，别把「我 Mac 上好了」当验过。

## 代码

- 分层 `interfaces > application > adapters > domain`，由 `.importlinter` 两个契约强制：`layers` 契约定顺序，`ports` 契约禁止 `application` 直接 import `adapters`（依赖倒置，application 只认端口）。改接口前先跑 `uv run lint-imports`，它比人记规矩可靠。
- `domain/` 只放纯计算与模型：`bragg`（CU_KA1/KA2、d 间距、two_theta）、`models`、`identify`、`quant`、`naming`。物理常数与公式在这里，不引第三方 IO。
- `adapters/` 是与外界打交道的地方：`gsas_reader` / `gsas_env`（GSAS-II）、`qualx`、`peakfit` / `peaks`、`rietveld`、`reference`、`pattern_io`、`report_out`。
- `adapters/synthetic.py` 是模板外但有意留的：用 pymatgen 生成已知答案的合成两相谱，供自测与 demo 用，不是生产路径。别把它当真实数据入口。
- `interfaces/desktop.py` 同属模板外但合理：给不开终端的用户用 tkinter 选文件夹、开结果目录，`ImportError` 时静默返回 None。
- CLI 入口 `xrdp`（`interfaces/cli.py` → `commands.py`）：`run` / `setup` / `predict` / `search` / `demo`。
- 工程规范以 `infra/docs/CODE-STANDARDS.md` 为准；尺寸门禁 Python 文件 ≤200 行、函数 ≤50 行。
- 尺寸门禁钩子 2026-12-28 由 `~/bin/code-shape adopt .` 装上（`.githooks/pre-commit`、`scripts/install-hooks.sh`、`.code-shape-baseline.json`，`core.hooksPath=.githooks`），基线 0 条遗留违规，即当时全部源码已合规。别人克隆后需自行跑 `sh scripts/install-hooks.sh`。`--no-verify` 算违规。

## 交接与坑

- 本仓没有 `HANDOFF.md`，跨会话交接写 `docs/handoffs/YYYY-MM-DD-topic-v01.md`。
- 真机暴露过的问题一条一行；没发生过的不写。
- 已知的、13 个提交（截至 `74d8c73`，2026-12-12）之外的状态：工作区干净、与 origin 同步。最后一次改动是按实测峰宽挑隔离 RIR 谱线、积分 Cu Kα 双峰。
- README 有中英双版（`README.md` / `README.en.md`），改中文版要同步英文版。`docs/images/` 由 `scripts/readme_figures.py` 从合成 demo 数据生成，`refs/*.cif` 由 `scripts/make_refs.py` 从教材结构（室温晶格常数）生成，都别手改。
- **作图尺寸的权威不在本仓。** 图的宽度、字号、面板标签服从 Nature Portfolio 制图规范，数值由 `~/Brook/Repos/brook-infra/components/documents/brook-format` 的 `standard.json`（`figure.production`）持有，本仓 `adapters/report_out/style.py` 里的常量只是镜像。`tests/test_figure_style.py::test_geometry_matches_the_paper_format_standard` 会在两边不一致时报错（注意 `docs/figure-style.md` 把这个测试写成了 `..._the_brook_format_standard`，名字是错的，以代码为准）。要改尺寸，先改 brook-format 的素材与 `distill.json` 并重新蒸馏，再回来改这里；反过来只改本仓会让那条测试红。规范本身见 `docs/figure-style.md`。