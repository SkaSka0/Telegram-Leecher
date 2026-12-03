# Progress

Terakhir diperbarui: 3 Desember 2026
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

Prosedur lengkap tiap uji ada di [002_TESTING.md](002_TESTING.md).

## Langkah berikutnya

1. ✅ Uji **7.8** sampai **7.12** selesai (27 sampai 29 November 2026).
2. ✅ Batch resilience selesai dan dirilis sebagai **0.2.0** (29 November 2026).
3. ✅ **FEAT-008**: nama kustom per link selesai dan dirilis sebagai **0.3.0** (30 November 2026).
4. ✅ **SEC-003** dan **SEC-001**: tanpa `shell=True`, dirilis sebagai **0.3.1** dan **0.3.2** (1 Desember 2026).
5. ✅ **BUG-008**: exit code alat eksternal diperiksa, dirilis sebagai **0.3.3** (3 Desember 2026).
6. ✅ Rapikan sisa: perbarui README.md utama ke cara pakai lokal dan tautkan folder docs/ (CHORE-003). (3 Desember 2026).
7. Pilih pekerjaan dari [004_ISSUES.md](004_ISSUES.md).
8. Opsional: [008_GDRIVE.md](008_GDRIVE.md). Docker (FEAT-003) menunggu rilis 1.0.0 dan FEAT-007.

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

## Riwayat commit (urutan)

1. `build(deps): adjust requirements for local environment`
2. `chore: ignore local secrets and virtualenv`
3. `chore: ignore user-set thumbnail`
4. `refactor(init): load credentials.json relative to the repo`
5. `refactor(paths): replace Colab paths with local ones`
6. `fix(security): restrict all bot handlers to the owner`
7. `refactor: remove /gdupload command`
8. `fix(helper): detect any existing absolute path in isLink`
9. `fix(converters): drop GPUtil in favor of an nvidia-smi check`
10. `fix(handler): never convert or delete source files in dir-leech`
11. `fix(task): use Jakarta timezone and a real hero image fallback`
12. `refactor(task): route every mode through Do_Leech`
13. `fix(ytdl): use the correct yt-dlp option for concurrent fragments`
14. `refactor: remove Mega integration`
15. `refactor: remove Terabox integration`
16. `feat(handler): reject unsupported Mega and Terabox links up front`
17. `build: add run script for the local environment`
18. `fix(aria2): abort the task when aria2c fails`
19. `fix(telegram): build a file name for media without one`
20. `feat(errors): add LinkError and TaskAbort exceptions`
21. `feat(task): track per-link results during a batch`
22. `refactor(downloaders): raise LinkError or TaskAbort instead of cancelling the task`
23. `fix(ytdl): propagate thread failures and per-entry playlist errors`
24. `fix(ytdl): select formats with a fallback chain`
25. `fix(manager): remove partial files left behind by a failed link`
26. `refactor(manager): isolate failures per link and cancel only when all fail`
27. `fix(manager): do not abort on size or name lookup errors`
28. `feat(handler): skip invalid lines instead of rejecting the whole message`
29. `feat(report): list failed links in the final report`
30. `fix(helper): apply the custom name only when one file was downloaded`
31. `feat(variables): add state for per-link names`
32. `feat(helper): pair names with links and parse argument lines`
33. `feat(handler): accept one name per link in the message`
34. `feat(manager): rename each link's file right after it downloads`
35. `feat(status): show the per-link name while downloading`
36. `fix(aria2): pass the link as an argument list`
37. `fix(converters): run the ffmpeg conversion without a shell`
38. `fix(converters): run zip and 7z without a shell`
39. `fix(converters): run unrar, tar and 7z extraction without a shell`
40. `fix(converters): run the ffmpeg video split without a shell`
41. `chore(release): v0.3.2`
42. `fix(task): turn a TaskAbort from processing into cancelTask`
43. `fix(converters): abort the task when an external tool fails`
44. `fix(handler): let TaskAbort out of Unzip_Handler`
45. `docs: record the BUG-008 tests and close the issue`
46. `chore(release): v0.3.3`
47. `docs(plans): add the Docker plan`
48. `docs(issues): turn FEAT-003 into the Docker task`
49. `docs(readme): replace the systemd section with a Docker note`
50. `docs: record the switch from systemd to Docker`
51. `docs: add a distribution section for FEAT-007 and FEAT-003`
52. `docs(testing): add the pending Docker test section 7.16`
53. `docs: Add Docker plans and tasks to progress documentation`
54. `docs(readme): rewrite the root README for the local version`
55. `docs: fix a duplicated changelog sentence and a placeholder hash`
56. `docs: close CHORE-003`

Periksa dengan `git log --oneline`; `git status --short` harus kosong.
