<#
.SYNOPSIS
    Setup otomatis Upwise Pre-Production Skills di Windows (PowerShell).
.DESCRIPTION
    Menginisialisasi submodule eksternal (doorlessai/explainer-video), menyinkronkan
    skill explainer-video ke .agents/skills/explainer-video, menginstal dependensi Node,
    dan memverifikasi skrip Python (apissaj/humanizer-id & konten-ig-stickman).
#>

param(
    [switch]$SkipNpmInstall,
    [switch]$UpdateExternal
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $RepoRoot

Write-Host "=== Upwise Pre-Production Skills Setup ===" -ForegroundColor Cyan

# 1. Cek Git & Submodule doorlessai/explainer-video
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    throw "Git tidak ditemukan. Instal Git terlebih dahulu."
}

$explainerDir = Join-Path $RepoRoot "external\explainer-video"
if (Test-Path (Join-Path $RepoRoot ".gitmodules")) {
    Write-Host "[1/4] Sinkronisasi Git Submodule (doorlessai/explainer-video)..." -ForegroundColor Yellow
    git submodule sync --recursive
    git submodule update --init --recursive --depth 1
    if ($UpdateExternal) {
        git submodule update --remote --merge
    }
} elseif (-not (Test-Path $explainerDir)) {
    Write-Host "[1/4] Meng-clone doorlessai/explainer-video ke external\explainer-video..." -ForegroundColor Yellow
    New-Item -ItemType Directory -Force -Path (Join-Path $RepoRoot "external") | Out-Null
    git clone --depth 1 https://github.com/doorlessai/explainer-video.git $explainerDir
}

# 2. Sinkronkan skill explainer-video ke .agents/skills/explainer-video
$skillSrc = Join-Path $explainerDir "skills\explainer-video"
$skillDst = Join-Path $RepoRoot ".agents\skills\explainer-video"
if (Test-Path $skillSrc) {
    Write-Host "[2/4] Menyinkronkan skill explainer-video ke .agents\skills\explainer-video..." -ForegroundColor Yellow
    if (Test-Path $skillDst) { Remove-Item -Recurse -Force $skillDst }
    Copy-Item -Recurse -Force $skillSrc $skillDst
} else {
    Write-Warning "Folder $skillSrc tidak ditemukan. Pastikan submodule explainer-video berhasil diunduh."
}

# 3. Instal dependensi Node untuk doorlessai/explainer-video
if (-not $SkipNpmInstall) {
    if (Get-Command npm -ErrorAction SilentlyContinue) {
        Write-Host "[3/4] Menginstal dependensi Node di external\explainer-video..." -ForegroundColor Yellow
        Push-Location $explainerDir
        npm install
        Pop-Location
    } else {
        Write-Warning "Node.js / npm tidak ditemukan. Lewati npm install untuk explainer-video."
    }
} else {
    Write-Host "[3/4] Melewati npm install (-SkipNpmInstall aktif)." -ForegroundColor DarkGray
}

# 4. Verifikasi Python / uv untuk apissaj/humanizer-id & konten-ig-stickman
Write-Host "[4/4] Memverifikasi runtime Python (humanizer-id & stickman validator)..." -ForegroundColor Yellow
if (Get-Command uv -ErrorAction SilentlyContinue) {
    uv run --no-project python .agents\skills\humanizer-id\scripts\audit.py --help | Select-Object -First 3
    uv run --no-project python .agents\skills\konten-ig-stickman\scripts\validate_stickman_pack.py --help | Select-Object -First 3
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
    python .agents\skills\humanizer-id\scripts\audit.py --help | Select-Object -First 3
    python .agents\skills\konten-ig-stickman\scripts\validate_stickman_pack.py --help | Select-Object -First 3
} else {
    Write-Warning "uv / python tidak ditemukan. Instal uv (https://docs.astral.sh/uv/) untuk menjalankan skrip audit & validator."
}

Write-Host "`nSetup selesai! Semua skill di .agents\skills siap digunakan." -ForegroundColor Green
