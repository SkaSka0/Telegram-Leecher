# Issues

Pelacak tunggal untuk **bug**, **fitur**, dan **perbaikan** yang sudah teridentifikasi tetapi belum dikerjakan. Gantinya `BACKLOG.md`. Urutan kerja secara umum ada di [001_PROGRESS.md](001_PROGRESS.md); rencana panjang disimpan di folder [plans/](plans/) dan ditautkan dari entri terkait.

## Cara memakai

**Prefiks ID** (nomor naik terus per prefiks, jangan dipakai ulang):

| Prefiks | Arti |
|---|---|
| `BUG` | Perilaku yang salah |
| `FEAT` | Fitur atau peningkatan baru |
| `CHORE` | Kebersihan repo, dokumentasi, tanpa perubahan perilaku |
| `SEC` | Keamanan dan ketahanan |
| `TEST` | Uji yang tertunda ([005_TESTING.md](005_TESTING.md)) |

**Status:** `ide` → `perlu-uji` (belum pasti ada) → `direncanakan` (sudah jelas, belum jalan) → `dikerjakan` → `selesai`.

**Prioritas:** `tinggi`, `sedang`, `rendah`.

**Template entri baru** (salin ke bagian "Terbuka"):

```markdown
### TIPE-NNN · Judul singkat
- Status: ide
- Prioritas: sedang
- Area: berkas atau modul terkait
- Detail: satu sampai tiga kalimat (gejala atau tujuan)
- Rencana: [plans/nama.md](plans/nama.md)   <!-- hanya bila ada -->
```

**Saat selesai:** pindahkan entri ke bagian "Selesai", ubah status menjadi `selesai`, dan tambahkan hash commit penyelesaiannya (`git log --oneline`).

---

## Terbuka

### BUG-001 · Satu link gagal atau tidak valid membatalkan seluruh batch
- Status: direncanakan
- Prioritas: tinggi
- Area: `downlader/manager.py`, `aria2.py`, `gdrive.py`, `telegram.py`, `ytdl.py`, `utility/handler.py`, `__main__.py`
- Detail: satu link bermasalah membatalkan seluruh task dan menghapus file link yang sudah selesai. Target: link bermasalah dilewati, ada ringkasan di akhir, task dibatalkan hanya bila semua link gagal.
- Rencana: [plans/001_batch-resilience.md](plans/001_batch-resilience.md)
- Prasyarat: TEST-001 sampai TEST-003 sudah selesai; tinggal `git status --short` bersih.

### BUG-002 · `media_Identifier` mengembalikan `None` untuk pesan tanpa media
- Status: direncanakan (ditangani BUG-001, langkah 3)
- Prioritas: tinggi
- Area: `downlader/telegram.py`
- Detail: link ke pesan teks membuat pemanggil crash dengan `TypeError: cannot unpack`. Bila `get_messages` gagal, `message` juga `None` dan memicu `AttributeError`. Seharusnya gagal dengan pesan jelas.
- Rencana: [plans/001_batch-resilience.md](plans/001_batch-resilience.md)

### BUG-003 · `applyCustomName` menimpa file bila hasil unduhan lebih dari satu
- Status: direncanakan (ditangani BUG-001, langkah 10)
- Prioritas: tinggi
- Area: `utility/helper.py`
- Detail: semua file diganti ke satu nama. Target: nama kustom hanya diterapkan bila hasilnya tepat satu file, selain itu dilewati dengan peringatan di laporan akhir. Aturan pemakaian saat ini ada di [004_USAGE.md](004_USAGE.md#nama-file-kustom-dan-password).
- Teramati: 27 November 2026, `/ytupload` dengan 3 link dan satu `[nama.mp4]`. Ketiga unduhan selesai (log yt-dlp `finished`), tetapi hanya satu file terupload, karena `os.rename` menimpa file yang sudah ada tanpa peringatan. Terjadi di semua mode, bukan hanya `/ytupload`.
- Catatan: pengguna memberi 3 nama (satu per link). `handle_url` hanya punya satu slot `BOT.Options.custom_name`, dan loop `for _ in range(3)` membaca baris dari bawah sehingga nama paling atas menimpa yang lain; lalu `applyCustomName` menerapkannya ke semua file. Kebutuhan sebenarnya (nama per link) dicatat sebagai FEAT-008.
- Rencana: [plans/001_batch-resilience.md](plans/001_batch-resilience.md)

### BUG-004 · Pesan error Google Drive masih menyebut "Run the Google Drive Cell"
- Status: direncanakan (ditangani BUG-001, langkah 3)
- Prioritas: rendah
- Area: `downlader/gdrive.py` (`build_service`)
- Detail: sisa teks Colab. Ganti dengan petunjuk lokal (jalankan `gdrive_token.py`, lihat [011_GDRIVE.md](011_GDRIVE.md)). Sebaiknya dikerjakan bersamaan dengan FEAT-004.

### BUG-007 · Perintah kedua tidak membatalkan prompt perintah pertama
- Status: direncanakan
- Prioritas: rendah
- Area: `__main__.py` (`src_request_msg`, handler perintah), `utility/task_manager.py` (`task_starter`)
- Detail: mengirim perintah kedua (misalnya `/lcupload`) sebelum membalas prompt perintah pertama (`/tupload`) meninggalkan dua prompt di chat. `BOT.Mode` dan `src_request_msg` global, sehingga hanya perintah terakhir yang berlaku, tetapi prompt lama tetap tampil dan menyesatkan. Target: perintah baru menggantikan yang lama (prompt lama dihapus, hanya mode terbaru yang berlaku).
- Rencana: simpan referensi prompt aktif di satu tempat (misalnya `MSG.src_request_msg`), lalu di `task_starter` hapus prompt sebelumnya (dibungkus try/except) sebelum mengirim yang baru. Gejala "teks lain menjalankan perintah pertama" belum terlihat dari kode; konfirmasi dengan log saat dikerjakan.

### FEAT-001 · Nama file YouTube berupa judul, bukan ID video
- Status: ide
- Prioritas: rendah
- Area: `downlader/ytdl.py`
- Detail: saat ini template nama memakai `%(id)s`. Bisa diganti ke `%(title)s`, tetapi perlu diperhatikan nama yang terlalu panjang atau berisi karakter khusus. Perilaku sekarang tercatat di [004_USAGE.md](004_USAGE.md#sumber-yang-didukung).

### FEAT-002 · `/setname`, `/zipaswd`, `/unzipaswd` bertahan antar link
- Status: ide
- Prioritas: rendah
- Area: `__main__.py` (`handle_url`)
- Detail: `handle_url` mengosongkan ketiganya setiap kali link dikirim, sehingga perintah itu hanya berlaku bila dikirim setelah link. Perbaikan: biarkan pengaturan bertahan dan reset hanya setelah task selesai. Catatan pemakaian di [004_USAGE.md](004_USAGE.md#catatan-setname-zipaswd-unzipaswd).

### FEAT-003 · Layanan systemd untuk menjalankan bot otomatis
- Status: ide
- Prioritas: rendah
- Detail: langkah sudah ditulis di [003_SETUP.md](003_SETUP.md#langkah-5-service-systemd-opsional), tinggal dipasang dan diuji.

### FEAT-004 · Token Google Drive dan uji 7.5
- Status: ide
- Prioritas: rendah
- Area: `google_auth.py` → `gdrive_token.py`, `downlader/gdrive.py`
- Detail: ditunda karena jarang dipakai dan butuh intervensi manual di browser. Langkah di [011_GDRIVE.md](011_GDRIVE.md); uji 7.5 di [005_TESTING.md](005_TESTING.md#75-google-drive-).

### FEAT-008 · Nama kustom per link
- Status: direncanakan
- Prioritas: sedang
- Area: `__main__.py` (`handle_url`), `utility/variables.py` (`BOT.Options`), `utility/helper.py` (`applyCustomName`, `get_Aria2c_Name`), `downlader/manager.py`
- Detail: saat ini hanya ada satu `BOT.Options.custom_name`. Target: banyak baris `[nama]` dipasangkan dengan link menurut urutan (nama ke-N untuk link ke-N). Jumlah nama harus sama dengan jumlah link; bila tidak sama, pesan ditolak dengan penjelasan, bukan ditebak. Nama diterapkan per link tepat setelah link itu berhasil diunduh, memakai snapshot file per link dari rencana batch-resilience; link yang menghasilkan lebih dari satu file (playlist, folder Drive) tidak dinamai. Mode Compress tetap satu nama (nama arsip). Nama di pesan status juga per link. Batas tiga argumen pada `handle_url` perlu dilonggarkan agar nama tidak menghabiskan jatah password.
- Kasus uji nyata: `/ytupload` dengan tiga link `.m3u8` dan tiga baris `[Secret teaching eps 01]` sampai `03` harus menghasilkan tiga file dengan nama itu. Nama tanpa ekstensi otomatis diberi ekstensi file asli (`.mp4`), supaya jenis file dan pemutaran tetap benar.
- Prasyarat: batch-resilience selesai (butuh snapshot file per link). Rilis tersendiri (MINOR). Sebelum itu BUG-003 ditutup oleh langkah 10 batch-resilience (nama dilewati bila hasil lebih dari satu file).

### SEC-001 · `converters.py` memakai `shell=True` dengan input pengguna
- Status: ide
- Prioritas: sedang
- Area: `utility/converters.py` (`ffmpeg`, `unrar`, `7z`, `zip`, `tar`)
- Detail: nama file dan password zip dimasukkan ke string perintah. Karakter khusus (misalnya tanda kutip tunggal pada nama file) bisa merusak perintah. Risiko rendah karena bot hanya melayani owner, tetapi layak dirapikan dengan `subprocess` berbentuk daftar argumen.

### SEC-002 · `/drupload` menerima path absolut apa pun
- Status: ide
- Prioritas: rendah
- Area: `utility/helper.py` (`isLink`), `utility/task_manager.py`
- Detail: patch 4.5 sengaja membuka semua path yang ada di disk. Pertimbangkan daftar folder yang diizinkan.

### CHORE-001 · Hapus `main.py` (launcher Colab)
- Status: direncanakan
- Prioritas: rendah
- Detail: sudah digantikan `run.sh`. Perintah: `git rm main.py`, commit `chore: remove the Colab launcher`. Perhatikan: `README.md` masih menyebut `main.py`, jadi kerjakan bersama CHORE-003.

### CHORE-002 · Ganti `google_auth.py` dengan `gdrive_token.py`
- Status: ide
- Prioritas: rendah
- Detail: dikerjakan bersama FEAT-004. Langkah di [011_GDRIVE.md](011_GDRIVE.md).

### CHORE-003 · Perbarui `README.md` utama ke cara pakai lokal
- Status: ide
- Prioritas: sedang
- Detail: Hapus bagian Colab (tombol notebook, peringatan kebijakan Colab) dan perbarui daftar struktur kode (tambahkan `run.sh`, `_version.py`, dan `docs/`).

### CHORE-004 · Hapus sisa teks Colab di bot
- Status: ide
- Prioritas: rendah
- Area: `utility/helper.py` (`sysINFO`), `utility/handler.py` (`SendLogs`, `cancelTask`), `__main__.py` (`/start`, `/help`)
- Detail: label "Colab Usage" di status bot, tombol repo/channel asli, dan teks `/help` yang menyebut `/colabxr`.


### FEAT-007 · Pindahkan konfigurasi dari `credentials.json` ke `.env`
- Status: direncanakan
- Prioritas: sedang
- Area: `colab_leecher/__init__.py`, `requirements.txt`, `.gitignore`, `.env.example` (baru), `docs/003_SETUP.md`, `docs/002_DEPENDENCIES.md`
- Detail: konfigurasi dibaca dari environment (`API_ID`, `API_HASH`, `BOT_TOKEN`, `USER_ID`, `DUMP_ID`) lewat `python-dotenv`. Loader mengubah `API_ID`, `USER_ID`, `DUMP_ID` menjadi `int`, memvalidasi awalan `-100` pada `DUMP_ID`, dan gagal dengan pesan jelas bila ada nilai kosong. `credentials.json` tetap diterima sebagai cadangan selama satu rilis lalu dihapus. Manfaat: TEST-004 tidak butuh `credentials.json` palsu, dan layanan systemd (FEAT-003) bisa memakai `EnvironmentFile=`. Bukan perbaikan keamanan, karena kedua format sama-sama berkas teks yang di-gitignore.
- Catatan: `.env` ditambahkan ke `.gitignore`, `.env.example` berisi placeholder dan di-commit. `my_bot.session` tetap rahasia dan sudah di-gitignore. `_version.py` tidak boleh mengimpor apa pun dari paket, supaya `./run.sh --version` tetap jalan tanpa konfigurasi.
- Prasyarat: TEST-001 sampai TEST-003 sudah selesai. Rilis tersendiri (MINOR), jangan digabung dengan batch resilience (0.2.0).
---

## Selesai

_(Format: `ID · judul · hash commit`)_

- CHORE-001 · Hapus `main.py` (launcher Colab) · 59d6464
- TEST-001 · Uji `/lcupload` (7.8) · lolos 2026-11-27, tanpa perubahan kode
- TEST-002 · Uji `/drupload` (7.9) · lolos 2026-11-27, tanpa perubahan kode
- TEST-003 · Uji tombol Cancel (7.10) · lolos 2026-11-27, tanpa perubahan kode (diulang setelah BUG-001)
- BUG-005 · Pesan status dengan banyak link · lolos uji 2026-11-27 (100 link terpecah jadi 2 pesan, tanpa perubahan kode). Catatan: baris Task Date ditambahkan setelah pemecahan tanpa cek panjang
