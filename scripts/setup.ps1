$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
if (!(Test-Path .venv\Scripts\python.exe)) {
    if (Get-Command uv -ErrorAction SilentlyContinue) {
        uv venv --no-python-downloads --python ">=3.11" .venv
    } else {
        py -3 -m venv .venv
    }
    if ($LASTEXITCODE) { throw 'Install Python 3.11 or newer before setup.' }
}
if (Get-Command uv -ErrorAction SilentlyContinue) {
    uv pip install --python .venv\Scripts\python.exe -e '.[dev]'
} else {
    .\.venv\Scripts\python.exe -m pip install -e '.[dev]'
}
if ($LASTEXITCODE) { throw 'Dependency installation failed.' }
.\.venv\Scripts\brain.exe init
if ($LASTEXITCODE) { throw 'Initialization failed.' }
.\.venv\Scripts\brain.exe validate
if ($LASTEXITCODE) { throw 'Review validation issues.' }
