---
name: konten-ig-stickman
description: >-
  End-to-end pre-production workflow for Bank Upwise vertical stickman Instagram Reels
  (1080x1920, 30 fps, Bahasa Indonesia) mapped to Codex Stickman Mapper catalog 1.1.0
  (ST01-ST26 and mapped Remotion financial components). Preserves the legacy presenter
  workflow, Indonesian economic/fiscal/financial research, apissaj/humanizer-id
  editorial standards, and Bank Upwise SEO alignment while generating plan-only
  code_graphic pre-production ZIP packs validated for Codex local import.
---

# Konten IG Stickman (`konten-ig-stickman`) — Mapper Catalog `1.1.0`

Alur kerja praproduksi terpisah untuk membuat satu episode **Instagram Reels vertikal bergaya stickman minimal line art** (`1080x1920`, `30 fps`, default `60 detik`, Bahasa Indonesia) yang langsung terpetakan ke **Codex Stickman Mapper `1.1.0`** ([catalogs/catalog.json](catalogs/catalog.json)) hanya dengan **satu perintah per episode**.

> **Batas Ketat AGY vs Codex:** Skill ini hanya menghasilkan **paket praproduksi** (`mode: "plan-only"`, `code_graphic`) di `output-stickman/`. **Jangan pernah** memanggil HeyGen, TTS, lip-sync, layanan eksternal berbayar, atau membuat klip talking-head/`avatarId`. **Jangan pernah** menyertakan `catalog.json`, `mapper-panduan.md`, `PROMPT-AGY.txt`, atau gambar pratinjau ke dalam ZIP episode.

## Isolasi & Perlindungan Workflow Presenter Lama

- **Workflow presenter lama tetap utuh:** Skill lama (`upwise-ig-reels-studio`, `ig-literasi-ekonomi-fiskal-vo`, `ig-wealth-management-vo`) dan seluruh ZIP presenter lama di root workspace **tidak pernah diubah atau ditimpa**.
- **Folder keluaran terpisah:** Setiap episode stickman ditulis ke `output-stickman/<slug>/` dan dikemas datar ke `output-stickman/konten-ig-stickman-<slug>-assets.zip`.
- **Utilitas bersama (*read-only*):**
  - `.agents/skills/humanizer-id/PROMPT.md`
  - `.agents/skills/humanizer-id/skills/humanizer-id-jurnalistik-media/SKILL.md`
  - `.agents/skills/upwise-ig-reels-studio/references/bank-upwise-seo-keywords.md`
  - `.agents/skills/upwise-ig-reels-studio/references/completed-topics.md` (anti-duplikasi baca-saja)
- **Referensi permanen milik skill ini:**
  - `.agents/skills/konten-ig-stickman/catalogs/catalog.json` (**sumber tunggal ID karakter, environment, kamera, aksi `ST01`–`ST26`, dan komponen finansial `mapped`**)
  - `.agents/skills/konten-ig-stickman/references/mapper-panduan.md` (aturan detail mapper 1.1.0)
  - `.agents/skills/konten-ig-stickman/references/PRATINJAU.png` (referensi visual 26 adegan `ST01`–`ST26`, **jangan pernah dimasukkan ke ZIP episode**)
  - `.agents/skills/konten-ig-stickman/references/codex-integration.md`
  - `.agents/skills/konten-ig-stickman/references/completed-episodes.md`

## Kontrak Produksi & Katalog Mapper `1.1.0`

1. **Spesifikasi Teknis:**
   - Vertikal `1080x1920` (`9:16`), `30 fps`, `schemaVersion: "1.0.0"`, `mode: "plan-only"`, `catalogVersion: { "animations": "1.1.0" }` (tetap kompatibel mundur dengan `1.0.0` untuk paket `ST01`–`ST20`).
   - Durasi default `60 detik` (maksimal `600 detik`; ikuti durasi yang diminta pengguna).
   - Adegan `scene-01`, `scene-02`, ... menutup `0` sampai `duration` **tanpa celah**, durasi per adegan minimal `1,5 detik` (dianjurkan `3–6 detik`).
2. **Karakter & Suara (Satu Narator per Episode):**
   - Karakter orisinal dari `catalogs/catalog.json`:
     - `devlin` | Rambut pendek, dasi navy | `voiceName`: `sampel` | `voiceId`: `2176094a92fc4008a0aa6e981dae3d2f`
     - `sari-dewi` | Rambut sebahu, blazer navy | `voiceName`: `sari-dewi` | `voiceId`: `8747b89fc93c4eada119e0fa6edb57cd`
     - `anya-geraldine` | Rambut diikat dan kacamata bulat | `voiceName`: `Putri - Soft & Friendly` | `voiceId`: `04f272957cc04779b67afd7a648e5783`
   - Default narator: **`sari-dewi`** (`multiVoice: false`).
   - Jika narator diubah, sinkronkan `narrator`, `voiceName`, `voiceId`, `cast`, dan semua `cues[].speaker` secara konsisten.
   - Isi `cast` dengan narator (`speaks: true`, `role: "narrator"`) dan seluruh pemeran visual (`speaks: false`, `role: "silent_companion"`).
   - Pemeran visual (`visibleCharacters`) bebas dipilih dari katalog: **1 karakter** untuk semua aksi kecuali **`ST17` yang wajib memakai 2 karakter** (urutan menentukan tokoh utama `actions[0].character` dan pendamping).
3. **Pemetaan Aksi `ST01`–`ST26` & Komponen Finansial `mapped`:**
   - **Wajib satu aksi per adegan (`len(actions) == 1`).** Pecah adegan panjang saat aksi berubah.
   - Hanya pilih `componentId` dari `ST01`–`ST26` di `catalogs/catalog.json` (`ST21` `PileUp`, `ST22` `ScrollShop`, `ST23` `StressCart`, `ST24` `SocialFeed`, `ST25` `FlashSale`, `ST26` `ImpulseJar` tersedia sejak `1.1.0`).
   - Pasangkan `financialComponent` (`id` string 2 digit, `name`, `format`) **persis** sesuai `financialId` dari aksi ST tersebut dan hanya yang berstatus `mapped` di `catalogs/catalog.json` (`01`, `07`, `08`, `17`, `19`, `20`, `22`, `24`, `25`, `26`, `28`, `30`). **Dilarang** memilih komponen `reference_only` atau mengarang ID baru.
   - Pilih `setting.environmentId` hanya dari `paper`, `office`, `home`, `city`.
   - Pilih `camera.movement` hanya dari `static`, `push`, `pull`, `pan-left`, `pan-right`.
   - Validasi ketat `labels` dan `values` per ST:
     - Panjang `labels` dan batas karakter tiap label wajib mematuhi `labels` & `labelLimits` di `catalog.json` (kirim `[]` jika 0).
     - `ST07`: 6 angka kronologis untuk bentuk kurva (1 label maks. 22 karakter).
     - `ST11`: 2 bilangan bulat berurutan `1..99` (`values[0] < values[1]`) untuk rentang ilustratif bulan biaya hidup (`labels: []`).
     - `ST16`: 3 label (maks. 6 karakter) dan 3 angka nonnegatif (panjang representasi teks maks. 6 karakter tiap nilai).
     - `ST21`–`ST26` (`1.1.0`): 1 pemeran visual, `values: []`, sisakan ~3 detik setelah `triggerWord` agar animasi selesai terbaca. Khusus `ST26`, hitung spasi dalam batas `12 / 12` karakter (mis. `["Pos bulanan", "Puas sesaat"]`, jangan `"Senang sesaat"` yang 13 karakter).
   - Jika suatu adegan benar-benar tidak memiliki padanan ST yang akurat, cantumkan di `unresolved` dan laporkan ke pengguna sebelum menyatakan paket siap dipetakan. Untuk paket siap dipetakan Codex, `unresolved` harus `[]`.
4. **Aturan Overlay, Cue & Pemicu (`triggerWord`):**
   - `overlay` wajib memiliki `tag` (maks. 18 karakter), `title` (maks. 22), `subtitle` (maks. 22), dan `onScreenText` (maks. 100). Semua satu baris tanpa karakter `|`.
   - `cues` mulai dari `1`, waktu detik maksimal 3 desimal, berurutan, cocok 100% dengan `.srt`. `scene.cueIds` memuat semua cue yang bersinggungan tanpa menggandakan ucapan.
   - `actions[0].cueId` harus termasuk di `scene.cueIds`. `actions[0].triggerWord` berupa kata atau frasa yang muncul **tepat sekali** dalam teks cue tersebut. `actions[0].timeOffsetSec` adalah detik absolut sejak awal video yang berada di dalam rentang cue **dan** rentang adegan.
5. **Aset & Kontrak ZIP (`contoh-episode.zip`):**
   - Gunakan aset `code_graphic` saja (`relativePath: null`, `availability: "available"`), ID unik per aset (mis. `art-ST01`), `catalogId` memakai ID ST terpilih, dan sinkron dua arah antara `scenes[].assetRefs` dan `assets[].reusedInScenes`.
   - **Struktur Markdown (`konten-ig-stickman-<slug>.md`):**
     - Baris 1: `# <Judul>`
     - Baris berikutnya: `Target Durasi VO <N> detik`
     - `## Narasi` — teks narasi bersih **tanpa label adegan** (sama persis dengan `.srt` setelah baris digabung dengan satu spasi).
     - `## Pemetaan Visual Brief` — satu tabel 4 kolom (`| Adegan | Media | Aksi | Teks |`, `Media = Grafis`). **Jangan tambah tabel kedua bernama `Mapping Visual`.**
     - `## Caption Instagram`
     - `## Sumber` (cantumkan sumber primer & periode untuk klaim faktual; beri label jelas bila memakai angka ilustratif).
   - **Struktur ZIP datar (`output-stickman/konten-ig-stickman-<slug>-assets.zip`):**
     - Root datar berisi `konten-ig-stickman-<slug>.md`, `konten-ig-stickman-<slug>.srt`, `storyboard.json`, `asset-manifest.json` (opsional `prompts-stickman.txt` hanya jika diperlukan). Maksimum 4 MiB per berkas. Tanpa subfolder, gambar, audio, video, kode, katalog, panduan, atau pratinjau.

## Alur Eksekusi Satu Perintah per Episode

0. **Sinkronisasi Log Multi-Device:** Jalankan `.\sync-log.ps1 -Mode pull` (Windows) atau `./sync-log.sh pull` (macOS/Linux) agar `completed-topics.md` & `completed-episodes.md` memuat seluruh judul terbaru dari semua perangkat.
1. Baca `catalogs/catalog.json`, `references/mapper-panduan.md`, dan acuan `humanizer-id`.
2. Jika topik kosong, lakukan riset 3–6 bulan terakhir + tawarkan 5 ide baru (cek `completed-topics.md` & `completed-episodes.md`). Jika topik diberikan, langsung produksi.
3. Susun `.srt` (sumber tunggal waktu & ucapan), `.md` (`## Narasi` tanpa label adegan, cocok 100% dengan `.srt`), `storyboard.json`, dan `asset-manifest.json` di `output-stickman/<slug>/`.
4. Kemas ke `output-stickman/konten-ig-stickman-<slug>-assets.zip` menggunakan `.NET System.IO.Compression.ZipFile`.
5. Jalankan validator lokal sebelum melaporkan hasil:
   ```powershell
   uv run --no-project python .agents/skills/konten-ig-stickman/scripts/validate_stickman_pack.py --test-voices --episode-dir output-stickman/<slug> --zip-path output-stickman/konten-ig-stickman-<slug>-assets.zip
   ```
6. Laporkan hasil validasi secara jujur: pisahkan **lolos validasi editorial & mapper**, **aset kode lengkap**, dan **status render Codex** (jangan pernah menyatakan MP4 sudah dibuat sebelum benar-benar dirender di Codex via `npm.cmd run stickman:input -- <id> "<jalur.zip>" -CheckOnly`).
7. **Push Log Anti-Duplikasi Multi-Device:** Catat episode baru ke `references/completed-episodes.md` dan `upwise-ig-reels-studio/references/completed-topics.md`, lalu jalankan `.\sync-log.ps1 -Mode push -Topic "stickman-<slug>"` (atau `./sync-log.sh push "stickman-<slug>"`) agar perangkat lain tidak mengulang ide yang sama.
