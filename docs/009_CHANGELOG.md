# Changelog

Semua perubahan penting pada bot dicatat di sini. Aturan penomoran ada di [008_VERSIONING.md](008_VERSIONING.md) (`MAJOR.MINOR.PATCH`). Detail teknis tiap perubahan kode ada di [010_PATCHES.md](010_PATCHES.md).

## [Belum dirilis]

Rencana, belum dikerjakan (lihat [plans/001_batch-resilience.md](plans/001_batch-resilience.md)). Akan menjadi **0.2.0** bila selesai:

- Unduhan YouTube tidak lagi gagal dengan `Requested format is not available`: pemilih format kini mencoba video MP4 + audio M4A, lalu video + audio terbaik, lalu berkas gabungan.
- Satu link gagal atau tidak valid tidak lagi membatalkan seluruh batch; link bermasalah dilewati dan dilaporkan di akhir.
- File parsial dari link yang gagal dibersihkan.
- Nama kustom hanya diterapkan bila hasil unduhan satu file.

## [0.1.2] - 2026-11-25

### Dihapus

- `main.py`, launcher notebook Colab. Digantikan `run.sh`; `README.md` tidak lagi merujuknya.

## [0.1.1] - 2026-11-25

### Ditambahkan

- `colab_leecher/_version.py`: satu sumber untuk nomor versi dan metadata build (hasil `git describe`, versi Python, `pyrofork`, `yt-dlp`).
- Perintah `/version` yang menampilkan metadata tersebut.
- Baris versi pada balasan `/start` dan pada log saat bot mulai.
- `./run.sh --version` untuk melihat versi tanpa menjalankan bot.
- Dokumen `002_DEPENDENCIES.md` (daftar paket sistem Arch Linux) dan `008_VERSIONING.md`.

## [0.1.0] - 2026-11-25

Versi pertama fork lokal (Arch Linux), diturunkan dari versi Colab. Patch kode 4.1 sampai 4.15; uji fitur 7.1 sampai 7.7 lolos.

### Ditambahkan

- `run.sh`: skrip untuk menjalankan bot dengan Python dari `.venv`.
- Filter owner pada semua handler pesan dan callback.
- Nama file otomatis untuk media Telegram tanpa `file_name` (foto, voice, video note, dan lainnya), misalnya `photo_<kode>.jpg`.
- Penolakan link Mega dan Terabox di awal dengan pesan yang jelas.
- Gambar hero cadangan bila unduhan `Hero.jpg` gagal.
- Dokumentasi lengkap di folder `docs/` (setup, patch, uji, pemakaian, troubleshooting, backlog, rencana).

### Diubah

- Semua path memakai lokasi lokal: data di `~/.local/share/telegram-leecher/`, hasil `/lcupload` di `~/Downloads/Leecher`.
- `credentials.json` dibaca relatif terhadap root repo; sesi Pyrogram disimpan di root repo.
- Semua mode berjalan lewat satu jalur `Do_Leech`.
- Zona waktu tanggal task menjadi Asia/Jakarta.
- `isLink` mengenali path absolut Linux apa pun yang ada di disk.
- Deteksi GPU memakai `nvidia-smi`; tanpa GPU, konversi video memakai CPU.
- `requirements.txt` disesuaikan untuk lingkungan lokal (Python 3.12, `moviepy<2`, `yt-dlp[default]`).

### Diperbaiki

- Task kini dibatalkan dengan pesan alasan yang jelas saat `aria2c` gagal, bukan melapor selesai dengan 0 file.
- `/drupload` mode Regular tidak lagi mengonversi atau menghapus file asli di folder pengguna.
- Opsi yt-dlp `concurrent_fragment_downloads` sekarang benar-benar berlaku.
- Import `GPUtil` yang rusak di Python 3.12 dihapus.
- Tombol Cancel kini membersihkan folder kerja dan mengirim `#TASK_STOPPED` sebelum task diinterupsi (`cancelTask` memanggil `BOT.TASK.cancel()` paling akhir).
- Menekan Cancel di tengah upload atau kompres tidak lagi memicu `FileNotFoundError` di `Leech()`.


### Dihapus

- Perintah `/gdupload` (butuh Google Drive ter-mount di Colab).
- Integrasi Mega dan Terabox.
- Fungsi `Do_Mirror` dan `Do_Local_Mirror`.

### Keamanan

- Sebelumnya hanya `/settings` yang memeriksa owner, sehingga orang lain bisa memulai unduhan dan mengunggah file lokal lewat `/drupload`. Sekarang semua handler dibatasi ke `USER_ID`.

### Diketahui belum selesai

- Download Google Drive: kode ada, token belum dibuat (uji 7.5 ditunda).
- Uji 7.8 (`/lcupload`), 7.9 (`/drupload`), dan 7.10 (Cancel) belum dikerjakan.
- Satu link yang gagal masih membatalkan seluruh task.
