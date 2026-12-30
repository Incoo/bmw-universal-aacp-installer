# Builds dist\BMW-Universal-AACP-Installer.exe. Run on Windows with Python 3.10 or newer.

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

function Run {
    & $args[0] $args[1..($args.Count - 1)]
    if ($LASTEXITCODE -ne 0) { throw "Failed: $args" }
}

Run python -m pip install -r requirements.txt -r requirements-dev.txt
Run python -m pytest -q
Run python -m PyInstaller --noconfirm --clean universal-installer.spec

$exe = "dist\BMW-Universal-AACP-Installer.exe"
$test = Start-Process $exe -ArgumentList "--self-test" -PassThru
$null = $test.Handle        # keeps the exit code readable
if (-not $test.WaitForExit(120000)) { $test.Kill(); throw "The EXE did not finish its self-test" }
if ($test.ExitCode -ne 0) { throw "The EXE failed its self-test" }

Write-Host ""
Write-Host "Done: $exe"
Write-Host "SHA-256: $((Get-FileHash $exe).Hash)"
