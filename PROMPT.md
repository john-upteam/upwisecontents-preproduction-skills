# PROMPT.md — Setup Otomatis 1-Klik di Device Baru

Cukup salin (**copy–paste**) blok prompt di bawah ini ke **Google Antigravity / Codex / Cursor / Claude Code** di perangkat baru (di folder kosong mana pun), lalu biarkan AI Agent melakukan seluruh proses *clone*, setup kedua repo eksternal, dan verifikasi secara otomatis tanpa ribet.

---

## Prompt Siap Salin (Copy-Paste ke Agent di Device Baru)

```markdown
Tolong siapkan seluruh workspace praproduksi konten Bank Upwise di perangkat ini dari repositori GitHub berikut:
https://github.com/john-upteam/upwisecontents-preproduction-skills.git

Lakukan langkah-langkah ini secara berurutan sampai semuanya terverifikasi siap pakai:

1. **Clone Repositori beserta Submodule:**
   - Clone `https://github.com/john-upteam/upwisecontents-preproduction-skills.git` menggunakan `--recursive` (jika workspace saat ini masih kosong, boleh clone langsung ke folder `upwisecontents-preproduction-skills` lalu bekerja di dalamnya).
   - Pastikan submodule eksternal `external/explainer-video` (`https://github.com/doorlessai/explainer-video.git`) ikut terunduh. Jika belum, jalankan `git submodule update --init --recursive --depth 1`.

2. **Jalankan Skrip Setup Otomatis sesuai OS:**
   - Di Windows (PowerShell): jalankan `.\setup.ps1`
   - Di macOS / Linux: jalankan `chmod +x setup.sh && ./setup.sh`
   - Pastikan folder `.agents/skills/explainer-video` tersinkronisasi dari `external/explainer-video/skills/explainer-video` dan `npm install` di dalam `external/explainer-video` berhasil dijalankan (instal Node.js / `uv` hanya jika memang diperlukan atau laporkan jika belum terpasang).

3. **Verifikasi 6 Skill & 2 Repo Eksternal:**
   - Pastikan 6 skill berikut ada dan terbaca di `.agents/skills/`:
     1. `upwise-ig-reels-studio`
     2. `ig-literasi-ekonomi-fiskal-vo`
     3. `ig-wealth-management-vo`
     4. `konten-ig-stickman`
     5. `humanizer-id` (`apissaj/humanizer-id`)
     6. `explainer-video` (`doorlessai/explainer-video`)
   - Jalankan cek cepat untuk memastikan semuanya berjalan tanpa error:
     - `humanizer-id`: `scripts/audit.py --help`
     - `konten-ig-stickman`: `scripts/validate_stickman_pack.py --help`
     - `explainer-video`: `node external/explainer-video/core/cli.mjs --help`

4. **Aktifkan Aturan Anti-Duplikasi & Sinkronisasi Log Multi-Device:**
   - Baca `.agents/skills/upwise-ig-reels-studio/SKILL.md`, `.agents/skills/upwise-ig-reels-studio/references/completed-topics.md` (termasuk daftar lengkap folder & `.zip` dari perangkat utama agar tidak pernah mengulang topik/judul lama), dan `.agents/skills/upwise-ig-reels-studio/references/bank-upwise-seo-keywords.md`.
   - Baca juga acuan editorial `.agents/skills/humanizer-id/PROMPT.md` dan `.agents/skills/humanizer-id/skills/humanizer-id-jurnalistik-media/SKILL.md`.
   - **Aturan Wajib Sync 2 Arah Antar Device:**
     - **Sebelum riset / usulkan 5 ide:** selalu jalankan `.\sync-log.ps1 -Mode pull` (Windows) atau `./sync-log.sh pull` (macOS/Linux) untuk menarik log judul terbaru dari GitHub.
     - **Setelah selesai generate konten (Phase 5 / Stickman):** selalu tambahkan judul/topik baru ke `completed-topics.md` (dan `completed-episodes.md` jika stickman), lalu langsung jalankan `.\sync-log.ps1 -Mode push -Topic "<slug>"` (atau `./sync-log.sh push "<slug>"`) agar hanya file log yang ter-push ke GitHub dan seluruh device lain otomatis tersinkronisasi.

5. **Laporan Siap Pakai:**
   - Laporkan status singkat (ringkasan verifikasi skill, repo eksternal, dan jumlah topik anti-duplikasi yang termuat).
   - Setelah siap, tanyakan ke saya POV konten pertama apa yang ingin diproduksi hari ini!
```

---

## Prompt Lanjutan Setelah Setup Selesai (Opsional)

Setelah agent melaporkan setup selesai, Anda bisa langsung memakai salah satu perintah ini:

- **Reels Presenter + B-Roll Google Flow + Remotion (`upwise-ig-reels-studio`):**
  > `Gunakan skill upwise-ig-reels-studio. Berikan 5 ide konten baru untuk POV: [kebijakan fiskal / ruang diskusi alokasi kekayaan / dinamika perbankan / tips finansial rumah tangga].`
- **Reels Stickman Mapper Codex (`konten-ig-stickman`):**
  > `Gunakan skill konten-ig-stickman. Berikan 5 ide baru atau langsung buat episode tentang [topik].`
- **Explainer Video Pure Code (`doorlessai/explainer-video`):**
  > `Gunakan skill explainer-video untuk membuat animasi explainer 9:16 dari brief [nama-file.md].`
