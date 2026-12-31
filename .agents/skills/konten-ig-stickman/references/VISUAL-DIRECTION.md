# Arahan visual untuk Stickman Mapper 1.1.0

Gunakan PRATINJAU.png sebagai acuan karakter, garis gelap, latar kertas krem dan warna aksen. Pertahankan satu gagasan per adegan. Pilih manusia, benda dan tindakan yang memperlihatkan perubahan. Saat menjelaskan pengeluaran mendadak, tunjukkan uang berpindah dari toples ke tas dan ekspresi tokoh berubah. Hindari teks panjang yang mengulangi VO.

## Format serah terima

- Gunakan skema dasar Mapper 1.1.0 dan empat berkas seperti contoh-resolusi.zip. Tambahkan properti opsional visualDirection pada akar storyboard.json. Salin struktur arah-visual.json, bukan isi ceritanya. Jangan menaruh berkas kelima, media, kredensial, perintah atau kode di ZIP episode.
- Versi arahan adalah 1. Isi style dengan Stickman Mapper 1.1.0. audio dapat berisi bgm-1.MP3 bila musik tersebut diminta dan tersedia di perangkat produksi. Ini hanya referensi nama aset lokal. Untuk tanpa musik, tulis none.
- Buat satu baris visualDirection.scenes per adegan sesuai urutan. scene harus identik dengan scenes[].id. component harus sama dengan actions[0].componentId. Gunakan satu cue per adegan seperti contoh untuk sinkronisasi efek. Jangan mengganti nama di katalog atau voiceId. Gunakan karakter ilustrasi orisinal.
- environment dapat berupa home, office atau city. Pilih berdasarkan konteks. zoom merupakan rasio pembesaran akhir kamera. Mulai dari 1,00. Rekomendasi 1,02–1,08 dan maksimal 1,11 untuk ekspresi dekat. Sisakan margin aman pada posisi kamera terdekat. Atur arah pan di camera.movement sesuai katalog.
- beat mengidentifikasi aksi visual. Pasangan yang dicontohkan ada di tabel. Gunakan none untuk komponen lain dan jelaskan gerakan dalam actions[0].startAction. Preset khusus episode ini memiliki posisi dan waktu yang disusun untuk adegan lima detik. Adaptasi diperlukan bila konteks berbeda.
- transition berupa cut untuk pergantian biasa, page untuk kalender, coin untuk koin yang masuk ke adegan berikutnya, hold untuk penutup. Pastikan gerak keluar memiliki kelanjutan yang jelas. Contoh page menuju trend dan coin menuju drain. Hindari transisi besar yang menutup kata terakhir.
- fx berupa array berisi nol sampai empat objek word dan sound. Setiap word harus muncul tepat satu kali dalam cue sesudah tanda baca dan kapitalisasi diabaikan. Gunakan kata utuh tanpa spasi. Pilih dari tap, tick, coin, swish, down dan up. Letakkan efek pada perubahan penting. Beri jarak sekitar 0,5 detik atau lebih. Codex menentukan detik final dari rekaman.

## Contoh yang dipakai pada episode resolusi

| Komponen | beat | Perubahan utama |
|---|---|---|
| ST01 | calendar | Kalender berganti bulan, tabungan menghilang |
| ST07 | trend | Grafik ilustratif terbentuk, tokoh bereaksi |
| ST20 | pressure | Indikator beban naik sampai merah |
| ST25 | notification | Notifikasi ponsel, promo, hitung mundur |
| ST26 | drain | Koin dari promo beralih ke toples yang terkuras |
| ST17 | choice | Dua pilihan muncul bergantian |
| ST19 | milestones | Langkah tokoh diikuti koin |
| ST15 | checklist | Tiga centang mengikuti tiga kata kerja |
| ST13 | celebrate | Pilihan, ajakan komentar, konfeti |

## Pemeriksaan oleh AGY

1. Pastikan naskah, Markdown, cue dan SRT cocok. Sisakan jeda baca. Usahakan maksimal 97 kata untuk 45 detik jika menulis naskah baru. Jangan mengubah naskah pengguna tanpa izin.
2. Isi startAction dengan kondisi awal, aksi pada kata pemicu dan hasil akhirnya. Contoh yang baik berbunyi “Saat kata Februari, kalender berganti dari JAN ke FEB. Koin keluar dari toples. Saat kandas, tokoh terkejut.” Pilih triggerWord utama sesuai adegan.
3. Tentukan tokoh yang terlihat, ekspresi, tujuan gerak dan properti per adegan. Periksa posisi awal, tengah dan akhir. Jangan menutup wajah, angka atau subtitle. Judul dua baris singkat. Sasarkan 10–18 karakter per baris. Label benda disarankan 1–3 kata. Patuhi batas komponen pada katalog.
4. Validasi jumlah label dan nilai, urutan waktu dan kata pemicu. Cek keterkaitan klaim ekonomi dengan sumber primer dan bedakan angka ilustratif. Untuk grafik ilustratif beri penanda di layar.
5. Laporkan konflik dan daftar kebutuhan ilustrasi baru di chat, di luar ZIP. Beri ringkasan durasi, jumlah adegan, narator, komponen, efek dan transisi. Jangan menyebut pengujian render jika baru memeriksa data.

## Pembagian kerja

AGY menentukan cerita, komposisi, koreografi, kata pemicu dan kesinambungan. Codex menghubungkan data dengan komponen, mengurus VO berizin, timing aktual, perpaduan musik, render dan QA. Objek tambahan ini merupakan usulan serah terima yang diuji untuk episode ini. Importer standar dapat membaca paket dasar tanpa menjalankan efek tambahannya. Renderer perlu adaptor agar semua efek berlaku otomatis di perangkat lain.
