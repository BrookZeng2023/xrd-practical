# xrd-practical installer for Windows (PowerShell):
#   powershell -ExecutionPolicy ByPass -c "irm https://raw.githubusercontent.com/BrookZeng2023/xrd-practical/main/install.ps1 | iex"
# Installs uv (if missing), xrd-practical, then GSAS-II, QualX3, the COD database and a desktop icon.
$ErrorActionPreference = "Stop"
$Src = if ($env:XRDP_SOURCE) { $env:XRDP_SOURCE } else { "xrd-practical @ https://github.com/BrookZeng2023/xrd-practical/archive/refs/heads/main.zip" }
$SetupArgs = if ($env:XRDP_SETUP_ARGS) { $env:XRDP_SETUP_ARGS -split " " } else { @() }

if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
    Write-Host "==> Installing uv (Python manager from astral.sh)"
    powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
    $env:Path = "$env:USERPROFILE\.local\bin;$env:Path"
}

Write-Host "==> Installing xrd-practical"
uv tool install --force --python 3.12 $Src
if ($LASTEXITCODE) { throw "uv tool install failed" }
uv tool update-shell | Out-Null

$Xrdp = Join-Path (uv tool dir --bin) "xrdp.exe"
& $Xrdp setup @SetupArgs
if ($LASTEXITCODE) { throw "xrdp setup failed" }
Write-Host ""
Write-Host "Done. Double-click 'XRD 分析' on your Desktop and choose the folder with your data."
