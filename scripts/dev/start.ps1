param([switch]$Stop, [string]$Session)
$ErrorActionPreference = 'Stop'
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$pythonPath = Join-Path $projectRoot '.venv/Scripts/python.exe'
if (-not (Test-Path -LiteralPath $pythonPath)) { throw 'Existing project Python environment is missing. No tools will be installed.' }
Push-Location $projectRoot
try {
    if ($Stop) {
        if (-not $Session) { throw 'Provide the private session path printed at startup with -Session.' }
        & $pythonPath -B -m scripts.dev.local stop --session $Session
    } else {
        & $pythonPath -B -m scripts.dev.local start
    }
    if ($LASTEXITCODE -ne 0) { throw 'Local preview did not finish successfully. Read the printed private log path.' }
} finally { Pop-Location }
