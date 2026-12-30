#Requires -Version 5.1
<#
.SYNOPSIS
  Exports every slide in a .pptx file to PNG via Microsoft PowerPoint COM (Windows).
  Outputs normalized filenames: slide-01.png, slide-02.png, ...
#>
param(
    [Parameter(Mandatory = $true)]
    [string]$PptxPath,

    [Parameter(Mandatory = $true)]
    [string]$OutDir,

    [int]$WidthPx = 1920
)

$ErrorActionPreference = "Stop"

$FullPptx = (Resolve-Path $PptxPath).Path
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$FullOut = (Resolve-Path $OutDir).Path

# Clean stale slide-*.png files
Get-ChildItem -Path $FullOut -Filter "slide-*.png" -ErrorAction SilentlyContinue | Remove-Item -Force

$powerPoint = $null
$presentation = $null

try {
    $powerPoint = New-Object -ComObject PowerPoint.Application
    # ReadOnly=$true, Untitled=$false, WithWindow=$false
    $presentation = $powerPoint.Presentations.Open($FullPptx, $true, $false, $false)

    $slideWidthPt = $presentation.PageSetup.SlideWidth
    $slideHeightPt = $presentation.PageSetup.SlideHeight
    $heightPx = [int][Math]::Round($WidthPx * ($slideHeightPt / $slideWidthPt))

    $index = 1
    foreach ($slide in $presentation.Slides) {
        $fileName = ("slide-{0:D2}.png" -f $index)
        $target = Join-Path $FullOut $fileName
        $slide.Export($target, "PNG", $WidthPx, $heightPx)
        $index++
    }
} finally {
    if ($null -ne $presentation) {
        try { $presentation.Close() } catch {}
        [System.Runtime.InteropServices.Marshal]::ReleaseComObject($presentation) | Out-Null
    }
    if ($null -ne $powerPoint) {
        try { $powerPoint.Quit() } catch {}
        [System.Runtime.InteropServices.Marshal]::ReleaseComObject($powerPoint) | Out-Null
    }
    [GC]::Collect()
    [GC]::WaitForPendingFinalizers()
}
