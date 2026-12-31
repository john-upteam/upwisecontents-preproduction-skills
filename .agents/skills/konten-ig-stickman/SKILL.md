---
name: konten-ig-stickman
description: >-
  End-to-end pre-production workflow for Bank Upwise vertical stickman Instagram Reels
  (1080x1920, 30 fps, Bahasa Indonesia) mapped to Codex Stickman Mapper catalog 1.1.0
  (ST01-ST26 and mapped Remotion financial components) with optional DoorlessAI visual
  director styles (A1-A10 and B1-B15) and AGY Preproduction 2.0.0 (12-file data ZIP
  contract) enabled specifically for B9 Whiteboard Animation and B15 Storybook Economics.
  Preserves the legacy presenter workflow, v1 packs, and all other styles.
---

# Konten IG Stickman (`konten-ig-stickman`) — Mapper `1.1.0` + Director Styles + AGY Preproduction `2.0.0` (`B9` & `B15`)

Alur kerja praproduksi terpisah untuk membuat satu episode **Instagram Reels vertikal bergaya stickman / animasi bergaya pilihan** (`1080x1920`, `30 fps`, default `60 detik`, Bahasa Indonesia) yang langsung terpetakan ke **Codex Stickman Mapper `1.1.0`** ([catalogs/catalog.json](catalogs/catalog.json)) dan **Pilihan Gaya DoorlessAI** ([catalogs/director-styles.json](catalogs/director-styles.json)) hanya dengan **satu perintah per episode**.

> **Aktivasi AGY Preproduction `2.0.0`:** Paket 12 berkas data v2.0.0 ([references/KONTRAK-V2.md](references/KONTRAK-V2.md)) **aktif khusus untuk `B9` (Whiteboard Animation) dan `B15` (Storybook Economics)**. Alur presenter lama, paket AGY v1 (4 berkas datar), Remotion Klasik, serta seluruh gaya lain (`A1`–`A10`, `B1`–`B8`, `B10`–`B14`) **tetap dipertahankan tanpa perubahan**.
>
> **Batas Ketat AGY vs Codex:** Skill ini hanya menghasilkan **paket praproduksi data** (`mode: "plan-only"`, `code_graphic`) di `output-stickman/`. **Jangan pernah** menjalankan program/kode dari arsip lampiran, memanggil HeyGen, TTS, lip-sync, layanan eksternal berbayar, mengunggah bahan, membeli kredit, memesan VO, atau merender video. **Jangan pernah** menyertakan `catalog.json`, `director-styles.json`, `DIRECTOR.md`, `KONTRAK-V2.md`, `mapper-panduan.md`, `PROMPT-AGY.txt`, folder `B9/`/`B15/`, skill, gambar pratinjau, ZIP contoh, kode, URL, path lokal, perintah, atau kredensial ke dalam ZIP episode.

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
  - `.agents/skills/konten-ig-stickman/catalogs/director-styles.json` (**sumber tunggal 25 kode gaya visual DoorlessAI: `A1`–`A10` dan `B1`–`B15`**)
  - `.agents/skills/konten-ig-stickman/references/KONTRAK-V2.md` (**kontrak resmi AGY Preproduction `2.0.0` khusus `B9` & `B15`, 12 berkas data di akar ZIP**)
  - `.agents/skills/konten-ig-stickman/references/VISUAL-DIRECTION.md` (**kontrak resmi `visualDirection` untuk Stickman Mapper `1.1.0` `ST01`–`ST26`, jangan dikemas ke ZIP episode**)
  - `.agents/skills/konten-ig-stickman/references/arah-visual-contoh.json` (**contoh struktur `visualDirection`, jangan dikemas ke ZIP episode**)
  - `.agents/skills/konten-ig-stickman/references/DIRECTOR.md` (kontrak resmi field `director.style` dan aturan gaya `A1`–`A10` / `B1`–`B15`)
  - `.agents/skills/konten-ig-stickman/references/mapper-panduan.md` (aturan detail mapper 1.1.0 + DoorlessAI)
  - `.agents/skills/konten-ig-stickman/references/PRATINJAU.png` (referensi visual 26 adegan `ST01`–`ST26`, **jangan pernah dimasukkan ke ZIP episode**)
  - `.agents/skills/konten-ig-stickman/references/codex-integration.md`
  - `.agents/skills/konten-ig-stickman/references/completed-episodes.md`

## Kontrak Produksi & Katalog Mapper `1.1.0`

1. **Spesifikasi Teknis:**
   - Vertikal `1080x1920` (`9:16`), `30 fps`, `schemaVersion: "1.0.0"`, `mode: "plan-only"`, `catalogVersion: { "animations": "1.1.0" }` (tetap kompatibel mundur dengan `1.0.0` untuk paket `ST01`–`ST20`).
   - Durasi default `60 detik` (maksimal `600 detik`, kecuali gaya `B12` yang maksimal `120 detik`; ikuti durasi yang diminta pengguna).
   - Adegan `scene-01`, `scene-02`, ... menutup `0` sampai `duration` **tanpa celah**, durasi per adegan minimal `1,5 detik` (dianjurkan `3–6 detik`).
2. **Pilihan Gaya Visual DoorlessAI (`A1`–`A10` & `B1`–`B15`) — Opsional di `storyboard.json`:**
   - Pada tahap praproduksi (sebelum menyusun `storyboard.json`), tawarkan atau konfirmasi **pilihan gaya visual**:
     - **Default (Remotion Klasik):** **Biarkan field `director` tidak ada** sama sekali di `storyboard.json`. **Jangan pernah** menulis `"director": null`, `"director": {}`, atau `"director": { "style": "" }`.
     - **Gaya DoorlessAI Terpilih:** Tambahkan objek opsional di tingkat teratas `storyboard.json` (sejajar dengan `mode` dan `fps`):
       ```json
       "director": { "style": "B15" }
       ```
     - Gunakan **satu kode** dari `catalogs/director-styles.json` untuk seluruh episode. Kode dalam perintah Codex `-Style` tetap didahulukan saat render.
   - **Daftar Lengkap 25 Gaya (`catalogs/director-styles.json`):**
     - **Seri A (Prompt, Kontinuitas & Panduan Model — `A1`–`A10`):**
       - `A1` · Classic Black & White | `A2` · Modern Pop | `A3` · Prehistoric Cave | `A4` · Cozy Storytelling | `A5` · Historical Cartoon
       - `A6` · Amber Noir | `A7` · Rubber Hose Animation | `A8` · Studio Ghibli | `A9` · Voxel Sandbox | `A10` · Paper Stop Motion
     - **Seri B (Penyusunan Adegan & Pemeriksaan Hasil — `B1`–`B15`):**
       - `B1` · Minimal Line Art | `B2` · Colorful Hand-Drawn | `B3` · Retro TV | `B4` · Survival Thriller | `B5` · Avatar Explainer
       - `B6` · Meme Story Animation | `B7` · Pixel Theater | `B8` · Greek Mythology | `B9` · Whiteboard Animation | `B10` · Slice of Life
       - `B11` · Mind Games | `B12` · Parallax Animation | `B13` · Deadpan History | `B14` · Day-by-Day Survival | `B15` · Storybook Economics
   - **Penyesuaian Arahan Adegan terhadap Gaya Terpilih:**
     - **Jangan mengubah** `schemaVersion: "1.0.0"`, `catalogVersion.animations: "1.1.0"`, struktur ZIP, `cues`, `.srt`, pasangan `ST01`–`ST26`, komponen finansial `mapped`, atau format `1080x1920` / `30 fps`. ID `ST` tetap menyatakan aksi dan tujuan komunikasi; Codex akan menyesuaikan pementasan ke gaya terpilih.
     - **Wajib tulis `actions[0].startAction` secara konkret** yang selaras dengan gaya terpilih: sertakan **posisi awal karakter**, **kontak benda/properti**, **perubahan visual**, dan **hasil akhir adegan** (tanpa mematahkan `triggerWord` dari SRT maupun batas waktu adegan).
     - **Selaraskan elemen adegan** dengan nuansa gaya terpilih:
       - `visibleCharacters`: tetap memakai karakter orisinal katalog (`devlin`, `sari-dewi`, `anya-geraldine`), pilih kombinasi pemeran yang pas dengan ritme gaya.
       - `setting.environmentId`: pilih dari `paper`, `office`, `home`, `city` yang paling mendukung atmosfer gaya (`paper` untuk `B1`/`B9`/`B15`/`A1`, `home` untuk `A4`/`B10`, `city` untuk `A6`/`B4`/`B14`, `office` untuk `B5`/`B11`/`B13`, dst.).
       - `props`: cantumkan daftar properti singkat relevan dengan gaya dan aksi ST (mis. `["toples-tabungan", "tas-belanja"]`) tanpa menyertakan URL/kode/nama IP berhak cipta.
       - `camera.movement`: pilih dari `static`, `push`, `pull`, `pan-left`, `pan-right` sesuai ritme sinematik gaya terpilih (mis. `pan-left`/`pan-right` untuk `B12` Parallax atau `B15` Storybook, `push` untuk dramatisasi `A6`/`B4`/`B11`, `static` untuk `B1`/`B9` Whiteboard).
     - **Aturan Khusus `B12` & `A10`:**
       - **`B12` (Parallax Animation):** Durasi episode maksimal **`120 detik`** dan lazimnya **tanpa ucapan**. Jika episode memakai VO wajib, **laporkan konflik secara eksplisit** kepada pengguna (jangan menghapus berkas `.srt`).
       - **`A10` (Paper Stop Motion):** Periksa kesesuaian naskah dengan arahan **tanpa dialog** dan laporkan catatan/peringatan bila memakai VO wajib (jangan menghapus berkas `.srt`).
     - Selalu gunakan **karakter orisinal** (jangan meniru karakter berhak cipta meski memilih `A8`, `A7`, dsb.).
3. **Karakter & Suara (Satu Narator per Episode):**
   - Karakter orisinal dari `catalogs/catalog.json`:
     - `devlin` | Rambut pendek, dasi navy | `voiceName`: `sampel` | `voiceId`: `2176094a92fc4008a0aa6e981dae3d2f`
     - `sari-dewi` | Rambut sebahu, blazer navy | `voiceName`: `sari-dewi` | `voiceId`: `8747b89fc93c4eada119e0fa6edb57cd`
     - `anya-geraldine` | Rambut diikat dan kacamata bulat | `voiceName`: `Putri - Soft & Friendly` | `voiceId`: `04f272957cc04779b67afd7a648e5783`
   - Default narator: **`sari-dewi`** (`multiVoice: false`).
   - Jika narator diubah, sinkronkan `narrator`, `voiceName`, `voiceId`, `cast`, dan semua `cues[].speaker` secara konsisten.
   - Isi `cast` dengan narator (`speaks: true`, `role: "narrator"`) dan seluruh pemeran visual (`speaks: false`, `role: "silent_companion"`).
   - Pemeran visual (`visibleCharacters`) bebas dipilih dari katalog: **1 karakter** untuk semua aksi kecuali **`ST17` yang wajib memakai 2 karakter** (urutan menentukan tokoh utama `actions[0].character` dan pendamping).
4. **Pemetaan Aksi `ST01`–`ST26` & Komponen Finansial `mapped`:**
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
5. **Aturan Overlay, Cue & Pemicu (`triggerWord`):**
   - `overlay` wajib memiliki `tag` (maks. 18 karakter), `title` (maks. 22), `subtitle` (maks. 22), dan `onScreenText` (maks. 100). Semua satu baris tanpa karakter `|`.
   - `cues` mulai dari `1`, waktu detik maksimal 3 desimal, berurutan, cocok 100% dengan `.srt`. `scene.cueIds` memuat semua cue yang bersinggungan tanpa menggandakan ucapan.
   - `actions[0].cueId` harus termasuk di `scene.cueIds`. `actions[0].triggerWord` berupa kata atau frasa yang muncul **tepat sekali** dalam teks cue tersebut. `actions[0].timeOffsetSec` adalah detik absolut sejak awal video yang berada di dalam rentang cue **dan** rentang adegan.
6. **Aset & Kontrak ZIP (`contoh-episode.zip` & `contoh-b15.zip`):**
   - Gunakan aset `code_graphic` saja (`relativePath: null`, `availability: "available"`), ID unik per aset (mis. `art-ST01`), `catalogId` memakai ID ST terpilih, dan sinkron dua arah antara `scenes[].assetRefs` dan `assets[].reusedInScenes`.
   - **Struktur Markdown (`konten-ig-stickman-<slug>.md`):**
     - Baris 1: `# <Judul>`
     - Baris berikutnya: `Target Durasi VO <N> detik`
     - `## Narasi` — teks narasi bersih **tanpa label adegan** (sama persis dengan `.srt` setelah baris digabung dengan satu spasi).
     - `## Pemetaan Visual Brief` — satu tabel 4 kolom (`| Adegan | Media | Aksi | Teks |`, `Media = Grafis`). **Jangan tambah tabel kedua bernama `Mapping Visual`.**
     - `## Caption Instagram` (wajib disertai 5–8 **hashtags** relevan untuk media sosial, termasuk `#BankUpwise` & `#LiterasiKeuangan`)
     - `## Sumber` (cantumkan sumber primer & periode untuk klaim faktual; beri label jelas bila memakai angka ilustratif).
   - **Struktur ZIP datar (`output-stickman/konten-ig-stickman-<slug>-assets.zip`):**
     - Root datar berisi **tepat 4 berkas standar**: `konten-ig-stickman-<slug>.md`, `konten-ig-stickman-<slug>.srt`, `storyboard.json`, `asset-manifest.json`. Maksimum 4 MiB per berkas. Tanpa berkas kelima, subfolder, gambar, audio, video, kode, katalog (`catalog.json`, `director-styles.json`), panduan (`DIRECTOR.md`, `VISUAL-DIRECTION.md`, `arah-visual-contoh.json`, `mapper-panduan.md`, `PROMPT-AGY.txt`), atau pratinjau (`PRATINJAU.png`).
7. **Arahan Visual (`visualDirection`) — Permanen untuk Stickman Mapper `1.1.0` (`ST01`–`ST26`):**
   - Untuk setiap episode **Stickman Mapper `1.1.0` (`ST01`–`ST26`)**, wajib menyertakan objek **`visualDirection`** di akar `storyboard.json` (mengikuti struktur [references/arah-visual-contoh.json](references/arah-visual-contoh.json) dan [references/VISUAL-DIRECTION.md](references/VISUAL-DIRECTION.md), **tanpa menyalin cerita contoh** dan tetap mengirim **4 berkas standar** di akar ZIP):
     - `version`: `1`, `style`: `"Stickman Mapper 1.1.0"`, `audio`: `"none"` (atau nama aset lokal seperti `"bgm-1.MP3"` bila diminta & tersedia di perangkat produksi).
     - `scenes`: 1 baris per adegan berurutan; `scene == scenes[].id`, `component == actions[0].componentId`, dan gunakan **1 cue per adegan** untuk sinkronisasi efek.
     - `environment`: pilih `home`, `office`, atau `city` sesuai konteks adegan.
     - `zoom`: rasio pembesaran akhir kamera (`1.00` s.d. maks. `1.11`; rekomendasi `1.02–1.08`, maks. `1.11` untuk ekspresi dekat; sisakan margin aman).
     - `beat`: gunakan preset teruji (`calendar`, `trend`, `pressure`, `notification`, `drain`, `choice`, `milestones`, `checklist`, `celebrate`) **hanya bila relevan dengan cerita**. **Jangan mengulang kalender atau promo jika topiknya berbeda.** Gunakan `"none"` untuk konteks/komponen lain dan tulis kondisi awal, aksi pemicu, dan hasil akhir secara konkret di `actions[0].startAction`.
     - `transition`: `cut` (biasa), `page` (kalender), `coin` (koin mengalir ke adegan berikutnya), atau `hold` (penutup). Hindari transisi besar yang menutup kata terakhir.
     - `fx`: array `0..4` objek `{ "word": "<kata_utuh_tanpa_spasi>", "sound": "tap|tick|coin|swish|down|up" }`. Setiap `word` wajib muncul **tepat sekali** di cue adegan tersebut setelah mengabaikan tanda baca & kapitalisasi, dengan jarak antar-efek sekitar ≥ `0,5 detik`.
   - Untuk naskah baru berdurasi `45 detik`, usahakan maksimal **97 kata** dengan jeda baca yang cukup, judul 2 baris singkat (`10–18` karakter/baris), dan label benda `1–3` kata.
   - Dalam laporan chat (di luar ZIP), selalu **bedakan preset `visualDirection` yang sudah ada dari arahan yang membutuhkan ilustrasi baru di Codex**, serta jangan mengklaim renderer otomatis mendukung arahan baru.

## Alur Eksekusi Praproduksi (Wajib Gerbang Konfirmasi Ide & Narasi)

1. Baca `catalogs/catalog.json`, `catalogs/director-styles.json`, `references/DIRECTOR.md`, `references/KONTRAK-V2.md`, `references/mapper-panduan.md`, dan acuan `humanizer-id`.
2. **Gerbang Konfirmasi Wajib (Ide + Draf Narasi Lengkap) — Sebelum Membuat Berkas Episode:**
   - **Berlaku untuk seluruh gaya (v1 maupun v2 `B9`/`B15`), baik saat topik belum ada maupun saat pengguna sudah memberikan topik.**
   - Jika topik kosong, lakukan riset 3–6 bulan terakhir + tawarkan 5 ide baru (cek `completed-topics.md` & `completed-episodes.md`) beserta rekomendasi gaya visual.
   - Setelah topik dipilih (atau diberikan langsung oleh pengguna), **JANGAN langsung menulis berkas JSON/SRT/ZIP**. Presentasikan terlebih dahulu kepada pengguna:
     1. **Judul & sudut pandang ide** (beserta gaya visual, durasi target, narator & pemeran visual, dan sumber fakta utama jika berbasis berita).
     2. **Draf narasi lengkap** yang akan diucapkan narator (termasuk pembagian poin/adegan singkat).
   - **Tunggu persetujuan atau revisi dari pengguna** sebelum melangkah ke tahap pembuatan berkas episode.
3. Setelah ide dan narasi disetujui pengguna, susun berkas episode (`v1`: 4 berkas; `v2 B9/B15`: 12 berkas data + opsional `vignette.png`) di `output-stickman/<slug>/`.
4. Kemas ke `output-stickman/konten-ig-stickman-<slug>-assets.zip` menggunakan `.NET System.IO.Compression.ZipFile`.
5. Jalankan validator lokal sebelum melaporkan hasil:
   ```powershell
   uv run --no-project python .agents/skills/konten-ig-stickman/scripts/validate_stickman_pack.py --test-voices --episode-dir output-stickman/<slug> --zip-path output-stickman/konten-ig-stickman-<slug>-assets.zip
   ```
6. Laporkan hasil validasi secara jujur: pisahkan **gaya visual terpilih** (`classic` atau kode `A1`–`B15`), **peringatan khusus (`B12`/`A10` jika ada)**, **lolos validasi editorial & mapper**, **aset kode lengkap**, dan **status render Codex** (jangan pernah menyatakan MP4 sudah dibuat sebelum benar-benar dirender di Codex via `npm.cmd run stickman:input -- <id> "<jalur.zip>" -CheckOnly`).

---

## AGY Preproduction `2.0.0` (Aktif Khusus `B9` & `B15`)

Ketika pengguna memilih **`B9` (Whiteboard Animation)** atau **`B15` (Storybook Economics)** — atau belum memilih gaya dan menyepakati rekomendasi `B9` (penjelasan bertahap) / `B15` (keputusan & konsekuensi ekonomi) — gunakan **Kontrak AGY Preproduction `2.0.0`** ([references/KONTRAK-V2.md](references/KONTRAK-V2.md)). Untuk Remotion Klasik dan seluruh gaya lain (`A1`–`A10`, `B1`–`B8`, `B10`–`B14`), tetap gunakan alur **v1 (4 berkas datar)** di atas.

### 1. Struktur ZIP Datar Wajib (Tepat 12 Berkas Data di Akar ZIP)
Nama arsip disarankan `output-stickman/konten-ig-stickman-<slug>-assets.zip`, maksimal `4 MiB` per berkas, UTF-8, **tanpa file tambahan, subfolder, URL, path lokal, ekspresi, kode, katalog, skill, atau ZIP contoh**:

- **Empat berkas dasar:**
  1. `brief.md` — `# <Judul>`, baris `Target Durasi VO <N> detik`, `## Narasi` berisi teks ucapan persis sama dengan `voice.srt` (pemetaan visual dihasilkan Codex dari `storyboard.json`), serta `## Caption Instagram` yang wajib menyertakan 5–8 **hashtags** relevan untuk media sosial.
  2. `voice.srt` — Nomor mulai `1`, format `HH:MM:SS,mmm --> HH:MM:SS,mmm`, berurutan tanpa tumpang tindih, teks cocok 100% dengan `cues`.
  3. `storyboard.json` — `schemaVersion: "1.0.0"`, `catalogVersion.animations: "1.1.0"`, `mode: "plan-only"`, `director: { "style": "B9" | "B15" }`, `1080x1920`, `30 fps`, durasi bulat dalam frame maks. `600 detik`, satu narator dari `catalog.json`, `multiVoice: false`, `unresolved: []`, `triggerWord` unik & terucap di dalam `cueId`.
  4. `asset-manifest.json` — `schemaVersion: "1.0.0"`, `episodeSlug` cocok, setiap `assetRefs` menunjuk `assets.id` dengan `category: "code_graphic"`, `relativePath: null`, `availability: "available"`, dan sinkron dengan `reusedInScenes`.
- **Delapan berkas arahan:**
  5. `director.json` — `{ "version": "2.0.0", "style": "B9"|"B15", "episodeSlug": "<slug>" }`.
  6. `characters.json` — Array maks. 12 profil unik (`alias` dari `cast`, `shirt` 6 digit hex tanpa `#`, `hair`: `bun`|`crop`|`wave`); wajib memuat semua `visibleCharacters`.
  7. `scene-layout.json` — Array 1 baris per scene berurutan (`scene`, `objects`, maks. 32 objek). Koordinat logis `540×960` (`x`: `22..518`, `y`: `80..738`), `id` unik per scene (`^[a-z][a-z0-9-]{0,29}$`), `kind`: `actor` (`mood`: `happy`|`sad`|`wow`, `size <= 150`), `coin`, `jar`, `bag`, `box`, `bar`, `label` (`text` 1 baris `<= 32`, `size <= 55`), `price` (khusus `B15`, `amount` bulat `0..10^12`, `size <= 48`), `path` (`points` 2–128 pasang relatif ke `at`, `size` `1..8`).
  8. `animation-timeline.json` — Array per scene (`scene`, `events`, maks. 64 event). Tiap event: `target` (wajib ada di `scene-layout.json` adegan tsb.), `type`, `at` (detik relatif atau `"trigger"`), `offset` opsional (`-5..5`), `duration >= 0.1`, selesai di dalam adegan, tanpa tumpuk pada objek yang sama.
  9. `stroke-plan.json` — Array per scene (`scene`, `strokes`).
     - **`B9`:** Tepat 1 entri per objek di `scene-layout.json`, kronologis tanpa tumpang tindih (satu pena), selesai di dalam adegan, objek tidak boleh digerakkan sebelum selesai digambar.
     - **`B15`:** `strokes: []` di setiap adegan.
  10. `camera-plan.json` — Array per scene (`scene`, `zoom`). **`B9`** wajib `zoom: 1`; **`B15`** menerima `1` hingga `1.08`.
  11. `audio-plan.json` — `{ "bgm": "none"|"local", "effects": [...] }` (maks. 80 efek, `sound`: `coin`|`tap`|`tick`|`lock`, `db`: `-42..-10`, `at`: numerik relatif atau `"trigger"`, `offset` opsional `-5..5`).
  12. `render-config.json` — `{ "width": 1080, "height": 1920, "fps": 30, "captionWords": 1..5 }` (anjuran `2`–`3` untuk bahasa Indonesia). Jika menyertakan overlay `vignette.png`, gunakan default `"vignetteOverlay": { "file": "vignette.png", "opacity": 0.85, "blendMode": "multiply" }`.

### 2. Aturan Khusus Gaya `B9` vs `B15`
- **`B9` (Whiteboard Animation):**
  - Satu pena berurutan; tidak ada goresan pena paralel dan tidak ada dua gerakan B9 simultan.
  - `type` hanya `move` atau `drag` (wajib `to: [x, y]` absolut); jangan gerakkan `path`.
  - Wajib memuat **minimal satu aksi `drag` koin bermakna** dengan `duration >= 0.5` detik dan jarak `>= 40` unit, serta **ruang kosong pada antrean pena (`stroke-plan.json`) selama `drag` berlangsung**.
  - **Standar Kreativitas & Kepadatan Visual B9 (Wajib untuk Konten Berikutnya):**
    - Jangan hanya menaruh 4–5 ikon polos berulang (`bag`/`box`/`jar`/`coin` saja). Targetkan **`8–14` objek terkurasi per adegan** (maks. 32 sesuai kontrak) dengan kombinasi:
      - **Ilustrasi `path` orisinal** sesuai konteks kalimat (garis bawah judul, panah lengkung penghubung sebab-akibat, gelembung bicara/pikiran, tanda silang `X` vs centang `✓`, kotak sorotan, ikon sketsa sederhana seperti cangkir kopi, kalender, grafik garis).
      - **Label penjelas ringkas (`label`)** di dekat tiap properti/opsi agar alur penjelasan langsung terbaca di papan tulis.
      - **Grafik perbandingan (`bar`)** atau susunan multi-koin saat menjelaskan perbandingan/progres, dengan variasi warna tinta spidol bermakna (`2c5282` navy utama, `c0392b` merah peringatan/silang, `2f855a` hijau solusi/centang, `d4a017` emas koin).
    - Jika ingin menggabungkan komponen Remotion `mapped` (`financialComponent` di `storyboard.json`) di atas papan tulis B9, sertakan opsi `"remotionOverlay": { "enabled": true, "mode": "financial-component" }` pada `render-config.json` (dieksekusi di sisi renderer Codex bila sudah didukung).
- **`B15` (Storybook Economics):**
  - `strokes: []` di semua adegan; `zoom` antara `1` dan `1.08`.
  - `type`: `move` (dengan `to`, bukan `path`), `point` (gestur `actor`), `bounce` (reaksi), atau `pop` (kemunculan objek yang disembunyikan sampai waktu event).
  - Wajib memperlihatkan **konsekuensi pilihan ekonomi dengan angka konsisten** (mis. memakai objek `price` dengan `amount` rupiah bulat dan `bar`/properti yang selaras dengan narasi).

### 3. Validasi Lokal v2.0.0 (AGY)
Jalankan validator lokal yang otomatis mendeteksi kontrak `2.0.0` (atau gunakan flag `--v2`):
```powershell
uv run --no-project python .agents/skills/konten-ig-stickman/scripts/validate_stickman_pack.py --v2 --test-voices --episode-dir output-stickman/<slug> --zip-path output-stickman/konten-ig-stickman-<slug>-assets.zip
```
Selalu bedakan secara eksplisit dalam laporan antara **pemeriksaan praproduksi AGY** (validasi kontrak data 12 berkas) dengan **validasi dan render Codex** (`mp4_sudah_dibuat: false` sampai benar-benar dirender di Codex).
