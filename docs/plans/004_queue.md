# Rencana: Antrean Task

**Status:** rencana, keputusan sudah dikonfirmasi (6 Desember 2026), belum dikerjakan.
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

## Perilaku target

- Saat bot sibuk, perintah (`/tupload`, `/ytupload`, `/lcupload`, `/drupload`), link, dan media tetap diterima. Wizard tiga langkah (perintah, sumber, mode) berjalan normal.
- Setelah mode dipilih, task masuk **antrean** dan dikerjakan berurutan (FIFO). Bot membalas posisinya.
- Setiap task membawa mode, tipe, sumber, nama, dan password miliknya sendiri. Task berjalan tidak terpengaruh oleh draf berikutnya.
- Cancel membatalkan **task yang berjalan saja**, lalu antrean lanjut.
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
| `/queue` | Daftar job: nomor, mode, tipe, jumlah sumber |
| Tombol Batal per job | `callback_data` berawalan `dq:<id>`; job dibuang dan media-nya dibersihkan |
| `/clearqueue` | Mengosongkan antrean; task yang berjalan tidak disentuh |
| Tombol Cancel pada status | Hanya membatalkan task yang berjalan |

Semua handler baru memakai filter `owner_only`.

### 7. Yang tidak dikerjakan

Persistensi ke disk, reorder, batas panjang antrean, dan task paralel (bot tetap satu task dalam satu waktu).

## Urutan commit (bahasa Inggris, satu per langkah)

1. `refactor(queue): add Draft, Job and JobQueue state`
2. `refactor(wizard): write command input to the draft instead of BOT` (perilaku sama saat bot idle; menutup BUG-007)
3. `refactor(task): activate a job into BOT before running the scheduler` (runner satu job, perilaku sama)
4. `refactor(media): keep queued media until its job ends and refetch it by message id`
5. `feat(queue): accept commands while a task is running and enqueue the job`
6. `feat(queue): add /queue, per-job cancel button and /clearqueue`
7. `chore(release): v0.6.0` + `git tag -a v0.6.0 -m "v0.6.0"`

Langkah 1 sampai 4 tidak boleh mengubah perilaku, jadi setelah masing-masing jalankan regresi Regular, Compress, Extract, `/lcupload`, dan Cancel. Langkah 5 baru membuka antrean. Periksa juga cabang `ytdl-true`/`ytdl-false` di `handle_options`: tidak ada keyboard yang mengirimnya, hapus bila terbukti tak terpakai (`grep -rn "ytdl-true" colab_leecher/`), bila tidak, arahkan lewat runner yang sama.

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

Setelah tiap uji, `pgrep -a aria2c; pgrep -a ffmpeg` harus kosong dan `git status --short` hanya menampilkan perubahan yang dimaksudkan.

## Risiko

- **Runner dan `CancelledError`.** `await task` sekarang ada di dalam callback; salah menangani pembatalan bisa mematikan runner atau membiarkan antrean macet. Uji 8 wajib lolos.
- **`BOT.State.started`.** `SendLogs()` dan `handle_options` mematikannya di akhir task; bila tidak dipisah, draf yang sedang disusun hilang. Uji 2 dan 6 menangkapnya.
- **`MSG.status_msg` global** dipakai `setThumbnail` saat `task_going`. Pastikan gambar yang dikirim saat bot sibuk tanpa draf aktif tetap menjadi thumbnail, bukan media antrean.
- **Referensi file media kedaluwarsa** bila antre lama; dimitigasi dengan `get_messages` saat giliran tiba.
- **Perubahan menyentuh banyak berkas** (`__main__.py`, `task_manager.py`, `variables.py`, `handler.py`, `helper.py`); kerjakan bertahap dengan commit kecil.

## Keputusan (dikonfirmasi 6 Desember 2026)

1. Antrean FIFO; wizard menulis ke Draft dan dibekukan menjadi Job.
2. Tombol Cancel membatalkan job yang berjalan saja; antrean lanjut.
3. `/queue`, tombol Batal per job, dan `/clearqueue`; tanpa reorder.
4. `/settings` tetap global, berlaku saat eksekusi.
5. Antrean hanya di memori, tanpa batas panjang.
6. Rilis MINOR `0.6.0`, dikerjakan setelah Tahap 1 `variables.py`.
7. BUG-007 ditutup oleh FEAT-011.