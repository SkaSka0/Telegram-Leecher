# Issues

Pelacak tunggal untuk **bug**, **fitur**, dan **perbaikan** yang sudah teridentifikasi tetapi belum dikerjakan. Gantinya `BACKLOG.md`. Urutan kerja secara umum ada di [001_PROGRESS.md](001_PROGRESS.md); rencana panjang disimpan di folder [plans/](plans/) dan ditautkan dari entri terkait.

## Cara memakai

**Prefiks ID** (nomor naik terus per prefiks, jangan dipakai ulang):

| Prefiks | Arti |
| --- | --- |
| `BUG` | Perilaku yang salah |
| `FEAT` | Fitur atau peningkatan baru |
| `CHORE` | Kebersihan repo, dokumentasi, tanpa perubahan perilaku |
| `SEC` | Keamanan dan ketahanan |
| `CFG` |	Perubahan konfigurasi aplikasi |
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

## BUG

### BUG-007 · Perintah kedua tidak membatalkan prompt perintah pertama

- Status: direncanakan (ditutup oleh FEAT-011; jangan dikerjakan terpisah)
- Prioritas: rendah
- Area: `__main__.py` (`src_request_msg`, handler perintah), `utility/task_manager.py` (`task_starter`)
- Detail: mengirim perintah kedua (misalnya `/lcupload`) sebelum membalas prompt perintah pertama (`/tupload`) meninggalkan dua prompt di chat. `BOT.Mode` dan `src_request_msg` global, sehingga hanya perintah terakhir yang berlaku, tetapi prompt lama tetap tampil dan menyesatkan. Target: perintah baru menggantikan yang lama (prompt lama dihapus, hanya mode terbaru yang berlaku).
- Rencana: simpan referensi prompt aktif di satu tempat (misalnya `MSG.src_request_msg`), lalu di `task_starter` hapus prompt sebelumnya (dibungkus try/except) sebelum mengirim yang baru. Gejala "teks lain menjalankan perintah pertama" belum terlihat dari kode; konfirmasi dengan log saat dikerjakan.
- Catatan: sejak BUG-020 prompt **mode** yang aktif hanya satu (`MSG.mode_prompt`), tetapi perintah baru belum menghapusnya. Prompt mode lama masih bisa ditekan setelah perintah lain, dan task berjalan dengan `BOT.Mode.mode` yang baru memakai sumber lama. Perbaikan BUG-007 perlu memanggil `drop_mode_prompt()` juga.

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

> `Catatan`: untuk file video yang rusak, ffmpeg kini gagal dan task dihentikan lewat `BUG-008 (uji 7.15 C)`; masalah bitrate untuk video valid yang ffprobe-nya gagal tetap terbuka.

### BUG-016 · Nama task untuk link magnet menjadi `[METADATA]<hash>`

- Status: perlu-uji
- Prioritas: rendah
- Area: `downlader/aria2.py` (`get_Aria2c_Name`)
- Detail: untuk magnet, `aria2c --dry-run` selesai sekitar 80 ms dengan pesan `Cancel BitTorrent download in dry-run context` dan baris `... not complete: [METADATA]<hash>`. `get_Aria2c_Name` memotong keluaran di `complete: `, sehingga nama di status dan ringkasan task berupa `[METADATA]<hash>`, bukan nama torrent. Diperkirakan hanya label tampilan. Konfirmasi dengan mengirim magnet dan melihat baris `Name »` di status.
- Rencana: untuk link berawalan `magnet:` lewati `--dry-run`. Pakai parameter `dn=` (lewat `urllib.parse.parse_qs`) bila ada, jika tidak `Magnet <8 karakter pertama hash>`. Uji: magnet dengan dan tanpa `dn`, lalu regresi direct link.

### BUG-017 · `get_Aria2c_Name` memblokir event loop

- Status: perlu-uji
- Prioritas: rendah
- Area: `downlader/aria2.py` (`get_Aria2c_Name`), `downlader/manager.py` (`_name_of`, `get_d_name`)
- Detail: `subprocess.run(aria2c --dry-run ...)` sinkron di dalam event loop, dan dipanggil lagi di awal `aria2_Download`. Untuk server yang cepat menjawab atau cepat gagal jedanya singkat (magnet terukur 77 ms). Untuk server yang menerima koneksi tetapi tidak menjawab, `--dry-run` kemungkinan menunggu batas waktu aria2 (bawaan 60 detik per percobaan, 5 percobaan), dan selama itu bot tidak membalas apa pun, termasuk tombol Cancel. Naikkan prioritas bila terbukti.
- Uji: jalankan server yang menahan koneksi (hentikan dengan Ctrl+C):
  `python3 -c 'import socket; s=socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); s.bind(("127.0.0.1", 8002)); s.listen(50); k=[]; [k.append(s.accept()) for _ in iter(int, 1)]'`
  lalu `/tupload` dengan `http://127.0.0.1:8002/x.bin`, Regular. Selagi status `Starting DOWNLOAD`, kirim `/version`. Bila tidak dibalas sampai aria2c menyerah, terbukti.
- Rencana: ganti `subprocess.run` dengan `asyncio.create_subprocess_exec` dan `asyncio.wait_for` (batas sekitar 15 detik), jadikan `get_Aria2c_Name` async, dan perbarui pemanggilnya. Mitigasi minimal: tambahkan `--timeout=15 --max-tries=1` pada perintah dry-run (membatasi lamanya, tidak menghilangkan pemblokiran). Bila FEAT-005 (satu permintaan `HEAD`, [plans/002_refactor-roadmap.md](plans/002_refactor-roadmap.md)) dikerjakan lebih dulu, entri ini gugur. Kerjakan bersama BUG-016.

### BUG-021 · Status macet di "Merging YTDL Video..."

- Status: perlu-uji (menunggu log yt-dlp)
- Prioritas: sedang
- Area: `downlader/manager.py` (`_wait_ytdl_merge`), `utility/helper.py` (`isYtdlComplete`), `downlader/ytdl.py`
- Detail: setelah `/ytupload` link HLS (m3u8, sekitar 1,4 GB, sekitar 9 menit), status terkadang berhenti di "Merging YTDL Video...". Log menunjukkan koneksi Pyrogram putus (`ConnectionResetError`), retry `EditMessage` timeout, lalu hook yt-dlp `finished` tanpa log lanjutan. Penyebabnya belum diketahui (gagal unduh fragmen atau kegagalan lain).
- Dugaan dari membaca kode (belum dibuktikan): `_wait_ytdl_merge` menunggu tanpa batas waktu selama masih ada berkas `.part` atau `.ytdl` di folder unduhan. Bila yt-dlp selesai tanpa mengisi `YTDL.error` tetapi meninggalkan berkas itu, loop tidak pernah berakhir.
- Langkah berikutnya: saat macet lagi, simpan log `yt-dlp:` (warning dan error diteruskan ke log sejak 8b53385) dan jalankan `find ~/.local/share/telegram-leecher/BOT_WORK/Downloads -type f` sebelum menekan Cancel.

---

## FEAT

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

### FEAT-003 · Docker (Dockerfile dan Compose) untuk menjalankan bot

- Status: direncanakan
- Prioritas: rendah
- Area: `Dockerfile`, `compose.yaml`, `.dockerignore` (semuanya baru), `utility/variables.py` dan `__init__.py` (path dan sesi lewat environment), `_version.py`, `docs/README.md`
- Detail: menggantikan rencana layanan systemd. Bot berjalan sebagai container dengan restart otomatis, konfigurasi lewat `.env`, dan data di volume. Baru dikerjakan setelah bot stabil, yaitu rilis 1.0.0 atau lebih.
- Prasyarat: rilis 1.0.0 dan FEAT-007 (`.env`).
- Rencana: [plans/003_docker.md](plans/003_docker.md)

### FEAT-004 · Token Google Drive dan uji 7.5

- Status: ide
- Prioritas: rendah
- Area: `google_auth.py` → `gdrive_token.py`, `downlader/gdrive.py`
- Detail: ditunda karena jarang dipakai dan butuh intervensi manual di browser. Langkah di [008_GDRIVE.md](008_GDRIVE.md); uji 7.5 di [002_TESTING.md](002_TESTING.md#75-google-drive-).

### FEAT-007 · Pindahkan konfigurasi dari `credentials.json` ke `.env`

- Status: direncanakan
- Prioritas: sedang
- Area: `telegram_leecher/__init__.py`, `requirements.txt`, `.gitignore`, `.env.example` (baru), `docs/README.md`
- Detail: konfigurasi dibaca dari environment (`API_ID`, `API_HASH`, `BOT_TOKEN`, `USER_ID`, `DUMP_ID`) lewat `python-dotenv`. Loader mengubah `API_ID`, `USER_ID`, `DUMP_ID` menjadi `int`, memvalidasi awalan `-100` pada `DUMP_ID`, dan gagal dengan pesan jelas bila ada nilai kosong. `credentials.json` tetap diterima sebagai cadangan selama satu rilis lalu dihapus. Manfaat: TEST-004 tidak butuh `credentials.json` palsu, dan Docker (FEAT-003) bisa memakai `env_file:`. Bukan perbaikan keamanan, karena kedua format sama-sama berkas teks yang di-gitignore.
- Catatan: `.env` ditambahkan ke `.gitignore`, `.env.example` berisi placeholder dan di-commit. `my_bot.session` tetap rahasia dan sudah di-gitignore. `_version.py` tidak boleh mengimpor apa pun dari paket, supaya `./run.sh --version` tetap jalan tanpa konfigurasi.
- Prasyarat: TEST-001 sampai TEST-003 sudah selesai. Rilis tersendiri (MINOR), jangan digabung dengan batch resilience (0.2.0).

### FEAT-011 · Antrean task

- Status: direncanakan
- Prioritas: sedang
- Area: `__main__.py` (wizard, `handle_options`, handler media), `utility/task_manager.py` (`task_starter`, `taskScheduler`), `utility/variables.py` (`Draft`, `Job`, `JobQueue`, `MediaInbox`), `utility/handler.py` (`SendLogs`, `cancelTask`)
- Detail: saat bot sibuk, perintah, link, dan media ditolak ("I am already working"). Target: semuanya diterima, wizard menulis ke draf, tombol mode membekukan draf menjadi Job, dan Job dikerjakan berurutan. Cancel hanya membatalkan job yang berjalan. Perintah: `/queue` (daftar), `/cancel` (job berjalan), `/clearqueue` (antrean saja), `/cancelall` (antrean dan job berjalan), plus tombol Batal per job. Callback Cancel membawa id job (`cancel:<id>`) supaya tombol dari pesan status lama tidak membatalkan job yang salah.
- Prasyarat: Tahap 1 di 001_PROGRESS.md (#2, #3, #5, #6). Menutup BUG-007.
- Rencana: [plans/004_queue.md](plans/004_queue.md)

### FEAT-013 · Impersonate browser untuk yt-dlp

- Status: ide
- Prioritas: rendah
- Area: `downlader/ytdl.py` (`YouTubeDL`, `get_YT_Name`), `utility/helper.py` (`headerArg`), `__main__.py` (`handle_url`), `utility/variables.py` (`BOT.Options`), `requirements.txt`
- Detail: sebagian situs menolak klien berdasarkan sidik jari TLS/HTTP2 (403 atau halaman tantangan) walaupun `referer:` dan `origin:` sudah benar. yt-dlp bisa meniru browser lewat opsi `impersonate`, tetapi butuh `curl_cffi`, yang tidak ada di `yt-dlp[default]`. Tidak diaktifkan permanen: YouTube dan kebanyakan situs tidak membutuhkannya, dan itu menambah dependensi biner pada semua unduhan. Dikerjakan hanya bila ada situs nyata yang terbukti butuh.
- Bukti sebelum dikerjakan: `.venv/bin/yt-dlp --impersonate chrome --simulate URL` berhasil sedangkan tanpa opsi itu gagal.
- Rencana: baris argumen opsional `impersonate: chrome` di bawah link, divalidasi di `handle_url` dengan `ImpersonateTarget.from_str`. Satu fungsi `_base_opts()` di `ytdl.py` memuat `http_headers` dan `impersonate`, dipakai oleh `YouTubeDL()` dan `get_YT_Name`. Ganti `requirements.txt` ke `yt-dlp[default,curl-cffi]` dan ikutkan di Docker bila sudah ada. Uji target tidak tersedia (pustaka belum terpasang) agar gagal sebagai kegagalan link, bukan menggantung. Catatan: ffmpeg sebagai downloader eksternal memakai klien HTTP sendiri, jadi efeknya pada sebagian HLS perlu dibuktikan.
- Prasyarat: FEAT-012.

### FEAT-014 · Nilai bawaan `referer` dan `origin` di `/settings`

- Status: direncanakan
- Prioritas: rendah
- Area: `__main__.py` (`/settings`, `handle_url`, handler balasan), `utility/variables.py` (`BOT.Setting`, `BOT.State`), `utility/helper.py` (`send_settings`), `utility/task_manager.py` (ringkasan task)
- Detail: header bawaan untuk yt-dlp yang melengkapi baris `referer:`/`origin:` per task (FEAT-012).
- Keputusan (20 Desember 2026):
  - Nilai bawaan disimpan di `BOT.Setting` dan bisa ditimpa baris `referer:`/`origin:` per task; `-` menonaktifkannya untuk satu task.
  - Nilai tampil di teks settings, dihapus lewat tombol Clear atau balas `-`, dan header yang aktif tampil di ringkasan task.
  - Tidak disimpan ke berkas.
  - Commit pertama: refactor `BOT.State.awaiting`, menggantikan boolean `prefix`/`suffix`.
- Prasyarat: FEAT-012.

---

## CHORE

### CHORE-002 · Ganti `google_auth.py` dengan `gdrive_token.py`

- Status: ide
- Prioritas: rendah
- Detail: dikerjakan bersama FEAT-004. Langkah di [008_GDRIVE.md](008_GDRIVE.md).

### CHORE-010 · Kumpulkan angka dan batas tetap di satu tempat

- Status: direncanakan
- Prioritas: rendah
- Area: `utility/variables.py` atau modul baru `utility/constants.py` (keputusan terbuka), `task_manager.py`, `handler.py`, `helper.py`, `aria2.py`, `gdrive.py`, `ytdl.py`, `__main__.py`
- Detail: `4096` (batas pesan Telegram, beberapa tempat), `60` (panjang nama file), `sleep(15)` (hapus pesan otomatis), `270` detik, `-x16`, `--max-tries=3` (aria2), `70 * 1024 * 1024` dan `pageSize=200` (Drive), format yt-dlp dan `4` fragmen konkuren, `bar_length = 12`. Parameter yang sering diutak-atik saat uji (seperti `SPLIT_SIZE_MB`) lebih aman bila berkumpul.
- Keputusan terbuka: tetap di `variables.py` atau modul `constants.py` terpisah (memisahkan konstanta dari state). Perlu dicatat: modul baru tidak menyelesaikan kendala TEST-004, karena semua modul di bawah `telegram_leecher` tetap memicu `__init__.py` yang membaca `credentials.json`.
- Catatan: path berbasis environment (`DATA_DIR`, `MIRROR_DIR`) dan kredensial **tidak** termasuk, karena ditangani rencana Docker dan FEAT-007.
- Rencana: uji 16 Desember 2026 menunjukkan perbedaannya disengaja: `.001` dan `.z01` di atas `SPLIT_SIZE_MB` dibungkus zip split lewat `archive()` dan isinya identik setelah diekstrak, sedangkan potongan mentah `x.001.001` justru membingungkan. Tinggal satu definisi per daftar (arsip yang bisa diekstrak, arsip yang dipecah mentah, video bawaan) di `helper.py` dengan komentar alasan. `videoExtFix` tampaknya tak terjangkau (hanya dipanggil bila `not stream_upload`, padahal cabang video butuh `stream_upload`); hapus di commit terpisah bila terbukti.

### CHORE-011 · Satukan daftar ekstensi arsip, video, dan tipe file

- Status: perlu-uji
- Prioritas: rendah
- Area: `utility/converters.py` (`sizeChecker`, `videoConverter`), `utility/handler.py` (`Unzip_Handler`), `utility/helper.py` (`fileType`, `videoExtFix`)
- Detail: ekstensi arsip didefinisikan dua kali dan berbeda: `sizeChecker` memakai `.zip .rar .7z .tar .gz`, `Unzip_Handler` menambah `.001` dan `.z01`. Mungkin disengaja (bagian split tidak perlu dipecah lagi), tetapi belum didokumentasikan, dan `.001` atau `.z01` di atas batas ukuran akan masuk jalur `archive`. `[".mkv", ".mp4"]` juga diulang di dua fungsi.
- Rencana: tentukan dulu apakah perbedaannya disengaja (uji file `.001` di atas `SPLIT_SIZE_MB`), lalu satu definisi dengan komentar alasan.

---

## SEC

_(Tidak ada entri terbuka.)_

## Selesai

_(Format: `ID · judul · hash commit(opsional)`)_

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
- BUG-008 · Kegagalan zip/7z/unrar/tar/ffmpeg dilaporkan sebagai task selesai · 4f5becc, 4621aab (rilis 0.3.3)
- CHORE-003 · Perbarui `README.md` utama ke cara pakai lokal · 8757b35
- FEAT-009 · Terima media yang dikirim langsung ke bot · 0177962 (rilis 0.4.0)
- BUG-011 · Status unduhan HLS (m3u8) menampilkan Total Size N/A, persen 0%, dan speed tanpa `/s` · 70322fe (rilis 0.4.1)
- FEAT-010 · Link HLS (.m3u8) diunduh dengan yt-dlp di /tupload dan /lcupload · 3193bc6
- BUG-015 · Cancel tidak menghentikan task saat aria2c tidak mengeluarkan output (magnet tanpa peer) · 4dfde54
- CHORE-007 · Pindahkan global modul ke state bersama dan hapus `global` tak terpakai · 94ee305 (Drive belum teruji, ikut paket Drive: 7.5)
- CHORE-008 · Metode `reset()` untuk state per task · 16631b5
- BUG-014 · State `YTDL` tidak di-reset antar task · 6c7f082
- BUG-013 · `TaskError` diisi tetapi tidak pernah dibaca
- CHORE-009 · Konstanta `TaskMode` dan `TaskType` untuk nama mode dan tipe task · 6be8be4 (rilis 0.6.0)
- CHORE-004 · Hapus sisa teks Colab di bot · 39c0418 (rilis 0.6.0)
- CHORE-012 · Badge versi di README dinamis dari tag GitHub · 819bbc5
- BUG-018 · Bagian split `/lcupload` tersimpan di `~/Downloads/Leeched_Files`, bukan `~/Downloads/Leecher` · 1cc5a2c (rilis 0.6.0)
- SEC-002 · `/drupload` menerima path absolut apa pun · 353371a
- BUG-019 · `Disk Free` di status kini dibaca dari folder home. c4ff48e
- FEAT-012 · Argumen `referer:` dan `origin:` untuk unduhan yt-dlp · a478e0a (rilis 0.6.0)
- BUG-020 · Kirim link dua kali sebelum memilih mode membuat dua task berjalan bersamaan · bd36aee (rilis 0.6.1; uji 7.24)
- CHORE-011 · Satukan daftar ekstensi arsip dan video, hapus `videoExtFix` · 6b99373, fb5faa5
