# Rencana: Antrean Task

**Status:** rencana, keputusan sudah dikonfirmasi (6 Desember 2026; perintah pembatalan ditambah 9 Desember 2026), belum dikerjakan.
**Pelacak:** [FEAT-011 di 004_ISSUES.md](../004_ISSUES.md)
**Prasyarat:** Tahap 1 di [001_PROGRESS.md](../001_PROGRESS.md) (#2 CHORE-007, #3 CHORE-008, #5 BUG-013, #6 CHORE-009) selesai, dan `git status --short` bersih. BUG-007 tidak dikerjakan terpisah; rencana ini menutupnya.

## Masalah

Saat bot sibuk, semua perintah, link, dan media ditolak dengan "I am already working ! Please wait until I finish !!". Pemilik harus menunggu dan mengirim ulang.

Menghapus penolakan itu begitu saja tidak aman, karena **state wizard dan state task sama-sama global**. Task yang berjalan membaca variabel itu saat runtime:

| Dibaca oleh | Variabel |
|---|---|
| `_link_names()` (`downlader/manager.py`) | `BOT.SOURCE_NAMES` |
| `archive()` (`utility/converters.py`) | `BOT.Options.zip_pswd`, `BOT.Options.custom_name` |
| `Leech()`, `cancelTask()`, `SendLogs()` | `BOT.Mode.mode` |
| `Unzip_Handler()` / `extract()` | `BOT.Options.unzip_pswd` |

Perintah kedua yang menulis ke `BOT.*` akan mengubah task pertama di tengah jalan. `/setname`, `/zipaswd`, dan `/unzipaswd` juga menulis ke sana. `SendLogs()` dan `handle_options` juga mengatur `BOT.State.started` di akhir task, yang akan mematikan draf yang sedang disusun.

Perbaikan BUG-020 (bd36aee) sudah menambahkan `MSG.mode_prompt`, `drop_mode_prompt()`, dan `claim_prompt()` di `__main__.py`. `claim_prompt()` menolak prompt selama `BOT.State.task_going`, jadi langkah 3 dan 5 harus menggantinya supaya tombol mode bisa memasukkan Job ke antrean saat bot sibuk.

## Perilaku target

- Saat bot sibuk, perintah (`/tupload`, `/ytupload`, `/lcupload`, `/drupload`), link, dan media tetap diterima. Wizard tiga langkah (perintah, sumber, mode) berjalan normal.
- Setelah mode dipilih, task masuk **antrean** dan dikerjakan berurutan (FIFO). Bot membalas posisinya.
- Setiap task membawa mode, tipe, sumber, nama, dan password miliknya sendiri. Task berjalan tidak terpengaruh oleh draf berikutnya.
- Cancel membatalkan **task yang berjalan saja**, lalu antrean lanjut.
- `/cancel` melakukan hal yang sama lewat perintah, `/clearqueue` hanya mengosongkan antrean, dan `/cancelall` membuang seluruh antrean sekaligus membatalkan task yang berjalan. `/queue` menampilkan daftarnya.
- Pengaturan `/settings` tetap global dan berlaku saat task dieksekusi.
- Antrean hanya di memori; hilang bila bot restart.

## Desain

### 1. Draft dan Job (`variables.py`)

- **Draft:** satu objek, menampung hasil wizard yang belum final (mode, ytdl, sumber, nama, password, kunci media). Perintah baru **menggantikan** draf lama dan menghapus prompt lamanya. Ini menutup BUG-007.
- **Job:** snapshot beku dari draf saat tombol mode ditekan.

| Isi Job | Sumber |
|---|---|
| `mode`, `ytdl`, `type` | perintah dan tombol mode |
| `sources`, `source_names` | `split_sources_named` |
| `custom_name`, `zip_pswd`, `unzip_pswd` | baris `[ ]`, `{ }`, `( )` atau `/setname`, `/zipaswd`, `/unzipaswd` |
| `media_keys` | `MediaInbox` |
| `id`, `queued_at` | baru |

`/setname`, `/zipaswd`, `/unzipaswd` menulis ke **draf**, bukan ke `BOT.Options`, supaya aman saat bot sibuk.

### 2. Aktivasi

Saat giliran sebuah Job, nilainya disalin ke `BOT.Mode`, `BOT.SOURCE`, `BOT.SOURCE_NAMES`, dan `BOT.Options`, lalu `taskScheduler()` berjalan seperti sekarang. Mesin unduh, zip, dan upload tidak berubah. Meneruskan Job langsung sebagai argumen fungsi bisa menjadi refactor lanjutan.

### 3. Runner

Callback mode memeriksa apakah ada task berjalan:

- **Tidak ada:** Job dijalankan langsung, lalu runner mengambil Job berikutnya sampai antrean kosong.
- **Ada:** Job masuk antrean dan bot membalas "Antrean #N" dengan tombol Batal untuk job itu.

Runner menangani `CancelledError` dengan hati-hati: pembatalan task yang berjalan (tombol Cancel) tidak boleh mematikan runner sendiri. Antar job, `BOT.State.task_going` dan `BOT.TASK` diatur ulang.

`BOT.State.started` dipecah artinya menjadi "ada draf aktif", dan tidak lagi diubah oleh `SendLogs()` atau runner.

### 4. Link

Link hanya string. `split_sources` tetap dijalankan saat masuk antrean agar pemberitahuan "skipped" langsung terlihat. Path `/drupload` divalidasi ulang saat giliran tiba. Link yang basi gagal lewat jalur `LinkError` yang sudah ada.

### 5. Media

- `task_starter` memanggil `MediaInbox.reset_all()` pada tiap perintah baru; diganti `reset_pending()`. Entri dihapus hanya saat job-nya selesai, dibatalkan, atau dibuang dari antrean.
- Kunci `tgmedia:<chat>:<id>` sudah unik.
- Yang disimpan adalah **chat id dan message id**. Objek `Message` diambil ulang (`get_messages`) saat job mulai, karena referensi file pada objek lama bisa kedaluwarsa bila antre lama.
- Media tidak diunduh saat antre, jadi tidak ada beban disk, dan `BOT_WORK` yang dihapus tiap task tidak berpengaruh.
- Pesan media yang dihapus pengguna sebelum giliran tiba menjadi `LinkError` per link (sudah ditangani `media_Identifier`).

### 6. Pengelolaan antrean

| Fitur | Perilaku |
|---|---|
| `/queue` | Daftar job: task yang berjalan (diberi tanda ▶) lalu antrean berurutan; tiap baris memuat nomor, mode, tipe, dan jumlah sumber. Tanpa task dan tanpa antrean: balasan "Tidak ada task." |
| Tombol Batal per job | `callback_data` berawalan `dq:<id>`; job dibuang dan media-nya dibersihkan |
| Tombol Cancel pada status | Hanya membatalkan task yang berjalan; job berikutnya mulai otomatis. `callback_data` berbentuk `cancel:<id job>` |
| `/cancel` | Sama dengan tombol Cancel, lewat perintah (berguna bila pesan status sudah jauh di atas). Tanpa task berjalan: balasan "Tidak ada task yang berjalan." |
| `/clearqueue` | Mengosongkan antrean; task yang berjalan tidak disentuh. Satu balasan "N job dibuang" |
| `/cancelall` | Mengosongkan antrean, lalu membatalkan task yang berjalan. Satu `#TASK_STOPPED` untuk job yang berjalan dan satu balasan "N job dibuang" |

Aturan implementasi:

- **Urutan `/cancelall`:** antrean dikosongkan **lebih dulu**, baru `cancelTask`. Bila dibalik, runner sempat mengambil job berikutnya setelah task berjalan dibatalkan.
- **Tombol Cancel yang basi:** `callback_data="cancel"` sekarang tidak membawa identitas job, sehingga tombol dari pesan status lama bisa membatalkan job yang salah. Dengan `cancel:<id>`, callback diabaikan (`callback_query.answer("Task ini sudah tidak berjalan")`) bila id tidak sama dengan job aktif. `keyboard()` di `helper.py` membaca id job aktif dari `JobQueue`, jadi pemanggilnya tidak berubah. Dua keyboard Cancel yang ditulis langsung di `handle_options` (pesan `#STARTING_TASK`) ikut diganti.
- **Pembersihan media:** job yang dibuang oleh Batal per job, `/clearqueue`, dan `/cancelall` membersihkan entri `MediaInbox`-nya, sama seperti job yang selesai.
- **Satu ringkasan:** `cancelTask` mengirim satu `#TASK_STOPPED` per pemanggilan. `/cancelall` memanggilnya sekali (untuk job berjalan) dan menambah satu pesan jumlah job yang dibuang, bukan satu notifikasi per job.
- **Tanpa task berjalan:** `cancelTask` memang diam bila `BOT.State.task_going` False, jadi `/cancel` dan `/cancelall` memeriksanya sendiri dan membalas dengan jelas.

Semua handler baru memakai filter `owner_only`.

### 7. Yang tidak dikerjakan

Persistensi ke disk, reorder, batas panjang antrean, dan task paralel (bot tetap satu task dalam satu waktu).

## Urutan commit (bahasa Inggris, satu per langkah)

1. `refactor(queue): add Draft, Job and JobQueue state`
2. `refactor(wizard): write command input to the draft instead of BOT` (perilaku sama saat bot idle; menutup BUG-007)
3. `refactor(task): activate a job into BOT before running the scheduler` (runner satu job, perilaku sama)
4. `refactor(media): keep queued media until its job ends and refetch it by message id`
5. `feat(queue): accept commands while a task is running and enqueue the job`
6. `feat(queue): add /queue, /cancel, /cancelall, /clearqueue and per-job cancel`
7. `chore(release): v0.x.0` + `git tag -a v0.x.0 -m "v0.x.0"`

Langkah 1 sampai 4 tidak boleh mengubah perilaku, jadi setelah masing-masing jalankan regresi Regular, Compress, Extract, `/lcupload`, dan Cancel. Langkah 5 baru membuka antrean. Cabang `ytdl-true`/`ytdl-false` sudah dihapus (7acc3ce).

## Matriks uji (uji 7.19 di [002_TESTING.md](../002_TESTING.md))

Isi `/tmp` hilang saat PC di-restart, jadi buat ulang fixture dulu:

```fish
mkdir -p /tmp/leech-fixtures
pushd /tmp/leech-fixtures
printf 'halo\n' > a.txt
printf 'dunia\n' > b.txt
zip -q test.zip a.txt b.txt
popd
python3 -m http.server 8000 --bind 127.0.0.1 -d /tmp/leech-fixtures
```

Server port 8001 (`/lambat.bin`, 200 MB selama sekitar 100 detik) disimpan sebagai `/tmp/test_server.py` dari skrip di [7.12](../002_TESTING.md#712-regresi-batch-resilience-), lalu dijalankan di terminal terpisah. Skrip itu juga hilang bila PC di-restart.

| # | Skenario | Hasil yang benar |
|---|---|---|
| 1 | Bot idle, `/tupload` `a.txt` Regular | Berjalan langsung seperti sebelumnya (regresi) |
| 2 | `lambat.bin` berjalan; kirim `/tupload`, `a.txt`, Regular | Balasan "Antrean #1"; setelah `lambat.bin` selesai, `a.txt` jalan sendiri; dua `#LEECH_COMPLETE` |
| 3 | Saat `lambat.bin` berjalan, antre `/lcupload` `b.txt` | Job 1 selesai sebagai `#LEECH_COMPLETE`, job 2 sebagai `#LOCAL-MIRROR_COMPLETE`; mode tidak tertukar |
| 4 | Job 1 Compress tanpa password berjalan; draf job 2 Compress dengan `{sandi}` | Zip job 1 terbuka tanpa sandi, zip job 2 butuh sandi |
| 5 | Job 1 berjalan; kirim `/tupload` lalu file langsung ke bot, antre | Setelah job 1 selesai, file diunduh dengan nama yang benar |
| 6 | Kirim `/tupload`, lalu `/lcupload` tanpa menyelesaikan draf pertama | Prompt pertama hilang, hanya `/lcupload` yang berlaku (BUG-007) |
| 7 | Tiga job antre; `/queue`; Batal job #2 | Daftar benar; job #2 hilang, #3 tetap jalan |
| 8 | Cancel job yang berjalan | `#TASK_STOPPED` (`User Cancelled !`), job berikutnya mulai otomatis |
| 9 | `/clearqueue` saat ada dua job antre | Antrean kosong; job berjalan tidak terganggu; `BOT_WORK` utuh |
| 10 | Job antre berisi link 404 saja, lalu job normal di belakangnya | Job pertama `#TASK_STOPPED`, job kedua tetap jalan |
| 11 | `/drupload` antre, folder dihapus sebelum giliran | Job gagal dengan alasan jelas, antrean lanjut |
| 12 | Hapus pesan media dari chat sebelum giliran tiba | Link itu gagal tercatat, job lain jalan |
| 13 | Restart bot dengan antrean terisi | Antrean hilang (terdokumentasi), bot normal |
| 14 | Akun selain owner mengirim perintah dan media | Tidak dibalas sama sekali |
| 15 | Regresi: 7.2, 7.10, 7.12 (ringkas), 7.13 (nama per link), media langsung (FEAT-009) | Sama seperti sebelumnya |
| 16 | `lambat.bin` berjalan, dua job antre; kirim `/cancel` | Job berjalan `#TASK_STOPPED` (`User Cancelled !`), job 2 mulai otomatis, antrean tinggal satu job |
| 17 | `lambat.bin` berjalan, dua job antre (satu dengan media langsung); kirim `/cancelall` | Satu `#TASK_STOPPED` dan pesan "2 job dibuang"; tidak ada job yang mulai; antrean kosong; `BOT_WORK` terhapus; entri `MediaInbox` job yang dibuang bersih |
| 18 | Job 1 selesai, job 2 berjalan; tekan Cancel di pesan status job 1 yang masih tersisa | Job 2 tidak terbatalkan; muncul pemberitahuan bahwa task itu sudah tidak berjalan |
| 19 | Bot idle; kirim `/cancel`, `/cancelall`, dan `/clearqueue` | Masing-masing dibalas "tidak ada task" atau "antrean kosong", tanpa traceback |
| 20 | Akun selain owner mengirim `/queue`, `/cancel`, `/cancelall`, `/clearqueue` | Tidak dibalas sama sekali |
| 21 | `/queue` saat idle, saat satu job berjalan dengan dua antre, dan setelah Batal job #2 | Daftar sesuai tiap keadaan; job berjalan bertanda ▶; nomor antrean urut |

Setelah tiap uji, `pgrep -a aria2c; pgrep -a ffmpeg` harus kosong dan `git status --short` hanya menampilkan perubahan yang dimaksudkan.

## Risiko

- **Runner dan `CancelledError`.** `await task` sekarang ada di dalam callback; salah menangani pembatalan bisa mematikan runner atau membiarkan antrean macet. Uji 8 wajib lolos.
- **Urutan `/cancelall` dan tombol Cancel basi.** Antrean harus dikosongkan sebelum `cancelTask`, dan callback `cancel:<id>` harus dicocokkan dengan job aktif. Uji 16 sampai 18 menangkap keduanya.
- **`BOT.State.started`.** `SendLogs()` dan `handle_options` mematikannya di akhir task; bila tidak dipisah, draf yang sedang disusun hilang. Uji 2 dan 6 menangkapnya.
- **`MSG.status_msg` global** dipakai `setThumbnail` saat `task_going`. Pastikan gambar yang dikirim saat bot sibuk tanpa draf aktif tetap menjadi thumbnail, bukan media antrean.
- **Referensi file media kedaluwarsa** bila antre lama; dimitigasi dengan `get_messages` saat giliran tiba.
- **Perubahan menyentuh banyak berkas** (`__main__.py`, `task_manager.py`, `variables.py`, `handler.py`, `helper.py`); kerjakan bertahap dengan commit kecil.

## Keputusan (dikonfirmasi 6 Desember 2026)

1. Antrean FIFO; wizard menulis ke Draft dan dibekukan menjadi Job.
2. Tombol Cancel membatalkan job yang berjalan saja; antrean lanjut.
3. `/queue`, tombol Batal per job, `/clearqueue`, dan (ditambah 9 Desember 2026) `/cancel` serta `/cancelall`; tanpa reorder.
4. `/settings` tetap global, berlaku saat eksekusi.
5. Antrean hanya di memori, tanpa batas panjang.
6. Rilis MINOR berikutnya (`0.x.0`; nomor ditentukan saat rilis), dikerjakan setelah Tahap 1 `variables.py`.
7. BUG-007 ditutup oleh FEAT-011.
8. (9 Desember 2026) Tombol Cancel dan `/cancel` hanya membatalkan task yang berjalan; `/clearqueue` tetap dipertahankan untuk mengosongkan antrean saja; `/cancelall` membuang antrean lalu membatalkan task yang berjalan. Dikerjakan di langkah 6, bukan terpisah, karena sebelum langkah 5 belum ada antrean yang dibedakan dari task berjalan.