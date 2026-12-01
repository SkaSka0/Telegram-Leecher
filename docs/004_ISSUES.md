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
| `TEST` | Uji yang tertunda ([002_TESTING.md](002_TESTING.md)) |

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

### BUG-007 · Perintah kedua tidak membatalkan prompt perintah pertama
- Status: direncanakan
- Prioritas: rendah
- Area: `__main__.py` (`src_request_msg`, handler perintah), `utility/task_manager.py` (`task_starter`)
- Detail: mengirim perintah kedua (misalnya `/lcupload`) sebelum membalas prompt perintah pertama (`/tupload`) meninggalkan dua prompt di chat. `BOT.Mode` dan `src_request_msg` global, sehingga hanya perintah terakhir yang berlaku, tetapi prompt lama tetap tampil dan menyesatkan. Target: perintah baru menggantikan yang lama (prompt lama dihapus, hanya mode terbaru yang berlaku).
- Rencana: simpan referensi prompt aktif di satu tempat (misalnya `MSG.src_request_msg`), lalu di `task_starter` hapus prompt sebelumnya (dibungkus try/except) sebelum mengirim yang baru. Gejala "teks lain menjalankan perintah pertama" belum terlihat dari kode; konfirmasi dengan log saat dikerjakan.

### BUG-008 · Kegagalan zip/7z/unrar/tar/ffmpeg dilaporkan sebagai task selesai
- Status: direncanakan
- Prioritas: sedang
- Area: `utility/converters.py` (`archive`, `extract`, `splitVideo`), `utility/handler.py` (`Leech`, `SendLogs`)
- Detail: exit code proses eksternal diabaikan. Bila alat gagal atau tidak bisa dijalankan, task tetap berakhir `#LEECH_COMPLETE` dengan 0 file. Target: cek exit code dan lemparkan error yang jelas (`TaskAbort`), supaya task berakhir `#TASK_STOPPED` dengan alasan.

### BUG-008 · Kegagalan zip/7z/unrar/tar/ffmpeg dilaporkan sebagai task selesai
- Status: direncanakan
- Prioritas: sedang
- Area: `utility/converters.py` (`archive`, `extract`, `splitVideo`), `utility/handler.py` (`Leech`, `SendLogs`)
- Detail: exit code proses eksternal diabaikan. Bila alat gagal atau tidak bisa dijalankan, task tetap berakhir `#LEECH_COMPLETE` dengan 0 file. Target: cek exit code dan lemparkan `TaskAbort` dengan alasan yang jelas, supaya task berakhir `#TASK_STOPPED`.

### BUG-009 · `extract` memberi `unrar` folder tujuan tanpa garis miring di akhir
- Status: perlu-uji
- Prioritas: rendah
- Area: `utility/converters.py` (`extract`)
- Detail: `unrar x` menganggap argumen terakhir sebagai folder tujuan hanya bila berakhir dengan `/`. Uji 7.2 hanya memakai zip, jadi `.rar` belum teruji. Buat fixture `.rar` lebih dulu untuk memastikan.

### BUG-010 · `splitVideo` tidak membelah bila `ffprobe` gagal
- Status: perlu-uji
- Prioritas: rendah
- Area: `utility/converters.py` (`splitVideo`)
- Detail: bila `ffprobe` gagal, `bitrate = 1000` membuat durasi segmen sangat besar sehingga video tidak terpotong. Bila `bit_rate` tidak ada di JSON, terjadi `KeyError`.

### FEAT-001 · Nama file YouTube berupa judul, bukan ID video
- Status: ide
- Prioritas: rendah
- Area: `downlader/ytdl.py`
- Detail: saat ini template nama memakai `%(id)s`. Bisa diganti ke `%(title)s`, tetapi perlu diperhatikan nama yang terlalu panjang atau berisi karakter khusus. Perilaku sekarang tercatat di [README.md](README.md#sumber-yang-didukung).

### FEAT-002 · `/setname`, `/zipaswd`, `/unzipaswd` bertahan antar link
- Status: ide
- Prioritas: rendah
- Area: `__main__.py` (`handle_url`)
- Detail: `handle_url` mengosongkan ketiganya setiap kali link dikirim, sehingga perintah itu hanya berlaku bila dikirim setelah link. Perbaikan: biarkan pengaturan bertahan dan reset hanya setelah task selesai. Catatan pemakaian di [README.md](README.md#catatan-setname-zipaswd-unzipaswd).

### FEAT-003 · Layanan systemd untuk menjalankan bot otomatis
- Status: ide
- Prioritas: rendah
- Detail: langkah sudah ditulis di [README.md](README.md#menjalankan-sebagai-layanan-systemd), tinggal dipasang dan diuji.

### FEAT-004 · Token Google Drive dan uji 7.5
- Status: ide
- Prioritas: rendah
- Area: `google_auth.py` → `gdrive_token.py`, `downlader/gdrive.py`
- Detail: ditunda karena jarang dipakai dan butuh intervensi manual di browser. Langkah di [008_GDRIVE.md](008_GDRIVE.md); uji 7.5 di [002_TESTING.md](002_TESTING.md#75-google-drive-).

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
- Detail: dikerjakan bersama FEAT-004. Langkah di [008_GDRIVE.md](008_GDRIVE.md).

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
- Area: `colab_leecher/__init__.py`, `requirements.txt`, `.gitignore`, `.env.example` (baru), `docs/README.md`
- Detail: konfigurasi dibaca dari environment (`API_ID`, `API_HASH`, `BOT_TOKEN`, `USER_ID`, `DUMP_ID`) lewat `python-dotenv`. Loader mengubah `API_ID`, `USER_ID`, `DUMP_ID` menjadi `int`, memvalidasi awalan `-100` pada `DUMP_ID`, dan gagal dengan pesan jelas bila ada nilai kosong. `credentials.json` tetap diterima sebagai cadangan selama satu rilis lalu dihapus. Manfaat: TEST-004 tidak butuh `credentials.json` palsu, dan layanan systemd (FEAT-003) bisa memakai `EnvironmentFile=`. Bukan perbaikan keamanan, karena kedua format sama-sama berkas teks yang di-gitignore.
- Catatan: `.env` ditambahkan ke `.gitignore`, `.env.example` berisi placeholder dan di-commit. `my_bot.session` tetap rahasia dan sudah di-gitignore. `_version.py` tidak boleh mengimpor apa pun dari paket, supaya `./run.sh --version` tetap jalan tanpa konfigurasi.
- Prasyarat: TEST-001 sampai TEST-003 sudah selesai. Rilis tersendiri (MINOR), jangan digabung dengan batch resilience (0.2.0).
---

## Selesai

_(Format: `ID · judul · hash commit`)_

- CHORE-001 · Hapus `main.py` (launcher Colab) · 59d6464
- TEST-001 · Uji `/lcupload` (7.8) · lolos 2026-11-27, tanpa perubahan kode
- TEST-002 · Uji `/drupload` (7.9) · lolos 2026-11-27, tanpa perubahan kode
- TEST-003 · Uji tombol Cancel (7.10) · lolos 2026-11-27, tanpa perubahan kode, diulang dan lolos 2026-11-29 setelah batch-resilience
- BUG-005 · Pesan status dengan banyak link · lolos uji 2026-11-27 (100 link terpecah jadi 2 pesan, tanpa perubahan kode). Catatan: baris Task Date ditambahkan setelah pemecahan tanpa cek panjang
- BUG-001 · Satu link gagal atau tidak valid membatalkan seluruh batch · edb242d
- BUG-002 · `media_Identifier` mengembalikan `None` untuk pesan tanpa media · 2d4c12a
- BUG-003 · `applyCustomName` menimpa file bila hasil unduhan lebih dari satu · edb242d (nama per link: FEAT-008)
- BUG-004 · Pesan error Google Drive masih menyebut sel Colab · 2d4c12a
- FEAT-008 · Nama kustom per link · 7b346e6 (rilis 0.3.0)
- SEC-003 · `get_Aria2c_Name` memakai `shell=True` dengan link pengguna · d24a7b0 (rilis 0.3.1)
- SEC-001 · `converters.py` memakai `shell=True` dengan input pengguna · 26ced8b