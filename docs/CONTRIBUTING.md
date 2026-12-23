# Panduan Berkontribusi

Terima kasih sudah tertarik berkontribusi ke Telegram Leecher (lokal). Dokumen ini menjelaskan cara melaporkan masalah, menyiapkan lingkungan pengembangan, dan mengirim perubahan. Gambaran proyek ada di [README.md](README.md).

## Daftar isi

- [Cara berkontribusi](#cara-berkontribusi)
- [Melaporkan bug](#melaporkan-bug)
- [Mengusulkan fitur](#mengusulkan-fitur)
- [Menyiapkan lingkungan pengembangan](#menyiapkan-lingkungan-pengembangan)
- [Alur kerja](#alur-kerja)
- [Konvensi commit](#konvensi-commit)
- [Gaya kode](#gaya-kode)
- [Pengujian](#pengujian)
- [Versi dan changelog](#versi-dan-changelog)
- [Daftar periksa pull request](#daftar-periksa-pull-request)
- [Keamanan](#keamanan)
- [Lisensi kontribusi](#lisensi-kontribusi)

## Cara berkontribusi

- Laporkan bug atau usulkan fitur lewat issue.
- Ambil pekerjaan dari [004_ISSUES.md](004_ISSUES.md). Entri berstatus `direncanakan` sudah jelas dan siap dikerjakan.
- Perbaiki dokumentasi: salah ketik, langkah yang kurang jelas, atau bagian yang tidak sesuai kode.
- Tambahkan uji ke [002_TESTING.md](002_TESTING.md) atau uji unit (TEST-004).

Untuk perubahan besar, buka issue lebih dulu agar arah pekerjaan disepakati sebelum Anda menulis kode. Rencana panjang disimpan di folder [plans/](plans/).

## Melaporkan bug

Sertakan informasi berikut supaya bug bisa direproduksi:

1. Versi bot (`./run.sh --version`, atau `/version` di Telegram).
2. Perintah dan mode yang dipakai (`/tupload` Regular, `/ytupload` Compress, dst.).
3. Jenis sumber (direct link, YouTube, Telegram, Drive, path lokal). Jangan menempel link pribadi; ganti dengan contoh yang setara.
4. Hasil yang diharapkan dan hasil yang terjadi.
5. Potongan log yang relevan, **setelah menghapus** token, hash, dan ID pribadi.

Cek dulu [003_TROUBLESHOOTING.md](003_TROUBLESHOOTING.md); banyak gejala umum sudah tercatat di sana.

## Mengusulkan fitur

Jelaskan masalah yang ingin diselesaikan, bukan hanya solusinya. Periksa [Ruang lingkup](README.md#sumber-yang-didukung) dan [004_ISSUES.md](004_ISSUES.md) agar tidak duplikat. Hal yang sengaja **tidak** dikerjakan: dukungan multi-task, integrasi Mega dan Terabox, dan resolver GDTot/Sharer.

Entri baru di [004_ISSUES.md](004_ISSUES.md) memakai prefiks ID `BUG`, `FEAT`, `CHORE`, `SEC`, atau `TEST` dengan nomor yang naik terus (jangan memakai ulang nomor), dan template di berkas itu.

## Menyiapkan lingkungan pengembangan

Ikuti [Instalasi](README.md#instalasi) dan [Konfigurasi](README.md#konfigurasi) di README, lalu:

```fish
git clone -b lokal https://github.com/<akun-anda>/Telegram-Leecher.git
cd Telegram-Leecher
git remote add upstream https://github.com/SkaSka0/Telegram-Leecher.git
uv venv --python 3.12 .venv
uv pip install -r requirements.txt
```

Gunakan **bot dan channel dump uji milik Anda sendiri**, bukan milik orang lain. Siapkan fixture uji dengan server HTTP lokal seperti di [002_TESTING.md](002_TESTING.md); jangan mengujinya terhadap situs pihak ketiga.

Pada fish, aktifkan venv dengan `source .venv/bin/activate.fish` atau panggil `.venv/bin/python` langsung. Hindari sintaks bash-only (misalnya heredoc `<<'EOF'`) di perintah yang Anda tulis di dokumentasi; pakai `printf`, `python -c '...'`, atau editor.

## Alur kerja

1. Fork repo dan perbarui `lokal` dari upstream:

   ```fish
   git fetch upstream
   git checkout lokal
   git merge --ff-only upstream/lokal
   ```

2. Buat branch topik dari `lokal`, bernama sesuai ID issue:

   ```fish
   git checkout -b fix/bug-006-drive-shortcuts
   ```

3. Kerjakan perubahan dalam langkah kecil, **satu commit per langkah**.
4. Uji sesuai bagian [Pengujian](#pengujian).
5. Perbarui dokumentasi yang terdampak (lihat daftar periksa).
6. Kirim pull request ke branch `lokal` (bukan `main`; `main` hanya cadangan versi Colab) dan sebutkan ID issue-nya.

## Konvensi commit

Pesan commit ditulis dalam **bahasa Inggris** dengan gaya [Conventional Commits](https://www.conventionalcommits.org/):

```
tipe(scope): ringkasan singkat dalam bentuk perintah

Badan commit menjelaskan masalahnya dan alasan perubahan, bukan sekadar
apa yang diubah.
```

| Tipe | Dipakai untuk |
|---|---|
| `feat` | Fitur baru |
| `fix` | Perbaikan bug |
| `refactor` | Perubahan struktur tanpa perubahan perilaku |
| `build` | Dependensi dan skrip build/jalan |
| `chore` | Kebersihan repo |
| `docs` | Dokumentasi saja |

Aturan:

- Perubahan yang merusak kompatibilitas ditandai `!` (misalnya `feat(handler)!: ...`).
- Gunakan `git add <file-spesifik>`; **jangan** `git add .` atau `git commit -a`, supaya tidak ada berkas tak sengaja yang ikut (terutama kredensial).
- Satu commit satu maksud. Jangan mencampur perbaikan bug dengan refactor.

Contoh:

```fish
git add telegram_leecher/downlader/aria2.py
git commit -m "fix(aria2): pass the link as an argument list" -m "get_Aria2c_Name built a shell string with the user's link, so a quote in the link could break or inject a command. Call subprocess with an argument list instead."
```

## Gaya kode

- **Python 3.12**, dengan kode `async` untuk apa pun yang menyentuh Pyrogram. Jangan memblokir event loop dengan operasi lama; jalankan proses eksternal lewat `subprocess.Popen` sambil memperbarui status seperti kode yang ada.
- **Penanganan error:** pakai `LinkError(reason)` untuk kegagalan satu link (batch lanjut) dan `TaskAbort` untuk kegagalan skala task (disk penuh, proses eksternal yang gagal, dan sejenisnya). Downloader **tidak** memanggil `cancelTask` sendiri; hanya `downloadManager`, penangkap `TaskAbort` boleh dilempar dari mana pun di dalam `_run_task()` (termasuk tahap persiapan sebelum unduhan); pembungkus `taskScheduler()` yang menangkapnya. Setelah menunggu proses eksternal, panggil `_check(proc, cmd)` di `converters.py` **sebelum** menghapus file sumber. Jangan menelan `TaskAbort` dengan `except Exception`; teruskan dengan `except TaskAbort: raise`. Jangan mencatat baris perintah ke log, karena bisa memuat password. Detailnya di [plans/001_batch-resilience.md](plans/001_batch-resilience.md).
- **Logging:** pakai modul `logging`, bukan `print()` (lihat CHORE-006).
- **Shell:** untuk kode baru, jangan memakai `shell=True` dengan input pengguna (nama file, link, password). Pakai daftar argumen (lihat `_spawn` di `converters.py` sebagai contoh).
- **Keamanan:** setiap handler Pyrogram baru wajib memakai filter `owner_only`. Jangan menambah jalur yang bisa dijalankan akun selain `USER_ID`.
- **Task dibatalkan:** kode yang berjalan lama di dalam `Leech()` harus memeriksa `BOT.State.task_going` setelah tiap langkah yang memakan waktu.
- **Folder kerja:** apa pun di bawah `Paths.WORK_PATH` dihapus bot. Jangan menyimpan data yang harus bertahan di sana.
- **Mode dan tipe task:** pakai `TaskMode` dan `TaskType` dari `utility/variables.py`, bukan string (`"leech"`, `"zip"`, dst.). Salah ketik pada konstanta langsung gagal saat import, sedangkan pada string baru ketahuan saat runtime. String `"zip"` pada `multipartArchive` dan `extract` adalah jenis arsip, bukan tipe task, dan tidak perlu diganti.
- **Konstanta:** batas yang dipakai lebih dari satu modul, atau yang diubah sementara saat uji, ditaruh di `utility/constants.py`. State yang berubah saat bot jalan tetap di `utility/variables.py`, dan angka yang hanya dipakai di satu tempat tetap di dekat kode pemakainya.
- **Rahasia:** jangan menulis token, hash API, atau ID pribadi di kode, dokumentasi, log contoh, maupun pesan commit.
- Ikuti gaya berkas di sekitarnya, dan pertahankan baris hak cipta di kepala berkas yang sudah ada.

## Pengujian

Proyek ini belum punya rangkaian uji otomatis (TEST-004 masih terbuka), sehingga perubahan diuji manual dengan prosedur di [002_TESTING.md](002_TESTING.md).

Minimal sebelum mengirim perubahan:

1. Bot berjalan tanpa traceback (`./run.sh`) dan akun selain owner tidak mendapat balasan.
2. Uji **fitur yang Anda ubah** sesuai nomor uji yang relevan di [002_TESTING.md](002_TESTING.md).
3. Jalankan regresi untuk jalur yang disentuh: Regular, Compress, Extract, dan Split bila menyentuh `handler.py`; matriks batch (7.11 dan 7.12) bila menyentuh `manager.py` atau downloader; uji Cancel (7.10) bila menyentuh `cancelTask`, `Leech()`, atau proses yang berjalan lama.
4. Setelah uji, pastikan tidak ada proses sisa (`pgrep -a aria2c` harus kosong) dan `git status --short` hanya menampilkan perubahan yang Anda maksudkan.

Bila Anda memperbaiki bug, tambahkan skenarionya ke [002_TESTING.md](002_TESTING.md). Bila uji sementara mengubah konstanta (misalnya `SPLIT_SIZE_MB`), **jangan di-commit**; kembalikan dengan `git checkout -- <berkas>`.

## Versi dan changelog

Penomoran memakai Semantic Versioning (`MAJOR.MINOR.PATCH`); aturan lengkap ada di [005_VERSIONING.md](005_VERSIONING.md).

- Perubahan **kode** menaikkan versi sekali per rilis (bukan per commit): ubah `__version__` di `telegram_leecher/_version.py`, pindahkan isi `[Belum dirilis]` di [006_CHANGELOG.md](006_CHANGELOG.md) ke bagian versi baru, lalu beri tag `git tag -a vX.Y.Z`.
- Perubahan **dokumentasi saja** (`docs/`, `README.md`) tidak menaikkan versi dan tidak diberi tag.
- Entri CHANGELOG ditulis dalam bahasa Indonesia, ringkas, dikelompokkan: **Ditambahkan**, **Diubah**, **Diperbaiki**, **Dihapus**, **Keamanan**.
- Nomor versi hanya ditulis di `_version.py`, CHANGELOG, dan tag git.

Pemelihara repo yang akan membuat rilisnya; kontributor cukup mengisi `[Belum dirilis]` di CHANGELOG.

## Daftar periksa pull request

- [ ] Menargetkan branch `lokal` dan menyebut ID issue (`BUG-006`, `FEAT-008`, dst.)
- [ ] Satu commit per langkah, pesan commit berbahasa Inggris bergaya Conventional Commits
- [ ] Hanya berkas yang dimaksudkan yang di-commit; tidak ada kredensial, `my_bot.session*`, `.venv/`, atau `Thumbnail.jpg`
- [ ] Diuji manual sesuai [002_TESTING.md](002_TESTING.md), dan hasilnya dijelaskan di deskripsi PR
- [ ] Penanganan error memakai `LinkError` / `TaskAbort`; tidak ada `shell=True` baru dengan input pengguna; handler baru memakai `owner_only`
- [ ] Dokumentasi diperbarui: [README.md](README.md), [002_TESTING.md](002_TESTING.md), [003_TROUBLESHOOTING.md](003_TROUBLESHOOTING.md), atau [004_ISSUES.md](004_ISSUES.md) bila relevan (entri yang selesai dipindah ke bagian "Selesai" beserta hash commit)
- [ ] `[Belum dirilis]` di [006_CHANGELOG.md](006_CHANGELOG.md) diisi untuk perubahan kode

## Keamanan

Jangan melaporkan celah keamanan lewat issue publik. Hubungi pemelihara secara pribadi (misalnya lewat pesan langsung di profil GitHub [SkaSka0](https://github.com/SkaSka0)) dengan langkah reproduksi, dan beri waktu untuk memperbaikinya sebelum diumumkan.

Hal yang dianggap sensitif: bot melayani akun selain owner, jalur yang menjalankan perintah shell dari input pengguna, dan kebocoran kredensial atau berkas sesi.

## Lisensi kontribusi

Proyek ini berlisensi [GPL-3.0](../LICENSE). Dengan mengirim kontribusi, Anda setuju bahwa karya Anda dirilis di bawah lisensi yang sama. Jangan menyertakan kode yang lisensinya tidak kompatibel dengan GPL-3.0.
