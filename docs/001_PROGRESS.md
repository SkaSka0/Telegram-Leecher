# Progress

Terakhir diperbarui: 5 Desember 2026
Branch kerja: `lokal`

## Status

| Area | Status |
|---|---|
| Setup (kredensial, paket, venv, dependency) | ✅ Selesai |
| Patch kode 4.1 sampai 4.17 | ✅ Selesai ([007_PATCHES.md](007_PATCHES.md)) |
| Bot berjalan lokal, filter owner terbukti menolak akun lain | ✅ Selesai |
| Token Google Drive | ⏸ Ditunda ([008_GDRIVE.md](008_GDRIVE.md)) |
| Batch tahan-gagal, rilis 0.2.0 | ✅ Selesai ([plans/001_batch-resilience.md](plans/001_batch-resilience.md)) |
| Nama kustom per link, rilis 0.3.0 | ✅ Selesai ([004_ISSUES.md](004_ISSUES.md)) |
| Docker (FEAT-003), setelah rilis 1.0.0 | ⬜ Direncanakan ([plans/003_docker.md](plans/003_docker.md)) |
| Keamanan: tanpa `shell=True` (SEC-003, SEC-001), rilis 0.3.1 dan 0.3.2 | ✅ Selesai ([004_ISSUES.md](004_ISSUES.md)) |
| Exit code alat eksternal (BUG-008), rilis 0.3.3 | ✅ Selesai ([004_ISSUES.md](004_ISSUES.md)) |
| Media yang dikirim langsung ke bot (FEAT-009), rilis 0.4.0 | ✅ Selesai ([004_ISSUES.md](004_ISSUES.md)) |
| Status unduhan HLS (BUG-011), rilis 0.4.1 | ✅ Selesai ([004_ISSUES.md](004_ISSUES.md)) |

## Hasil uji fitur

| Uji | Isi | Hasil |
|---|---|---|
| 7.1 | Direct link, termasuk kegagalan yang dibatalkan dengan pesan jelas | ✅ Lolos |
| 7.2 | Compress, Extract, UnDoubleZip | ✅ Lolos |
| 7.3 | YouTube (`/ytupload` dan `/tupload`) | ✅ Lolos |
| 7.4 | Link pesan Telegram (termasuk nama untuk foto) | ✅ Lolos |
| 7.5 | Google Drive | ⏸ Ditunda |
| 7.6 | Konversi video (Convert dan Don't Convert) | ✅ Lolos |
| 7.7 | Split video dan split file biasa | ✅ Lolos |
| 7.8 | `/lcupload` | ✅ Lolos |
| 7.9 | `/drupload` | ✅ Lolos |
| 7.10 | Tombol Cancel | ✅ Lolos |
| 7.11 | Batch: Regular, Compress, `/lcupload`, kegagalan (baseline BUG-001), 100 link | ✅ Lolos |
| 7.12 | Regresi batch-resilience (20 skenario, termasuk Cancel) | ✅ Lolos |
| 7.13 | Nama kustom per link (11 skenario) | ✅ Lolos |
| 7.14 | Tanpa shell di `converters.py` (8 skenario) | ✅ Lolos |
| 7.15 | Kegagalan alat eksternal: password salah, ffmpeg gagal, alat tidak ada, Cancel saat zip (7 skenario) | ✅ Lolos |
| 7.17 | Status unduhan HLS: ukuran perkiraan, persen, unit speed (4 skenario) | ✅ Lolos |

Prosedur lengkap tiap uji ada di [002_TESTING.md](002_TESTING.md).

## Langkah berikutnya

1. ✅ Uji **7.8** sampai **7.12** selesai (27 sampai 29 November 2026).
2. ✅ Batch resilience selesai dan dirilis sebagai **0.2.0** (29 November 2026).
3. ✅ **FEAT-008**: nama kustom per link selesai dan dirilis sebagai **0.3.0** (30 November 2026).
4. ✅ **SEC-003** dan **SEC-001**: tanpa `shell=True`, dirilis sebagai **0.3.1** dan **0.3.2** (1 Desember 2026).
5. ✅ **BUG-008**: exit code alat eksternal diperiksa, dirilis sebagai **0.3.3** (3 Desember 2026).
6. ✅ Rapikan sisa: perbarui README.md utama ke cara pakai lokal dan tautkan folder docs/ (CHORE-003). (3 Desember 2026).
7. ✅ **BUG-011**: status unduhan HLS diperbaiki, dirilis sebagai **0.4.1** (5 Desember 2026).
8. Pilih pekerjaan dari [004_ISSUES.md](004_ISSUES.md).
9. Opsional: [008_GDRIVE.md](008_GDRIVE.md). Docker (FEAT-003) menunggu rilis 1.0.0 dan FEAT-007.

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
