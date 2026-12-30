# Integrasi Codex — Stickman Mapper `1.0.0`

Katalog mapper resmi Codex kini sudah terpasang permanen di [catalogs/catalog.json](../catalogs/catalog.json) (`version: "1.0.0"`, `schemaVersion: "1.0.0"`, `catalogVersion.animations: "1.0.0"`), disertai panduan resmi di [references/mapper-panduan.md](mapper-panduan.md).

## Batas Tanggung Jawab AGY vs Codex

- **AGY (`konten-ig-stickman`):** Riset, naskah `humanizer-id`, `.srt`, pemetaan `ST01`–`ST20` + 12 komponen finansial `mapped`, penyusunan `storyboard.json` + `asset-manifest.json` (`mode: "plan-only"`, `code_graphic`), validasi lokal, dan pengemasan ZIP datar di `output-stickman/konten-ig-stickman-<slug>-assets.zip`. Tidak memanggil HeyGen, TTS, atau layanan eksternal, serta tidak menyertakan berkas panduan/katalog/pratinjau ke dalam ZIP episode.
- **Codex:** Mengimpor ZIP episode melalui perintah pemeriksaan cepat dan merender VO HeyGen, animasi stickman, subtitle, BGM, serta MP4 final secara lokal.

## Pemeriksaan Cepat di Proyek Codex

```powershell
npm.cmd run stickman:input -- <episode-id> "<jalur-ke-zip>" -CheckOnly
```

Perintah ini memverifikasi pemetaan `storyboard.json`, `asset-manifest.json`, dan `.srt` di importir lokal Codex tanpa menulis episode atau merender MP4. Jangan pernah menyatakan MP4 sudah dibuat dari sisi AGY.
