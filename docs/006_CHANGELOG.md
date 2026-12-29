# Changelog

Semua perubahan penting pada bot dicatat di sini. Aturan penomoran ada di [005_VERSIONING.md](005_VERSIONING.md) (`MAJOR.MINOR.PATCH`). Detail teknis tiap perubahan kode ada di [007_PATCHES.md](007_PATCHES.md).

## [Belum dirilis]

### Diperbaiki

- Unduhan yt-dlp (termasuk HLS) yang koneksinya putus di tengah kini mencoba ulang fragmen yang gagal, dan gagal dengan alasan jelas bila tetap tidak berhasil. Sebelumnya fragmen dilewati diam-diam, sehingga video berlubang atau terpotong tetapi dilaporkan selesai (BUG-021).
- Status tidak lagi macet selamanya di "Merging YTDL Video..." bila ada file sementara yang tersisa; link ditandai gagal dan sisanya dibersihkan (BUG-021).
- Cancel kini juga mematikan ffmpeg, zip, 7z, dan unrar, serta menghentikan unduhan yt-dlp. Sebelumnya proses itu tetap berjalan di latar belakang (BUG-022).

### Diubah

- Peringatan dan error yt-dlp kini diteruskan ke log terminal, dan baris progres yt-dlp dimatikan dari log. Log hook progres hanya memuat status dan nama file, sehingga cookie dan header tidak lagi tercetak.
- Pembersihan internal: `_wait_ytdl_merge` dan `isYtdlComplete` dihapus. Teks "Merging YTDL Video..." tidak lagi ditampilkan.
- Ikon di teks `/start` diganti dari `◲` menjadi simbol hitam putih yang sesuai isi tiap baris.
- Pembersihan internal: daftar ekstensi arsip dan video kini didefinisikan sekali di `helper.py`, dan fungsi `videoExtFix` yang tidak terjangkau dihapus. Tanpa perubahan perilaku (CHORE-011).
- Pembersihan internal: batas split, batas upload dan panjang pesan Telegram, panjang nama file, serta jeda hapus pesan dan edit status kini konstanta di `utility/constants.py`. Nilainya tidak berubah (CHORE-010).

## [0.6.1] - 2026-12-22

### Diperbaiki

- Bagian split video yang melebihi batas upload Telegram kini dipotong ulang dengan durasi lebih pendek, atau dipecah sebagai zip bila tetap tidak muat.
- Mengirim link atau media lagi sebelum memilih mode kini mengganti prompt lama, sehingga tidak bisa lagi memulai dua task sekaligus (BUG-020).

### Diubah

- Batas split file diturunkan dari 1950 MB ke 1800 MB.
- Bagian hasil split video kini dinomori mulai dari `001` (`.part001.mp4`), bukan `000`.

## [0.6.0] - 2026-12-19

### Ditambahkan

- Baris `referer:` dan `origin:` di bawah link dikirim sebagai header HTTP ke yt-dlp (`/ytupload`, serta link HLS dan YouTube di `/tupload` dan `/lcupload`), untuk situs yang menolak unduhan tanpa header itu. Berlaku untuk seluruh task; link aria2 mengabaikannya (FEAT-012).

### Keamanan

- `/drupload` hanya menerima path di dalam folder home; .. dan symlink di-resolve (SEC-002).

### Diperbaiki

- Baris `DISK Free` di status task kini dibaca dari folder home, tempat `BOT_WORK` berada, bukan dari `/`. Bila `/home` partisi terpisah, angka sebelumnya salah (BUG-019).
- Bagian split hasil `/lcupload` untuk file di atas batas ukuran kini disalin ke `~/Downloads/Leecher`, tidak lagi ke folder `~/Downloads/Leeched_Files` di luar folder mirror (BUG-018).

### Diubah

- Nama mode dan tipe task kini konstanta (`TaskMode`, `TaskType`) di `variables.py`, bukan string tersebar. Tanpa perubahan perilaku (CHORE-009).
- Teks `/start` dan `/help` tidak lagi menyebut Colab. Tombol `/start` kini menuju repositori fork ini, `/help` tanpa tombol, label status menjadi `System Usage`, laporan akhir berjudul `Task Report`, dan log startup menjadi `Bot Started !` (CHORE-004).
- Objek klien Pyrogram `colab_bot` diganti `tg_bot`. Tanpa perubahan perilaku.

### Dihapus

- Tautan notebook Colab di laporan akhir, serta tombol Channel, Group, Git Repo, dan Instructions milik proyek asli di status akhir, notifikasi `#TASK_STOPPED`, dan `/help` (CHORE-004).

## [0.5.2] - 2026-12-10

### Diperbaiki

- `/drupload` yang path-nya hilang sebelum task mulai kini dihentikan dengan `#TASK_STOPPED` dan alasan yang jelas, bukan berhenti diam-diam dengan pesan `#STARTING_TASK` tertinggal (BUG-013).
- State yt-dlp (header, kecepatan, persen, ETA, error) tidak lagi terbawa ke task berikutnya (BUG-014).

### Diubah

- Pembersihan internal: state per task (`Messages`, `Transfer`, `LinkResults`, `YTDL`) direset lewat metode `reset()` masing-masing (CHORE-008). Kelas `TaskError` yang tidak pernah dibaca dihapus, dan `taskScheduler()` kini menangkap `TaskAbort` untuk seluruh tahap task, termasuk persiapan sebelum unduhan.

## [0.5.1] - 2026-12-07

### Diubah

- Pembersihan internal: waktu mulai unduhan Telegram dan header status Google Drive kini disimpan di state bersama (`BotTimes`, `Messages`), dan deklarasi `global` yang tidak terpakai dihapus. Tanpa perubahan perilaku (CHORE-007).

## [0.5.0] - 2026-12-05

### Diperbaiki

- Tombol Cancel kini langsung menghentikan task yang sedang menunggu aria2c tanpa keluaran (misalnya magnet tanpa peer). Sebelumnya baru berhenti setelah Ctrl+C di terminal (BUG-015).
- aria2c dimatikan saat task dibatalkan, tidak lagi dibiarkan berjalan.
- Peringatan torrent khusus Colab tidak lagi tertinggal di status task berikutnya (BUG-012).
- Peringatan `SyntaxWarning: invalid escape sequence` di `aria2.py` hilang; regex progres memakai raw string.

### Dihapus

- Teks peringatan "Torrents Are Strictly Prohibited in Google Colab" (tidak berlaku di versi lokal).

### Ditambahkan

- Link HLS (`.m3u8`) di `/tupload` dan `/lcupload` kini diunduh dengan yt-dlp, bukan aria2, sehingga hasilnya video utuh, bukan berkas playlist teks (FEAT-010).

## [0.4.1] - 2026-12-05

### Diperbaiki

- Status unduhan streaming (m3u8/HLS) kini menampilkan perkiraan ukuran total (berawalan `~`), atau jumlah fragmen bila tidak ada perkiraan, bukan `N/A` (BUG-011).
- Persen unduhan HLS kini dihitung dari perkiraan ukuran atau jumlah fragmen, tidak lagi macet di 0%, dan dibatasi maksimum 100%.
- Kecepatan unduhan yt-dlp kini berakhiran `/s` seperti bagian bot lainnya.

## [0.4.0] - 2026-12-04

### Ditambahkan

- Media yang dikirim langsung ke bot (dokumen, video, audio, voice, foto) setelah `/tupload` atau `/lcupload` kini diunduh seperti link, termasuk beberapa file sekaligus dan semua mode (FEAT-009).

### Diubah

- Dua file bernama sama dari sumber Telegram tidak lagi saling menimpa; yang kedua diberi akhiran `_<id pesan>`.
- Selama `/tupload` atau `/lcupload` menunggu, foto dianggap media, bukan thumbnail.

## [0.3.3] - 2026-12-03

### Diperbaiki

- Kegagalan zip, 7z, unrar, tar, dan ffmpeg (split video) kini membatalkan task dengan alasan yang jelas (`#TASK_STOPPED`), tidak lagi dilaporkan selesai dengan 0 file (BUG-008).
- Password arsip yang salah pada mode Extract tidak lagi menghasilkan `#LEECH_COMPLETE` dengan file 0 byte.
- File sumber tidak lagi dihapus bila pengarsipan, ekstraksi, atau split gagal.
- Baris perintah alat eksternal tidak dicatat ke log, supaya password tidak bocor.

## [0.3.2] - 2026-12-01

### Keamanan

- `converters.py` (konversi video, zip, ekstrak, split video) tidak lagi dijalankan lewat shell (SEC-001). Nama kustom, password, dan nama file tidak bisa lagi merusak atau menyisipkan perintah.

### Diperbaiki

- Video yang namanya mengandung spasi atau tanda kutip kini bisa dikonversi dan di-split.
- Compress dengan password pada path yang mengandung spasi kini berhasil.
- Password zip atau arsip yang mengandung spasi atau tanda kutip kini berfungsi.

## [0.3.1] - 2026-12-01

### Keamanan

- `aria2c` untuk membaca nama file tidak lagi dijalankan lewat shell (SEC-003). Tanda kutip atau `$(...)` di dalam link tidak bisa lagi merusak atau menyisipkan perintah.

## [0.3.0] - 2026-11-30

### Ditambahkan

- Nama kustom per link (FEAT-008): beberapa baris `[nama]` dipasangkan dengan link menurut urutan. Jumlah nama harus sama dengan jumlah link, kalau tidak pesan ditolak dengan penjelasan. `[]` mempertahankan nama asli.
- Nama tanpa ekstensi otomatis diberi ekstensi file asli.
- Pesan status menampilkan nama per link.

### Diubah

- Batas tiga baris argumen di `handle_url` dihapus. Satu `[nama]` tetap berarti nama arsip (Compress) atau nama file tunggal (Regular).
- Nama per link hanya berlaku di mode Regular; di mode lain diabaikan dengan peringatan.
- Argumen tanpa tanda penutup (misalnya `[nama`) tidak lagi memotong karakter terakhir.

### Diperbaiki

- Thumbnail yt-dlp tetap terpasang pada video yang namanya diganti.

## [0.2.1] - 2026-11-30

### Diperbaiki

- Pesan error Google Drive menunjuk ke `docs/008_GDRIVE.md` setelah dokumen di `docs/` dinomori ulang.

## [0.2.0] - 2026-11-29

Batch tahan-gagal: satu link yang bermasalah tidak lagi menghentikan seluruh task. Rencana dan keputusannya ada di [plans/001_batch-resilience.md](plans/001_batch-resilience.md).

### Ditambahkan

- Link yang gagal atau tidak valid dilewati dan sisanya tetap diproses. Task dibatalkan hanya bila semua link gagal, disk penuh, atau Anda menekan Cancel.
- Laporan akhir: baris `⚠️ Failed » N link(s)` di pesan selesai, dan pesan terpisah berisi tiap link yang gagal beserta alasannya (dikirim ke dump dan chat bot).
- Baris yang bukan link, link Mega/Terabox, dan link Google Drive (selama `token.pickle` belum ada) dilewati dengan satu pemberitahuan, tidak lagi menolak seluruh pesan.
- File parsial dari link yang gagal (`.aria2`, `.part`, `.ytdl`, folder playlist setengah jadi) dibersihkan sebelum lanjut.
- Kegagalan di thread yt-dlp kini terlihat sebagai kegagalan link. Playlist yang gagal sebagian tetap mengirim file yang berhasil.
- Peringatan di laporan akhir bila nama kustom dilewati.
- Modul `colab_leecher/utility/errors.py` (`LinkError`, `TaskAbort`) dan pelacak `LinkResults`.

### Diubah

- Nama kustom hanya diterapkan bila hasil unduhan tepat satu file. Bila lebih, nama dilewati, file tetap bernama asli, dan ada peringatan di laporan akhir (BUG-003).
- Pemilih format yt-dlp memakai rantai cadangan: MP4 + M4A, lalu video + audio terbaik, lalu satu berkas gabungan.
- Pesan error Google Drive memakai petunjuk lokal ([008_GDRIVE.md](008_GDRIVE.md)), bukan teks sel Colab (BUG-004).
- Pencarian nama task mencoba link berurutan sampai ada nama, jadi link pertama yang mati tidak membuat nama task `UNKNOWN DOWNLOAD NAME`.

### Diperbaiki

- Satu link yang gagal tidak lagi membatalkan seluruh task dan menghapus file link yang sudah selesai (BUG-001).
- Link ke pesan Telegram tanpa media tidak lagi membuat bot crash dengan `TypeError` (BUG-002).
- Unduhan YouTube tidak lagi gagal dengan `Requested format is not available`.
- Nama file yang terlalu panjang pada yt-dlp kini benar-benar memicu fallback ke nama berbasis ID (sebelumnya pemeriksaannya tidak pernah cocok).
- Baris kosong di akhir pesan tidak lagi memicu `IndexError` saat membaca argumen.

### Diketahui belum selesai

- Nama kustom per link (FEAT-008): sampai itu ada, banyak link dengan satu nama kustom hanya menghasilkan peringatan.
- Download Google Drive: kode ada, token belum dibuat (uji 7.5 ditunda).

## [0.1.2] - 2026-11-25

### Dihapus

- `main.py`, launcher notebook Colab. Digantikan `run.sh`; `README.md` tidak lagi merujuknya.

## [0.1.1] - 2026-11-25

### Ditambahkan

- `colab_leecher/_version.py`: satu sumber untuk nomor versi dan metadata build (hasil `git describe`, versi Python, `pyrofork`, `yt-dlp`).
- Perintah `/version` yang menampilkan metadata tersebut.
- Baris versi pada balasan `/start` dan pada log saat bot mulai.
- `./run.sh --version` untuk melihat versi tanpa menjalankan bot.
- Dokumen daftar paket sistem Arch Linux (kini ada di `README.md`) dan `005_VERSIONING.md`.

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
