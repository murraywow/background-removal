$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
Set-Location $repoRoot

function Test-PythonVersion($command, $arguments) {
    try {
        $versionText = & $command @arguments -c "import sys; print('%d.%d' % sys.version_info[:2])" 2>$null
    } catch {
        return $false
    }
    if ($LASTEXITCODE -ne 0) { return $false }
    try { return ([version]$versionText -ge [version]"3.10") } catch { return $false }
}

$pythonCommand = $null
$pythonArguments = @()
if ((Get-Command python -ErrorAction SilentlyContinue) -and (Test-PythonVersion "python" @())) {
    $pythonCommand = "python"
} elseif (Get-Command py -ErrorAction SilentlyContinue) {
    foreach ($candidate in @("-3.11", "-3.10", "-3")) {
        if (Test-PythonVersion "py" @($candidate)) {
            $pythonCommand = "py"
            $pythonArguments = @($candidate)
            break
        }
    }
}

if (-not $pythonCommand) {
    throw "Python 3.10 or newer was not found. Install a supported Python version, then run this script again."
}

Write-Host "Creating the local virtual environment..."
& $pythonCommand @pythonArguments -m venv .venv
if ($LASTEXITCODE -ne 0) {
    throw "Could not create .venv. Confirm Python 3.10 or newer is installed."
}

$venvPython = Join-Path $repoRoot ".venv\Scripts\python.exe"
Write-Host "Updating pip..."
& $venvPython -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { throw "Updating pip failed." }

Write-Host "Installing CPU-enabled PyTorch..."
& $venvPython -m pip install torch==2.5.1 torchvision==0.20.1 --index-url https://download.pytorch.org/whl/cpu
if ($LASTEXITCODE -ne 0) { throw "Installing PyTorch failed." }

Write-Host "Installing BackgroundRemover and FFmpeg tools..."
& $venvPython -m pip install backgroundremover ffmpeg-downloader
if ($LASTEXITCODE -ne 0) { throw "Installing BackgroundRemover failed." }

Write-Host "Downloading FFmpeg and ffprobe..."
& $venvPython -m ffmpeg_downloader install --add-path
if ($LASTEXITCODE -ne 0) { throw "Installing FFmpeg and ffprobe failed." }

Write-Host "Setup complete. Add files to input\ and run scripts\run.ps1."