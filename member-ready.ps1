param([switch]$CheckOnly)
$ErrorActionPreference = 'Stop'
$env:PYTHONUTF8 = '1'
Set-Location -LiteralPath $PSScriptRoot
$Day24Python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $Day24Python)) {
    if ($CheckOnly) { throw 'Chua co .venv; chay member-ready.ps1 de tao moi truoc.' }
    & py -3.11 -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw 'Khong tao duoc venv Python 3.11.' }
}
$Day24Args = @('-X', 'utf8', 'prep/member_ready.py')
if ($CheckOnly) { $Day24Args += '--check-only' }
& $Day24Python @Day24Args
if ($LASTEXITCODE -ne 0) { throw "Day24 STOP: exit $LASTEXITCODE; xem dong loi, khong chay tiep." }
