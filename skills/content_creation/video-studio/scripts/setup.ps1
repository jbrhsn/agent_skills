# Windows entry point. Same job as setup.sh.
#   powershell -ExecutionPolicy Bypass -File setup.ps1 --for shorts [--check]
$ErrorActionPreference = "Stop"
$Root = $env:SKILLS_REPO_ROOT
if (-not $Root) {
  try { $Root = (& git rev-parse --show-toplevel 2>$null) } catch { $Root = $null }
  if (-not $Root) {  # same rule as repo_root() in repo_env.py
    $Root = (Get-Location).Path
    for ($d = $Root; $d -and $d -ne $HOME; $d = Split-Path $d -Parent) {
      if ((Test-Path (Join-Path $d "assets/tools/uv")) -or (Test-Path (Join-Path $d ".claude"))) { $Root = $d; break }
    }
  }
}
$Tools = Join-Path $Root "assets/tools"
$Uv = Join-Path $Tools "uv/uv.exe"
$Py = Join-Path $Tools "venv/Scripts/python.exe"
$UvVersion = "0.14.0"   # the same in setup.sh
$Check = $args -contains "--check"
Write-Host "Repo root: $Root"
$Needs = Get-Content (Join-Path $PSScriptRoot "needs.json") -Raw | ConvertFrom-Json
$Known = @($Needs.flows.PSObject.Properties.Name)
$Flows = @(for ($i = 1; $i -lt $args.Count; $i++) { if ($args[$i - 1] -eq "--for") { $args[$i] } })
if (-not $Flows.Count -or @($Flows | Where-Object { $Known -notcontains $_ }).Count) {
  Write-Host "ERROR: say what to set up: --for $($Known -join ' ')"
  exit 1
}

if ($Check -and (-not (Test-Path $Uv) -or -not (Test-Path $Py))) {
  if (Test-Path $Uv) { Write-Host "[ok]      uv" } else { Write-Host "[missing] uv" }
  if (Test-Path $Py) { Write-Host "[ok]      python venv" } else { Write-Host "[missing] python venv, and the packages in it" }
  foreach ($f in $Flows) { Write-Host "A full install for $f downloads $($Needs.flows.$f.download)." }
  exit 1
}

if (Test-Path $Uv) { Write-Host "[ok]      uv" }
else {
  New-Item -ItemType Directory -Force -Path (Join-Path $Tools "uv") | Out-Null
  Set-Content -Path (Join-Path $Tools "uv/.gitignore") -Value "*" -Encoding ascii
  Write-Host "[install] uv -> assets/tools/uv"
  $env:UV_UNMANAGED_INSTALL = Join-Path $Tools "uv"
  $tmp = Join-Path ([IO.Path]::GetTempPath()) "uv-install.ps1"
  Invoke-WebRequest -UseBasicParsing "https://astral.sh/uv/$UvVersion/install.ps1" -OutFile $tmp
  & powershell -ExecutionPolicy Bypass -File $tmp
  Remove-Item $tmp
  if (-not (Test-Path $Uv)) { throw "uv install failed" }
}

$env:UV_PYTHON_INSTALL_DIR = Join-Path $Tools "python"
$env:UV_CACHE_DIR = Join-Path $Tools "cache"
$env:UV_PYTHON_PREFERENCE = "only-managed"
$env:PYTHONDONTWRITEBYTECODE = "1"
if (Test-Path $Py) { Write-Host "[ok]      python venv" }
else {
  Write-Host "[install] Python 3.12 venv -> assets/tools/venv"
  & $Uv venv --clear --python 3.12 (Join-Path $Tools "venv")
  if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
}
& $Py (Join-Path $PSScriptRoot "setup.py") --root $Root @args
exit $LASTEXITCODE
