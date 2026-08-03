$ErrorActionPreference = 'Stop'

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root

$version = (Get-Content (Join-Path $root 'VERSION') -Raw).Trim()
if ($version -notmatch '^V\d{2,}$') {
    throw "Invalid VERSION value: $version"
}

$python = if (Get-Command py -ErrorAction SilentlyContinue) { 'py' } else { 'python' }

if ($python -eq 'py') {
    & py -3.10 -m pip install --upgrade pip pyinstaller
    & py -3.10 -m PyInstaller --noconfirm --clean --onefile --windowed `
        --name "NAS VocalChanger $version" `
        app.py
}
else {
    & python -m pip install --upgrade pip pyinstaller
    & python -m PyInstaller --noconfirm --clean --onefile --windowed `
        --name "NAS VocalChanger $version" `
        app.py
}

$exe = Join-Path $root "dist\NAS VocalChanger $version.exe"
if (-not (Test-Path $exe)) {
    throw "Build failed. EXE not found: $exe"
}

$hash = Get-FileHash -LiteralPath $exe -Algorithm SHA256
$hashLine = "$($hash.Hash)  $([IO.Path]::GetFileName($exe))"
Set-Content -LiteralPath (Join-Path $root "dist\SHA256SUMS-$version.txt") -Value $hashLine -Encoding UTF8

Write-Host "Build completed: $exe" -ForegroundColor Green
Write-Host $hashLine
