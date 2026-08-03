$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root

$version = (Get-Content (Join-Path $root 'VERSION') -Raw).Trim()
if ($version -notmatch '^V\d{2,}$') {
    throw "Invalid VERSION value: $version"
}

if ($version -in @('V04', 'V05')) {
    & py -3.10 tools\apply_v04_patch.py
}
if ($version -eq 'V05') {
    & py -3.10 tools\apply_v05_patch.py
}

& py -3.10 -m py_compile app.py updater.py
& py -3.10 -m pip install --upgrade pip pyinstaller
& py -3.10 -m PyInstaller --noconfirm --clean --onefile --windowed `
    --name "NAS VocalChanger $version" `
    --icon "VocalChanger.ico" `
    --add-data "VocalChanger.ico;." `
    app.py

$exe = Join-Path $root "dist\NAS VocalChanger $version.exe"
if (-not (Test-Path $exe)) {
    throw "Build failed. EXE not found: $exe"
}

$hash = Get-FileHash -LiteralPath $exe -Algorithm SHA256
$hashLine = "$($hash.Hash)  $([IO.Path]::GetFileName($exe))"
Set-Content -LiteralPath (Join-Path $root "dist\SHA256SUMS-$version.txt") -Value $hashLine -Encoding UTF8

Write-Host "Build completed: $exe" -ForegroundColor Green
Write-Host $hashLine
