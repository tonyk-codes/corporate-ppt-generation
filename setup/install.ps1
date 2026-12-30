#Requires -Version 5.1
<#
.SYNOPSIS
  Windows installer for corporate-ppt-generation.
  Installs Node (pptxgenjs) and Python (.venv: python-pptx, Pillow) dependencies,
  checks PowerPoint / LibreOffice availability, and links/copies the plugin into
  %USERPROFILE%\.gemini\config\plugins\corporate-ppt-generation.
#>

$ErrorActionPreference = "Stop"

$RepoDir = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$PluginName = "corporate-ppt-generation"
$TargetPluginsDir = Join-Path $env:USERPROFILE ".gemini\config\plugins"
$TargetPath = Join-Path $TargetPluginsDir $PluginName

Write-Host "==> Setting up $PluginName from $RepoDir (Windows)"

# 1. Check Node.js & install pptxgenjs
if (-not (Get-Command node -ErrorAction SilentlyContinue) -or -not (Get-Command npm -ErrorAction SilentlyContinue)) {
    Write-Error "Node.js and npm are required for PptxGenJS. Install from https://nodejs.org/ or run: winget install OpenJS.NodeJS.LTS"
    exit 1
}

Write-Host "==> Installing Node dependencies (pptxgenjs)..."
Push-Location $RepoDir
try {
    npm install --no-audit --no-fund
} finally {
    Pop-Location
}

# 2. Check Python 3 & create local .venv
$PythonCmd = $null
if (Get-Command python -ErrorAction SilentlyContinue) {
    $PythonCmd = "python"
} elseif (Get-Command py -ErrorAction SilentlyContinue) {
    $PythonCmd = "py"
} else {
    Write-Error "Python 3 is required. Install from https://www.python.org/ or run: winget install Python.Python.3.12"
    exit 1
}

$VenvDir = Join-Path $RepoDir ".venv"
$VenvPython = Join-Path $VenvDir "Scripts\python.exe"
if (-not (Test-Path $VenvPython)) {
    Write-Host "==> Creating local Python virtual environment (.venv)..."
    if ($PythonCmd -eq "py") {
        & py -3 -m venv $VenvDir
    } else {
        & python -m venv $VenvDir
    }
}

Write-Host "==> Installing Python dependencies (python-pptx, Pillow)..."
& $VenvPython -m pip install --upgrade pip --quiet
& $VenvPython -m pip install -r (Join-Path $RepoDir "requirements.txt") --quiet

# 3. Check local PPTX -> PNG renderer availability (PowerPoint COM or LibreOffice)
Write-Host "==> Checking local slide rendering tools..."
$HasPowerPoint = $false
try {
    $ppType = [Type]::GetTypeFromProgID("PowerPoint.Application")
    if ($null -ne $ppType) { $HasPowerPoint = $true }
} catch {}

$HasLibreOffice = ($null -ne (Get-Command soffice -ErrorAction SilentlyContinue))
if ($HasPowerPoint) {
    Write-Host "    Microsoft PowerPoint detected (primary high-fidelity PNG renderer)."
} elseif ($HasLibreOffice) {
    Write-Host "    LibreOffice (soffice) detected (fallback PNG renderer)."
} else {
    Write-Warning "Neither Microsoft PowerPoint nor LibreOffice was found."
    Write-Host "    For visual QA PNG rendering, install Microsoft PowerPoint or run:"
    Write-Host "    winget install TheDocumentFoundation.LibreOffice"
}

# 4. Prepare local company-profile workspace (gitignored)
New-Item -ItemType Directory -Force -Path (Join-Path $RepoDir "company-profile\samples") | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $RepoDir "company-profile\assets") | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $RepoDir "company-profile\icons-cache") | Out-Null

# 5. Link (junction) into Antigravity global plugins directory
New-Item -ItemType Directory -Force -Path $TargetPluginsDir | Out-Null
if (Test-Path $TargetPath) {
    Write-Warning "$TargetPath already exists. Leaving existing installation untouched."
    Write-Host "    If you want to replace it, delete $TargetPath and re-run this script."
} else {
    try {
        New-Item -ItemType Junction -Path $TargetPath -Target $RepoDir | Out-Null
        Write-Host "==> Created directory junction: $TargetPath -> $RepoDir"
    } catch {
        Write-Warning "Could not create directory junction; copying plugin directory instead..."
        Copy-Item -Recurse -Force -Path $RepoDir -Destination $TargetPath
        Write-Host "==> Copied plugin to $TargetPath"
    }
}

Write-Host ""
Write-Host "Setup complete!"
Write-Host "Next steps:"
Write-Host "  1. Drop 1-5 finished company .pptx samples into: $RepoDir\company-profile\samples\"
Write-Host '  2. In Antigravity, ask: "Set up my company PPT style from my sample .pptx files using corporate-ppt-generation"'
Write-Host "  3. Confirm the extracted brand profile once, then generate Chinese corporate PPTX decks anytime."
