# Integrasi Codex — Stickman Mapper `1.1.0` + Pilihan Gaya DoorlessAI

Katalog mapper resmi Codex terpasang permanen di [catalogs/catalog.json](../catalogs/catalog.json) (`version: "1.1.0"`, `schemaVersion: "1.0.0"`, `catalogVersion.animations: "1.1.0"`, tetap menerima paket `1.0.0` untuk `ST01`–`ST20`) dan [catalogs/director-styles.json](../catalogs/director-styles.json) (25 gaya visual `A1`–`A10` & `B1`–`B15`), disertai panduan resmi di [references/mapper-panduan.md](mapper-panduan.md) dan [references/DIRECTOR.md](DIRECTOR.md).

## Batas Tanggung Jawab AGY vs Codex

- **AGY (`konten-ig-stickman`):** Riset, naskah `humanizer-id`, `.srt`, pemilihan gaya visual opsional (`director.style` `A1`–`A10` / `B1`–`B15` atau klasik Remotion tanpa field `director`), pemetaan `ST01`–`ST26` + 12 komponen finansial `mapped`, penulisan `startAction` konkret, penyusunan `storyboard.json` + `asset-manifest.json` (`mode: "plan-only"`, `code_graphic`), validasi lokal, dan pengemasan ZIP datar di `output-stickman/konten-ig-stickman-<slug>-assets.zip`. Tidak memanggil HeyGen, TTS, atau layanan eksternal, serta tidak menyertakan berkas panduan/katalog/pratinjau (`catalog.json`, `director-styles.json`, `DIRECTOR.md`, `mapper-panduan.md`, `PROMPT-AGY.txt`, `PRATINJAU.png`) ke dalam ZIP episode.
- **Codex:** Mengimpor ZIP episode melalui perintah pemeriksaan cepat, menyesuaikan pementasan ke gaya `director.style` (atau menimpa via parameter CLI `-Style`), serta merender VO HeyGen, animasi, subtitle, BGM, dan MP4 final secara lokal.

## Pemeriksaan Cepat di Proyek Codex

```powershell
npm.cmd run stickman:input -- <episode-id> "<jalur-ke-zip>" -CheckOnly
```

Untuk menimpa gaya visual saat import/render di Codex (mendahulukan `-Style` di atas `storyboard.json`):

```powershell
npm.cmd run stickman:input -- <episode-id> "<jalur-ke-zip>" -Style B15 -CheckOnly
```

Perintah ini memverifikasi pemetaan `storyboard.json`, `asset-manifest.json`, dan `.srt` di importir lokal Codex tanpa menulis episode atau merender MP4. Jangan pernah menyatakan MP4 sudah dibuat dari sisi AGY.
