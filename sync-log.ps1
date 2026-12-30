<#
.SYNOPSIS
    Sinkronisasi 2 arah log anti-duplikasi topik (completed-topics.md & completed-episodes.md) antar device via GitHub.
.EXAMPLE
    .\sync-log.ps1 -Mode pull
    .\sync-log.ps1 -Mode push -Topic "konten-ig-fiskal-topik-baru"
#>

param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("pull", "push")]
    [string]$Mode,

    [string]$Topic = "update-log"
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $RepoRoot

$LogFiles = @(
    ".agents/skills/upwise-ig-reels-studio/references/completed-topics.md",
    ".agents/skills/konten-ig-stickman/references/completed-episodes.md"
)

if ($Mode -eq "pull") {
    Write-Host "[sync-log] Menarik log anti-duplikasi terbaru dari origin/main..." -ForegroundColor Cyan
    git pull --rebase --autostash origin main
    if ($LASTEXITCODE -ne 0) {
        Write-Error "[sync-log] GAGAL menarik log dari origin/main (exit code $LASTEXITCODE). Cek koneksi internet / izin akses jaringan."
        exit $LASTEXITCODE
    }
    Write-Host "[sync-log] Log terbaru sudah tersinkronisasi." -ForegroundColor Green
    exit 0
}

if ($Mode -eq "push") {
    Write-Host "[sync-log] Menarik pembaruan terbaru sebelum push (rebase)..." -ForegroundColor Cyan
    git pull --rebase --autostash origin main
    if ($LASTEXITCODE -ne 0) {
        Write-Error "[sync-log] GAGAL menarik pembaruan sebelum push (exit code $LASTEXITCODE)."
        exit $LASTEXITCODE
    }

    foreach ($f in $LogFiles) {
        if (Test-Path $f) {
            git add $f
            if ($LASTEXITCODE -ne 0) {
                Write-Error "[sync-log] GAGAL git add $f (exit code $LASTEXITCODE)."
                exit $LASTEXITCODE
            }
        }
    }

    $staged = git diff --cached --name-only
    if (-not $staged) {
        Write-Host "[sync-log] Tidak ada perubahan pada file log untuk di-push." -ForegroundColor Yellow
        exit 0
    }

    $msg = "log: add $Topic"
    git commit -m $msg
    if ($LASTEXITCODE -ne 0) {
        Write-Error "[sync-log] GAGAL git commit (exit code $LASTEXITCODE)."
        exit $LASTEXITCODE
    }
    git push origin main
    if ($LASTEXITCODE -ne 0) {
        Write-Error "[sync-log] GAGAL git push ke origin/main (exit code $LASTEXITCODE)."
        exit $LASTEXITCODE
    }
    Write-Host "[sync-log] Log '$Topic' berhasil di-push ke origin/main!" -ForegroundColor Green
}
