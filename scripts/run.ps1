param(
    [ValidateSet("u2net", "u2net_human_seg", "u2netp")]
    [string]$Model,
    [switch]$AlphaMatting
)

$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$venvPython = Join-Path $repoRoot ".venv\Scripts\python.exe"
$processor = Join-Path $PSScriptRoot "process.py"

if (-not (Test-Path $venvPython)) {
    throw "The virtual environment is missing. Run scripts\setup.ps1 first."
}

$processorArguments = @()
if ($Model) { $processorArguments += @("--model", $Model) }
if ($AlphaMatting) { $processorArguments += "--alpha-matting" }

& $venvPython $processor @processorArguments
exit $LASTEXITCODE