# Upwise IG Reels Pre-Production Skills

> **Mau setup tanpa ribet di perangkat baru?** Cukup buka [**PROMPT.md**](PROMPT.md), salin prompt 1-klik di dalamnya, dan tempel langsung ke Google Antigravity / Codex / Cursor / Claude Code—agent akan otomatis melakukan *clone*, setup kedua repo eksternal, dan verifikasi sampai siap produksi.

Paket proyek portabel berisi seluruh skill praproduksi konten Instagram Reels (`9:16`) Bank Upwise beserta integrasi dua repositori eksternal utama (**`apissaj/humanizer-id`** dan **`doorlessai/explainer-video`**) agar mudah dibagikan dan langsung berjalan di perangkat lain (Google Antigravity, Codex, Cursor, atau Claude Code).

## Struktur Proyek

```text
.
├── .agents/skills/
│   ├── upwise-ig-reels-studio/         # Master studio 5-phase + SEO board + log anti-duplikasi
│   ├── ig-literasi-ekonomi-fiskal-vo/  # Katalog 50 aset Remotion + pacing VO kasual
│   ├── ig-wealth-management-vo/        # Varian POV formal wealth management
│   ├── konten-ig-stickman/             # Workflow stickman + katalog mapper 1.1.0 + validator
│   ├── humanizer-id/                   # (Eksternal) apissaj/humanizer-id (terpasang langsung)
│   └── explainer-video/                # (Auto-sync dari submodule external/explainer-video)
├── external/
│   └── explainer-video/                # (Git Submodule) https://github.com/doorlessai/explainer-video
├── examples/                           # 2 contoh brief .md & .srt verbatim sebagai referensi
├── setup.ps1                           # Skrip setup otomatis Windows (PowerShell)
├── setup.sh                            # Skrip setup otomatis macOS / Linux
├── sync-log.ps1                        # Sinkronisasi 2 arah log anti-duplikasi (Windows)
└── sync-log.sh                         # Sinkronisasi 2 arah log anti-duplikasi (macOS / Linux)
```

## Sinkronisasi Anti-Duplikasi Antar Device (2 Arah via GitHub)

Agar judul dan ide yang sudah dibuat di satu perangkat tidak pernah terulang di perangkat lain, seluruh skill memakai `completed-topics.md` & `completed-episodes.md` sebagai *single source of truth* di GitHub:
- **Sebelum riset / usulkan ide:** `.\sync-log.ps1 -Mode pull` (Windows) atau `./sync-log.sh pull` (macOS/Linux).
- **Setelah selesai Phase 5 / Stickman:** `.\sync-log.ps1 -Mode push -Topic "<slug>"` (Windows) atau `./sync-log.sh push "<slug>"` (hanya meng-commit dan me-push file log `.md`, bukan `.zip`/`.png`).

## Repo Eksternal yang Digunakan

| Repo Eksternal | Fungsi di Workflow | Cara Integrasi |
| :--- | :--- | :--- |
| [`apissaj/humanizer-id`](https://github.com/apissaj/humanizer-id) | Standar editorial bahasa Indonesia (EYD V, bebas klise AI, preset jurnalistik & media) + skrip audit Python | Terpasang langsung di `.agents/skills/humanizer-id/` (~5,2 MB) |
| [`doorlessai/explainer-video`](https://github.com/doorlessai/explainer-video) | Studio motion graphics & explainer video berbasis kode (`Three.js` / Canvas, 130+ template) | Git Submodule di `external/explainer-video/` + auto-sync ke `.agents/skills/explainer-video/` via `setup.ps1` / `setup.sh` |

## Cara Pakai di Perangkat Baru (Quick Start)

### 1. Clone Repositori (beserta Submodule)
```bash
git clone --recursive https://github.com/john-upteam/upwisecontents-preproduction-skills.git
cd upwisecontents-preproduction-skills
```
*(Jika terlanjur `git clone` tanpa `--recursive`, tidak masalah—skrip `setup` akan otomatis mengunduh submodule.)*

### 2. Jalankan Skrip Setup

**Windows (PowerShell):**
```powershell
.\setup.ps1
```

**macOS / Linux:**
```bash
chmod +x setup.sh && ./setup.sh
```

> **Prasyarat:** Git, Node.js 18+ (`npm` untuk `doorlessai/explainer-video`), dan `uv` atau Python 3.12+ (untuk skrip audit `humanizer-id` dan validator `konten-ig-stickman`).

### 3. Verifikasi & Menjalankan Kedua Repo Eksternal

- **Menjalankan Audit `apissaj/humanizer-id`:**
  ```powershell
  uv run --no-project python .agents/skills/humanizer-id/scripts/audit.py examples/konten-ig-fiskal-bpjs-kris-perpres-117-2026.md --preset jurnalistik --report
  ```
- **Menjalankan Galeri / Render `doorlessai/explainer-video`:**
  ```powershell
  cd external/explainer-video
  npm run gallery   # Membuka galeri 130+ template explainer
  ```
- **Menjalankan Validator `konten-ig-stickman`:**
  ```powershell
  uv run --no-project python .agents/skills/konten-ig-stickman/scripts/validate_stickman_pack.py --help
  ```

## Contoh Prompt Cepat untuk Mulai Produksi

Buka folder proyek ini di Google Antigravity / AI Coding Agent, lalu ketik:

- **Mode Reels Presenter + B-Roll Google Flow + Remotion:**
  > `Gunakan skill upwise-ig-reels-studio. Berikan 5 ide konten baru untuk POV: [kebijakan fiskal / ruang diskusi alokasi kekayaan / dinamika perbankan].`
- **Mode Stickman Mapper Codex:**
  > `Gunakan skill konten-ig-stickman. Buat episode baru tentang [topik].`
- **Mode Code-Driven Explainer Video (`doorlessai/explainer-video`):**
  > `Gunakan skill explainer-video untuk membuat animasi explainer 9:16 dari brief [nama-file.md].`
