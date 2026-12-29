# Progress

Terakhir diperbarui: 29 Desember 2026
Branch kerja: `lokal`

## Status

Berkas ini menyimpan **apa yang sudah dan belum dikerjakan, beserta urutannya**. Rincian tiap entri ada di [004_ISSUES.md](004_ISSUES.md); alasan refactor ada di [plans/002_refactor-roadmap.md](plans/002_refactor-roadmap.md). Tandai ✅ hanya setelah perbaikannya ter-commit di kode, bukan saat baru dibahas atau direncanakan.

### Selesai

| Area | Status |
| --- | --- |
| Setup (kredensial, paket, venv, dependency) | ✅ Selesai |
| Patch kode 4.1 sampai 4.17 | ✅ Selesai ([007_PATCHES.md](007_PATCHES.md)) |
| Bot berjalan lokal, filter owner terbukti menolak akun lain | ✅ Selesai |
| Batch tahan-gagal, rilis 0.2.0 | ✅ Selesai ([plans/001_batch-resilience.md](plans/001_batch-resilience.md)) |
| Nama kustom per link, rilis 0.3.0 | ✅ Selesai |
| Keamanan: tanpa `shell=True` (SEC-003, SEC-001), rilis 0.3.1 dan 0.3.2 | ✅ Selesai |
| Exit code alat eksternal (BUG-008), rilis 0.3.3 | ✅ Selesai |
| README.md utama ke cara pakai lokal (CHORE-003) | ✅ Selesai |
| Media yang dikirim langsung ke bot (FEAT-009), rilis 0.4.0 | ✅ Selesai |
| Status unduhan HLS (BUG-011), rilis 0.4.1 | ✅ Selesai |
| Link HLS (.m3u8) diunduh dengan yt-dlp (FEAT-010), rilis 0.5.0 | ✅ Selesai |
| Peringatan torrent Colab dihapus (BUG-012) dan Cancel saat aria2c diam (BUG-015), rilis 0.5.0 | ✅ Selesai |
| Global modul ke state bersama, `global` tak terpakai dihapus (CHORE-007), rilis 0.5.1 | ✅ Selesai |
| Metode `reset()` per task (CHORE-008, BUG-014) dan `TaskError` diganti `TaskAbort` (BUG-013), rilis 0.5.2 | ✅ Selesai |
| `/drupload` dibatasi ke folder home (SEC-002) dan `Disk Free` dari folder home (BUG-019) | ✅ Selesai |
| Header `referer` dan `origin` untuk unduhan yt-dlp (FEAT-012), rilis 0.6.0 | ✅ Selesai |
| Hanya satu prompt mode yang aktif, tidak bisa lagi memulai dua task sekaligus (BUG-020), rilis 0.6.1 | ✅ Selesai |
| Daftar ekstensi arsip dan video disatukan, `videoExtFix` dihapus (CHORE-011) | ✅ Selesai |
| Fragmen yt-dlp yang gagal tidak lagi dilewati diam-diam, dan status tidak macet di "Merging YTDL Video..." (BUG-021) | ✅ Selesai |

### Dikerjakan (urut dari yang pertama)

Kerjakan dari atas ke bawah, satu entri per langkah, dan uji sebelum lanjut. Versi dinaikkan sekali per rilis ([005_VERSIONING.md](005_VERSIONING.md)).

**Tahap 1: pembersihan `variables.py`**

| # | Entri | Isi | Status | Catatan |
| --- | --- | --- | --- | --- |
| 1 | BUG-012 | `Messages.caution_msg` tidak di-reset antar task | ✅ selesai | Ditutup tanpa perbaikan reset: teks peringatan torrent Colab dihapus, jadi `caution_msg` tidak lagi diubah. Dirilis di 0.5.0 |
| 2 | CHORE-007 | Global modul ke state bersama, hapus `global` tak terpakai | ✅ selesai | 7 Desember 2026, 94ee305. `src_request_msg` sengaja dibiarkan (milik FEAT-011). Jalur Drive baru terverifikasi lewat kompilasi dan pylint; uji 7.5 menunggu paket Drive |
| 3 | CHORE-008 | Metode `reset()` per task | ✅ selesai | Menutup BUG-014 |
| 4 | BUG-007 | Perintah kedua tidak membatalkan prompt pertama | ⏭ dilewati | Ditutup oleh FEAT-011 (Tahap 1B) |
| 5 | BUG-013 | `TaskError` tidak pernah dibaca | ✅ selesai | 10 Desember 2026, 5e1750f. Diganti `TaskAbort` lewat pembungkus `taskScheduler()` di atas `_run_task()`; kelas `TaskError` dihapus. Uji 7.20 |
| 6 | CHORE-009 | Konstanta nama mode dan tipe task | ✅ selesai | 10 Desember 2026, 6be8be4. `StrEnum` `TaskMode` dan `TaskType` di `variables.py`; nilai string tetap sama. Entri di `[Belum dirilis]`, versi belum dinaikkan |
| 7 | CHORE-011 | Satukan daftar ekstensi arsip dan video | ✅ selesai | 23 Desember 2026, 6b99373 dan fb5faa5. `RAW_SPLIT_EXTS`, `EXTRACTABLE_EXTS`, dan `NATIVE_VIDEO_EXTS` di `helper.py`; `videoExtFix` dihapus. Uji 7.25 |
| 8 | CHORE-010 | Angka dan batas tetap di satu tempat | ✅ selesai | 23 Desember 2026, 51df98c dan d2844ea. `utility/constants.py`; angka dengan satu pemakai tetap di modulnya. Uji 7.26 |

**Tahap 1B: antrean task** (prasyarat #2, #3, #5, dan #6 sudah selesai; sengaja tanpa nomor `#` agar rujukan di dokumen lain tidak bergeser)

| # | Entri | Isi | Status | Catatan |
|---|---|---|---|---|
| 1B | FEAT-011 | Antrean task: Draft, Job, runner, `/queue`, `/cancel`, `/cancelall`, `/clearqueue` | ⬜ direncanakan | Rilis MINOR berikutnya (0.x.0); uji 7.19 ([plans/004_queue.md](plans/004_queue.md)). Menutup BUG-007, jadi #4 dilewati. Harus sebelum #16 (CHORE-005) dan sebelum rilis 1.0.0 |

**Tahap 2: verifikasi bug yang belum pasti dan perapian**

| # | Entri | Isi | Status | Catatan |
|---|---|---|---|---|
| 9 | BUG-009 | `unrar` butuh garis miring di akhir folder tujuan | ⬜ perlu-uji | Buat fixture `.rar` dulu |
| 10 | BUG-010 | `splitVideo` tidak membelah bila `ffprobe` gagal | ⬜ perlu-uji | Video rusak sudah tertangani BUG-008 |
| 11 | BUG-016 | Nama task magnet menjadi `[METADATA]<hash>` | ⬜ perlu-uji | Konfirmasi di bot dulu; perbaikan kecil di `get_Aria2c_Name` |
| 12 | BUG-017 | `get_Aria2c_Name` memblokir event loop | ⬜ perlu-uji | Buktikan dengan server yang menahan koneksi; gugur bila FEAT-005 (#17) dikerjakan lebih dulu |
| - | BUG-021 | Macet di "Merging YTDL Video..." | ✅ selesai | 29 Desember 2026, 09843a3. Penyebab: koneksi putus, fragmen dilewati yt-dlp. Uji 7.27 |
| 13 | CHORE-004 | Sisa teks Colab di bot | ✅ selesai | 11 Desember 2026, 39c0418. Teks `caution_msg` sengaja dipertahankan (bukan teks Colab). `colab_bot` diganti `tg_bot` di commit terpisah. Entri di `[Belum dirilis]` |
| 14 | CHORE-012 | Badge versi di README basi dan melanggar aturan 005 | ✅ selesai | Lihat catatan di bawah |

**Tahap 3: struktur dan keandalan**

| # | Entri | Isi | Status | Catatan |
|---|---|---|---|---|
| 15 | CHORE-006 | Ganti sisa `print()` dengan `logging` | ⬜ ide | Kecil; sebelum memecah fungsi agar diff bersih. Sisa `system(aria2c ...)` di `task_manager.py` dirapikan bersamaan |
| 16 | CHORE-005 | Pecah `Leech()`, `_run_task()`, `YouTubeDL()` | ⬜ ide | Setelah #3. `taskScheduler()` kini hanya pembungkus `TaskAbort`; yang dipecah isinya, `_run_task()`. Satu fungsi per commit; regresi Regular, Compress, Extract, Split |
| 17 | FEAT-005 | Satu permintaan `HEAD` pengganti dua kali `aria2c` | ⬜ ide | Harus menangani `Content-Disposition`, redirect, dan server yang menolak `HEAD` |
| 18 | TEST-004 | Uji unit fungsi murni | ⬜ ide | Butuh `credentials.json` palsu sebagai fixture |
| 19 | FEAT-006 | Retry untuk downloader Drive dan Telegram | ⬜ ide | Setelah batch resilience (sudah) |

**Tahap 4: rilis 1.0.0, lalu distribusi**

| # | Entri | Isi | Status | Catatan |
|---|---|---|---|---|
| 20 | Rilis 1.0.0 | Semua uji lolos, rencana batch selesai | ⬜ | Keputusan terbuka: apakah uji 7.5 (Drive) menghalangi 1.0.0 |
| 21 | FEAT-007 | Konfigurasi lewat `.env` | ⬜ direncanakan | Rilis MINOR tersendiri; prasyarat Docker |
| 22 | FEAT-003 | Docker ([plans/003_docker.md](plans/003_docker.md)) | ⬜ direncanakan | Rilis 1.1.0; uji 7.16 |

**Ditunda atau belum dijadwalkan**

| Entri | Isi | Status | Catatan |
|---|---|---|---|
| Paket Google Drive: FEAT-004, CHORE-002, BUG-006, uji 7.5 | Token Drive, ganti `google_auth.py`, saring shortcut Docs/Sheets | ⏸ ditunda ([008_GDRIVE.md](008_GDRIVE.md)) | Kerjakan sepaket bila butuh Drive. Ikut diverifikasi: patch `gDownloadFile` (hapus file lama sebelum menulis, **dipatch, belum diuji**) dan skenario token dicabut, format lama, berkas hilang di `build_service` |
| FEAT-001 | Nama file YouTube berupa judul | ide | |
| FEAT-002 | `/setname`, `/zipaswd`, `/unzipaswd` bertahan antar link | ide | |
| FEAT-013 | Impersonate browser untuk yt-dlp | ide | Hanya bila ada situs nyata yang butuh; prasyarat FEAT-012 |
| FEAT-014 | Nilai bawaan `referer`/`origin` di `/settings` | direncanakan | Keputusan 20 Desember 2026; urutan kerja belum ditentukan |
| Multi-task | Dukungan lebih dari satu task | tidak dikerjakan | Buka lagi hanya bila ada kebutuhan nyata |
| Format caption video | Caption tetap dari JSON eksternal | ide | Belum ada entri; buat FEAT baru bila dikerjakan |

## Log keputusan

| Keputusan | Alasan |
|---|---|
| Mega dihapus | Limit Mega ketat dan `megatools` tidak tersedia |
| Terabox dihapus | Bergantung API pihak ketiga yang sering error |
| `/gdupload` dihapus | Butuh Google Drive ter-mount di `/content/drive`, tidak ada di luar Colab |
| Download Google Drive: kode dipertahankan, token ditunda | Jarang dipakai dan pembuatan token butuh intervensi manual |
| Konfigurasi aria2 pribadi dinonaktifkan di sistem (file `aria2.conf` diganti nama jadi `.bak`), kode bot tidak diubah | Berisi `daemon=true` (sisa percobaan RPC dengan UI web), membuat `aria2c` langsung ke background |
| `thinkbroadband.com` tidak dipakai sebagai link uji | Diblokir dari jaringan ini (aria2c exit code 22) |
| Kegagalan aria2c membatalkan seluruh task (patch 4.14) | Lebih baik dari melaporkan "selesai" dengan 0 file. **Sudah diubah** menjadi per-link di 0.2.0 |
| `/drupload` mode Regular tidak mengonversi video (patch 4.7) | Melindungi file asli di folder pengguna |
| Shell fish, pesan commit berbahasa Inggris, satu commit per langkah | Preferensi kerja |
| `main.py` (launcher Colab) dihapus | Digantikan `run.sh`; tidak ada kode yang mengimpornya |
| Satu link yang gagal dilewati, task dibatalkan hanya bila semua gagal, disk penuh, atau Cancel (0.2.0) | Menggantikan perilaku patch 4.14 yang membatalkan seluruh task dan menghapus file link yang sudah selesai |
| Token Google Drive yang belum ada dianggap kegagalan per link | Hanya link Drive yang terdampak; link lain tetap diproses |
| Nama kustom hanya diterapkan bila hasil unduhan satu file; nama per link ditunda ke FEAT-008 | Mencegah file saling menimpa tanpa memperbesar rilis 0.2.0 |
| Satu `[nama]` tetap satu slot (nama arsip atau nama file tunggal); dua atau lebih berarti per link dan harus sama dengan jumlah link | Menjaga cara pakai lama di Compress, karena mode belum diketahui saat pesan diparse |
| Nama per link hanya di Regular, dipasangkan menurut posisi di pesan | Mengganti nama arsip multipart merusak Extract, dan nama tidak boleh bergeser saat satu link gagal |
| Nama yang bentrok dengan file yang ada dilewati dengan peringatan | `os.rename` menimpa file tanpa pemberitahuan di Linux |
| `converters.py` memakai helper `_spawn`; bila alat tidak bisa dijalankan, hasilnya None dan alur lama berlanjut | SEC-001 tidak boleh mengubah perilaku; pemeriksaan exit code dikerjakan terpisah (BUG-008) |
| Docker menggantikan layanan systemd, dikerjakan setelah rilis 1.0.0 (3 Desember 2026) | Berkas Docker bergantung pada paket sistem, path, dan konfigurasi yang masih bisa berubah sebelum bot stabil |
| Kegagalan alat eksternal di `converters.py` memakai `TaskAbort`, ditangkap di `taskScheduler` | Kegagalan ini berskala task (hasil pemrosesan tidak ada), bukan per link |
| Exit code 1 pada 7z dan unrar dianggap sukses | Artinya peringatan non-fatal, bukan kegagalan |
| `Unzip_Handler` meneruskan `TaskAbort` (`except TaskAbort: raise`) | `except Exception` di situ menelan `TaskAbort`, dan task meng-upload file 0 byte sambil melapor selesai (ditemukan uji 7.15 A) |
| Baris perintah alat eksternal tidak dicatat ke log | Perintah 7z memuat password (`-p...`) |
| Total Size HLS memakai `total_bytes_estimate` dengan awalan `~`, lalu jumlah fragmen bila tidak ada estimasi | Stream HLS tidak punya ukuran pasti; lebih baik menampilkan perkiraan daripada `N/A` |
| Riwayat commit dihapus dari berkas ini, dilihat lewat `git log --oneline` | Daftarnya terus memanjang dan sudah ada di git (5 Desember 2026) |
| Satu berkas progress: `docs/001_PROGRESS.md`; `PROGRESS.md` di root dihapus | Dua berkas bernama sama membingungkan. Daftar centang dan urutan dipindah ke bagian Status (5 Desember 2026) |
| Pembersihan `variables.py` dikerjakan sebelum entri lain | Merapikan state bersama dulu mencegah refactor besar (CHORE-005) ditulis ulang di atas pola lama. |
| Paket Drive dikerjakan sekaligus dan ditunda | BUG-006 dan patch `gDownloadFile` baru bisa diuji saat token ada |
| Teks peringatan torrent Colab dihapus; BUG-012 ditutup tanpa perbaikan reset (5 Desember 2026) | Peringatan tidak berlaku di versi lokal. Tanpa penimpaan `caution_msg`, tidak ada yang perlu di-reset |
| Rilis 0.5.1 dibatalkan, BUG-012 dan BUG-015 menunggu rilis berikutnya | Versi dinaikkan sekali per rilis; patch yang direncanakan tidak jadi diberikan |
| Cancel yang macet pada magnet disebabkan `readline()` sinkron di `aria2_Download`, bukan `--dry-run` | `aria2c --dry-run` pada magnet selesai sekitar 77 ms (diukur 5 Desember 2026) |
| Antrean task (FEAT-011): wizard menulis ke Draft, tombol mode membekukannya jadi Job, Cancel hanya job aktif, antrean di memori (6 Desember 2026) | State wizard dan task sama-sama global, jadi perintah kedua akan merusak task yang berjalan. Draft dan Job memisahkannya tanpa mengubah mesin unduh dan upload |
| FEAT-011 dikerjakan setelah Tahap 1 dan sebelum CHORE-005; BUG-007 ditutup olehnya (6 Desember 2026) | Draft tunggal menyelesaikan BUG-007, dan memecah `taskScheduler` lebih dulu berarti menyentuhnya dua kali |
| `src_request_msg` dibiarkan sebagai `global` saat CHORE-007 (7 Desember 2026) | Itu satu-satunya global modul yang benar-benar di-assign handler, dan penggantinya adalah bagian BUG-007 dan FEAT-011; menggantinya dua kali berarti menyentuh handler yang sama dua kali |
| Waktu mulai unduhan Telegram memakai `BotTimes.task_start`, header status Drive memakai `Messages.status_head` (7 Desember 2026) | Downloader lain (aria2, uploader) sudah memakai state bersama itu, jadi tidak ada lagi global modul yang diisi di satu fungsi dan dibaca di fungsi lain |
| Perintah pembatalan antrean (9 Desember 2026): tombol Cancel dan `/cancel` hanya task berjalan, `/clearqueue` tetap ada (antrean saja), `/cancelall` membuang antrean lalu membatalkan task berjalan, `/queue` menampilkan daftar; dikerjakan di langkah 6 FEAT-011 | Sebelum langkah 5 belum ada antrean yang dibedakan dari task berjalan, jadi perintah ini tidak punya arti lebih awal. Callback `cancel:<id>` mencegah tombol basi membatalkan job yang salah |
| `taskScheduler()` menjadi pembungkus tipis yang menangkap `TaskAbort`, isinya pindah ke `_run_task()` (10 Desember 2026) | Pemeriksaan path `/drupload` ada sebelum `try/except` lama, jadi `raise TaskAbort` di sana tidak tertangkap. Pembungkus membuat `TaskAbort` dari mana pun di dalam task sampai ke `cancelTask`, dengan diff paling kecil dan pemanggil (`handle_options`) tidak berubah |
| Nama mode dan tipe task memakai `StrEnum` (`TaskMode`, `TaskType`), nilainya sama dengan string lama (10 Desember 2026) | `StrEnum` adalah subclass `str`, jadi perbandingan dengan string, `.capitalize()`, `.upper()`, dan `callback_data` tetap bekerja tanpa mengubah laporan seperti `#LOCAL-MIRROR_COMPLETE`. String `"zip"` pada `multipartArchive` dan `extract` sengaja tidak diganti karena itu jenis arsip, bukan tipe task |
| Teks `caution_msg` dipertahankan saat CHORE-004 (11 Desember 2026) | Isinya bukan teks Colab dan dipakai sebagai pengingat di bawah status task. Hanya label `Colab Usage` yang diganti `System Usage` |
| Tombol Channel, Group, Git Repo, dan Instructions milik proyek asli dihapus; `/start` memakai satu tombol ke repositori fork (11 Desember 2026) | Semuanya menunjuk ke proyek Colab asli. Kredit tetap ada di README, `/version`, dan baris hak cipta berkas |
| Objek klien `colab_bot` diganti `tg_bot` (11 Desember 2026) | Nama lama sisa versi Colab, dan `tg_bot` tidak membingungkan dengan kelas `BOT`. Folder paket sudah `telegram_leecher` |
| `/drupload` hanya menerima path di dalam folder home; `..` dan symlink di-resolve, dan pemeriksaan diulang saat task mulai (17 Desember 2026) | Path absolut apa pun dulu diterima, jadi akun owner bisa mengunggah file dari mana saja di disk. Folder home cukup untuk pemakaian harian, dan tilde tidak diterima karena bot hanya menerima path absolut |
| `Disk Free` dibaca dari folder home lewat `Paths.HOME_DIR` (17 Desember 2026) | `BOT_WORK` ada di bawah home. Pada `/home` terpisah, `/` menampilkan ruang yang salah |
| Rilis 0.6.0 dipakai untuk FEAT-012 (referer dan origin); rencana antrean (FEAT-011) menyebut rilisnya sebagai `0.x.0`, nomornya ditentukan saat rilis (19 Desember 2026) | Antrean belum dikerjakan dan FEAT-012 sudah teruji lebih dulu. Versi dinaikkan sekali per rilis dan nomor mengikuti urutan rilis, bukan urutan rencana |
| BUG-020 diperbaiki tanpa menunggu FEAT-011: prompt terbaru menggantikan yang lama, dan slot task diklaim (`claim_prompt`) sebelum `await` pertama (21 Desember 2026) | Dua prompt yang sama-sama hidup menjalankan dua task di atas state global yang sama. Tanpa `await` di antara pemeriksaan dan klaim, dua ketukan cepat tidak bisa sama-sama lolos |
| `.001` dan `.z01` sengaja tidak masuk `RAW_SPLIT_EXTS` (23 Desember 2026) | Volume yang melebihi batas split dibungkus zip split dan isinya tetap identik (uji 16 Desember), sedangkan potongan mentah `x.001.001` membingungkan |
| Konstanta dipisah ke `utility/constants.py` hanya bila dipakai lintas modul atau diubah saat uji (23 Desember 2026) | `variables.py` tetap untuk state; angka dengan satu pemakai lebih mudah dibaca di tempatnya |
| `skip_unavailable_fragments` dimatikan dan `fragment_retries` dinaikkan (29 Desember 2026) | API Python yt-dlp melewati fragmen yang gagal secara bawaan dan tetap melapor sukses, jadi video berlubang terunggah tanpa peringatan. Lebih baik link gagal dengan alasan jelas |
| `_wait_ytdl_merge` diganti pengecekan sekali jalan (29 Desember 2026) | yt-dlp sudah selesai saat `YTDL_Status` kembali, jadi menunggu file sementara hilang tidak ada gunanya dan bisa menggantung selamanya. Sisa file berarti unduhan tidak lengkap |
| Log yt-dlp diteruskan ke `logging`, hook progres tidak mencetak `info_dict` (29 Desember 2026) | Kegagalan fragmen tidak meninggalkan jejak di terminal, dan `info_dict` memuat cookie serta header |
