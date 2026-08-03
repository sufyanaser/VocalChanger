$ErrorActionPreference = 'Stop'

$repoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$workspace = 'H:\AI-Audio\VocalChanger\Projects'
$seedVcRoot = 'H:\AI-Audio\SeedVC'
$launcher = Join-Path $repoRoot 'run_vocal_changer.cmd'
$report = Join-Path $env:TEMP 'NAS_VOCALCHANGER_SETUP.txt'

Remove-Item $report -Force -ErrorAction SilentlyContinue
Start-Transcript -Path $report -Force

try {
    Write-Host '=== NAS VocalChanger Setup ===' -ForegroundColor Cyan

    if (-not (Get-Command py -ErrorAction SilentlyContinue)) {
        throw 'Python Launcher was not found. Install Python 3.10 x64 first.'
    }

    & py -3.10 --version
    if ($LASTEXITCODE -ne 0) {
        throw 'Python 3.10 x64 was not found.'
    }

    New-Item -ItemType Directory -Force -Path $workspace | Out-Null

    $standardFolders = @(
        'Input',
        'Reference',
        'Output',
        'Approved',
        'Rejected',
        'Logs',
        'Config'
    )

    $templateRoot = Join-Path $repoRoot 'ProjectTemplate'
    foreach ($folder in $standardFolders) {
        New-Item -ItemType Directory -Force -Path (Join-Path $templateRoot $folder) | Out-Null
    }

    $launcherContent = @'
@echo off
setlocal
cd /d "%~dp0"
py -3.10 app.py
if errorlevel 1 pause
'@
    Set-Content -LiteralPath $launcher -Value $launcherContent -Encoding ASCII

    $desktop = [Environment]::GetFolderPath('Desktop')
    $shortcutPath = Join-Path $desktop 'NAS VocalChanger.lnk'
    $shell = New-Object -ComObject WScript.Shell
    $shortcut = $shell.CreateShortcut($shortcutPath)
    $shortcut.TargetPath = $launcher
    $shortcut.WorkingDirectory = $repoRoot
    $shortcut.Description = 'NAS VocalChanger project intake utility'
    $shortcut.Save()

    $config = [ordered]@{
        app_name = 'NAS VocalChanger'
        workspace = $workspace
        seed_vc_root = $seedVcRoot
        python = 'py -3.10'
        source_sample_rate = 44100
        source_channels = 'mono'
        source_bit_depth = 24
    }

    $config | ConvertTo-Json -Depth 4 |
        Set-Content -LiteralPath (Join-Path $repoRoot 'vocalchanger.config.json') -Encoding UTF8

    Write-Host ''
    Write-Host 'Setup completed.' -ForegroundColor Green
    Write-Host "Workspace: $workspace"
    Write-Host "Desktop shortcut: $shortcutPath"
    Write-Host "Seed-VC expected at: $seedVcRoot"
}
catch {
    Write-Host ''
    Write-Host 'SETUP FAILED' -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    throw
}
finally {
    Stop-Transcript | Out-Null
    if (Test-Path $report) {
        Get-Content $report -Raw | Set-Clipboard
    }
}
