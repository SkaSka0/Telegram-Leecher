# Prosedur Uji Fitur

Uji dikerjakan **satu per satu** dengan file uji lokal yang disajikan lewat server HTTP sementara, supaya tidak bergantung pada jaringan luar. Status hasil uji ada di [001_PROGRESS.md](001_PROGRESS.md).

Sebelum mulai, bot harus sudah jalan (`./run.sh`, lihat [README.md](README.md#instalasi)).

### Link uji

- File kecil dari GitHub: `https://raw.githubusercontent.com/SkaSka0/Telegram-Leecher/main/custom_thmb.jpg`
- **Jangan** pakai `thinkbroadband.com` (diblokir dari jaringan ini, aria2c exit code 22).
- Untuk uji yang butuh file khusus, buat sendiri lalu sajikan lewat server lokal:

```fish
mkdir -p /tmp/leech-fixtures
python3 -m http.server 8000 --bind 127.0.0.1 -d /tmp/leech-fixtures
```

### Catatan path `/drupload`

Bot hanya menerima **path absolut di dalam folder home**. Di perintah fish, `~/drtest` berlaku, tetapi ke bot kirim hasil `echo ~/drtest` (misalnya `/home/<user>/drtest`). Folder uji `/drupload` dibuat di home, bukan di `/tmp`.

### 7.1 Direct link ✅

`/tupload` → tempel link GitHub → **Regular**. Hasil: `Name » custom_thmb.jpg`, `1 Files`, foto sampai di dump. Uji kegagalan (link yang diblokir) harus menghasilkan `#TASK_STOPPED` dengan `Reason`, **bukan** `#LEECH_COMPLETE`.

### 7.2 Compress, Extract, UnDoubleZip ✅

Fixture:

```fish
pushd /tmp/leech-fixtures
printf 'halo\n' > a.txt
printf 'dunia\n' > b.txt
zip -q test.zip a.txt b.txt
popd
```

| Uji | Link | Mode | Hasil |
|---|---|---|---|
| A | `http://127.0.0.1:8000/a.txt` | Compress | Satu file `a.txt.zip` (isinya folder `a.txt/` berisi `a.txt`, memang bawaan bot) |
| B | `http://127.0.0.1:8000/test.zip` | Extract | Dua file `a.txt` dan `b.txt` |
| C | `http://127.0.0.1:8000/test.zip` | UnDoubleZip | Satu zip hasil kompres ulang isi `test.zip` |

### 7.3 YouTube ✅

Pra-uji: `.venv/bin/yt-dlp --simulate --print "%(title)s" "https://www.youtube.com/watch?v=jNQXAC9IVRw"`. Uji dari kedua jalur: `/ytupload` dan `/tupload` dengan link yang sama. Nama file hasil berupa **ID video** (`jNQXAC9IVRw.mp4`), bukan judul, karena template nama di `ytdl.py` memakai `%(id)s`.

### 7.4 Link pesan Telegram ✅

Salin link pesan dokumen dari channel dump (Copy Link, bentuk `https://t.me/c/<id>/<id-pesan>`), kirim lewat `/tupload`. Uji pesan **foto** harus menghasilkan nama `photo_<kode>.jpg` (bukan `None`).

### 7.5 Google Drive ⏸

Ditunda sampai token Google Drive dibuat (lihat [008_GDRIVE.md](008_GDRIVE.md)).

### 7.6 Konversi video ✅

```fish
ffmpeg -y -loglevel error -f lavfi -i testsrc=duration=5:size=640x360:rate=25 -f lavfi -i sine=frequency=440:duration=5 -c:v libx264 -c:a aac -shortest /tmp/leech-fixtures/clip.mov
```

Uji A: **Convert Yes** → `clip.mp4`, status memperlihatkan `Handler » CPU` (tanpa NVIDIA). Uji B: **Don't Convert** → `clip.mov` terkirim apa adanya. Keduanya bisa diputar.

### 7.7 Split file besar ✅

Turunkan batas sementara, **jangan di-commit**:

```fish
sed -i 's/SPLIT_SIZE_MB = [0-9]*/SPLIT_SIZE_MB = 2/' telegram_leecher/utility/constants.py
ffmpeg -y -loglevel error -f lavfi -i testsrc2=duration=20:size=640x360:rate=25 -vf noise=alls=40:allf=t -c:v libx264 -crf 23 -g 25 -pix_fmt yuv420p /tmp/leech-fixtures/clip_big.mp4
head -c 6291456 /dev/urandom > /tmp/leech-fixtures/big.bin
```

Uji A: `clip_big.mp4` dengan **Split Videos** → beberapa bagian `.partNNN.mp4`, masing-masing bisa diputar. Uji B: `big.bin` → tiga bagian `.z01`, `.z02`, `.zip`; gabungkan dengan `7z x big.bin.zip` lalu `cmp` dengan file asli (harus identik). Setelah uji, **kembalikan**:

```fish
git checkout -- telegram_leecher/utility/constants.py
grep -n "SPLIT_SIZE_MB =" telegram_leecher/utility/constants.py
```

### 7.8 `/lcupload` ✅

Kirim `/lcupload`, tempel `http://127.0.0.1:8000/a.txt`, mode **Regular**. Hasil yang diharapkan: file muncul di `~/Downloads/Leecher/` (bukan di Telegram), dan pesan akhir `#LOCAL-MIRROR_COMPLETE`.

**Uji B (BUG-NNN): file di atas batas split.** Semua bagian split harus tetap berada di `~/Downloads/Leecher/`. Butuh batas split diturunkan sementara, **jangan di-commit**:

```fish
mkdir -p /tmp/leech-fixtures
head -c 7340032 /dev/urandom > /tmp/leech-fixtures/big.bin
sed -i 's/SPLIT_SIZE_MB = [0-9]*/SPLIT_SIZE_MB = 2/' telegram_leecher/utility/constants.py
rm -rf ~/Downloads/Leeched_Files
rm -f ~/Downloads/Leecher/big.bin*
```

Kirim `/lcupload`, tempel `http://127.0.0.1:8000/big.bin`, mode **Regular**. Hasil yang benar: `big.bin.z01`, `.z02`, `.z03`, dan `big.bin.zip` ada di `~/Downloads/Leecher/`, dan folder `~/Downloads/Leeched_Files` **tidak ada**. Sebelum perbaikan, bagian-bagian itu mendarat di `~/Downloads/Leeched_Files`.

```fish
test -e ~/Downloads/Leeched_Files; and echo ADA; or echo tidak-ada
7z x -y -o/tmp/chk-b ~/Downloads/Leecher/big.bin.zip
cmp /tmp/chk-b/big.bin /tmp/leech-fixtures/big.bin; and echo identik
git checkout -- telegram_leecher/utility/constants.py
grep -n "SPLIT_SIZE_MB =" telegram_leecher/utility/constants.py
```

Hasil yang benar: `tidak-ada`, `identik`, dan `SPLIT_SIZE_MB = 1800`. Setelah uji, `pgrep -a aria2c; pgrep -a zip; pgrep -a 7z` harus kosong.

### 7.9 `/drupload` ✅

Pakai **folder salinan**, bukan folder data asli:

```fish
mkdir -p ~/drtest/sub
cp /tmp/leech-fixtures/clip.mov ~/drtest/
cp /tmp/leech-fixtures/a.txt ~/drtest/sub/
find ~/drtest -type f | sort > /tmp/drtest.before
```

Kirim `/drupload`, tempel `~/drtest`, mode **Regular**. Setelah selesai:

```fish
find ~/drtest -type f | sort | diff - /tmp/drtest.before; and echo "folder asli utuh"
```

Hasil yang benar: `folder asli utuh` (bukti patch 4.7 bekerja: `clip.mov` tidak dikonversi atau dihapus). Uji juga Compress pada folder yang sama. Path di luar folder home harus **ditolak** (lihat [7.22](#722-batas-path-drupload-dan-disk-free-sec-002-bug-019-)).

### 7.10 Tombol Cancel ✅

Mulai task dengan file yang lebih lambat (misalnya `big.bin` dengan batas split normal), tekan **Cancel ❌** di tengah proses. Hasil yang benar: pesan `#TASK_STOPPED` dengan `Reason » User Cancelled !` dan folder `BOT_WORK` terhapus. Setelah itu bot harus bisa menerima task baru.

### 7.11 Batch (baseline sebelum batch-resilience) ✅

Perilaku batch **sebelum** [plans/001_batch-resilience.md](plans/001_batch-resilience.md) dikerjakan. Fixture `a.txt` dan `b.txt` dari server lokal.

| Uji | Input | Hasil |
|---|---|---|
| A | `a.txt`, `b.txt`, mode Regular | Dua file terkirim, `File Count` 2 |
| B | Sama, mode Compress | Satu `a.txt.zip` berisi kedua file |
| C | Sama, `/lcupload` Regular | Kedua file di `~/Downloads/Leecher`, `#LOCAL-MIRROR_COMPLETE` |
| D | `a.txt`, `tidak-ada.txt`, `b.txt`, Regular | `#TASK_STOPPED` (`The resource was not found.`), tidak ada file terkirim, `BOT_WORK` terhapus. Ini perilaku BUG-001, bukan bug baru |
| E | 100 link, Compress | Ringkasan sumber terpecah jadi 2 pesan, satu zip berisi 100 file |

Setelah batch-resilience, uji D harus mengirim `a.txt` dan `b.txt` (matriks uji nomor 1 di rencana itu). Ulangi A sampai C dan E sebagai uji regresi.

### 7.12 Regresi batch-resilience ✅

Matriks 20 skenario dijalankan sebelum merilis 0.2.0 dan semuanya lolos. Dua server uji dipakai: `http.server` di port 8000 untuk file biasa, dan server kecil di port 8001 untuk unduhan yang terputus dan yang lambat.

| Kelompok | Skenario |
|---|---|
| Batch dan kegagalan (10) | Link 404 di tengah dan di posisi pertama, semua link gagal, baris bukan link, Mega/Terabox, Drive tanpa token, YouTube tidak valid, pesan Telegram tanpa media, unduhan terputus di tengah (`/putus.bin`) |
| Mode lain (5) | Compress dengan satu link gagal, Extract, `/lcupload`, `/drupload`, `/ytupload` |
| Nama kustom (2) | Dua file dengan satu nama (dilewati dengan peringatan), satu file dengan satu nama |
| Cancel (3) | Saat `DOWNLOADING`, saat `UPLOADING`, dan task baru sesudahnya |

Server port 8001 (simpan sebagai `/tmp/test_server.py`, jalankan di terminal terpisah):

    import time
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            slow = self.path.startswith("/lambat")
            size = 200_000_000 if slow else 50_000_000
            self.send_response(200)
            self.send_header("Content-Length", str(size))
            self.end_headers()
            try:
                if slow:
                    for _ in range(2000):
                        self.wfile.write(b"x" * 100_000)
                        self.wfile.flush()
                        time.sleep(0.05)
                else:
                    self.wfile.write(b"x" * 1_000_000)
            except (BrokenPipeError, ConnectionResetError):
                pass


    ThreadingHTTPServer(("127.0.0.1", 8001), H).serve_forever()

`/putus.bin` menjanjikan 50 MB tetapi berhenti setelah 1 MB: link harus ditandai gagal dan tidak ada file sisa di hasil. `/lambat.bin` mengalir sekitar 2 MB per detik selama sekitar 100 detik, dipakai untuk menguji Cancel saat status `DOWNLOADING`; sesudahnya `pgrep -a aria2c` harus kosong.


### 7.13 Nama kustom per link ✅

Selain `a.txt` dan `b.txt` dari 7.2, buat fixture HLS (satu playlist disalin tiga kali, segmennya dipakai bersama):

```fish
pushd /tmp/leech-fixtures
ffmpeg -y -loglevel error -f lavfi -i testsrc=duration=6:size=320x240:rate=25 -c:v libx264 -pix_fmt yuv420p -hls_time 2 -hls_playlist_type vod -hls_segment_filename '/tmp/leech-fixtures/ep%d.ts' /tmp/leech-fixtures/ep.m3u8
cp ep.m3u8 ep1.m3u8; cp ep.m3u8 ep2.m3u8; cp ep.m3u8 ep3.m3u8
popd
```

### 7.14 Tanpa shell di `converters.py` ✅

Fixture tambahan di `/tmp/leech-fixtures` (nama sengaja memuat spasi dan tanda kutip):

```fish
pushd /tmp/leech-fixtures
cp a.txt "it's a.txt"
cp clip.mov "clip's.mov"
cp clip_big.mp4 "big's clip.mp4"
7z a -tzip -p'pa ss"x' enc.zip a.txt b.txt
popd
```

Uji F butuh batas split diturunkan sementara (`SPLIT_SIZE_MB = 2`), **jangan di-commit**; kembalikan dengan `git checkout -- telegram_leecher/utility/constants.py`. Setelah tiap uji, `pgrep -a aria2c; pgrep -a ffmpeg` harus kosong.

| Uji | Input | Hasil |
|---|---|---|
| A | Compress, `a.txt`, `[a$(echo PWNED >&2)b]` | Tidak ada `PWNED` di terminal; arsip bernama literal `a$(echo PWNED >&2)b.zip` berisi `a.txt`. Sebelum perbaikan: `PWNED` muncul dua kali, zip gagal, `0 Files` |
| B | Compress, `a.txt`, `{pa ss"x}` | Arsip terkirim; `7z x -p'pa ss"x'` membukanya |
| C | Extract, `enc.zip`, `(pa ss"x)` | Dua file, `a.txt` dan `b.txt` |
| D | Regular dengan Convert, `clip%27s.mov` | `clip's.mp4`, bisa diputar |
| E | Regular, `it%27s%20a.txt` | Terkirim dengan nama `it's a.txt` |
| F | Split video, `big%27s%20clip.mp4` | Beberapa `.partNNN.mp4`, bisa diputar |
| G | Regresi: 7.2 A–C, 7.6 A–B, 7.7 A–B | Sama seperti sebelumnya |
| H | `/drupload` Compress pada folder salinan | Isi zip utuh, folder asli tidak berubah |

Tambahan: `grep -n "shell=True" telegram_leecher/utility/converters.py` harus kosong.

Nama ditulis di baris `[ ]` di bawah link. Setelah tiap uji, `pgrep -a aria2c` harus kosong.

| Uji | Input | Hasil |
|---|---|---|
| A | `/tupload` Regular: `a.txt`, `b.txt`, `[satu.txt]`, `[dua.txt]` | Terkirim sebagai `satu.txt` dan `dua.txt` |
| B | Sama, nama `[satu]` dan `[dua]` | `satu.txt` dan `dua.txt` (ekstensi ditambahkan) |
| C | Tiga link, dua nama | Pesan penolakan, tidak ada task; kirim ulang yang benar, task jalan |
| D | `a.txt`, `b.txt`, `[satu]`, `[]` | `satu.txt` dan `b.txt` (nama asli) |
| E | `a.txt`, `tidak-ada.txt`, `b.txt` dengan tiga nama | Link 1 dan 3 bernama sesuai posisinya, link 2 tercatat gagal |
| F | Compress, dua link, dua nama | Peringatan di laporan akhir, zip bernama default |
| G | Regresi: satu link, `[foto-saya.jpg]` | Nama dipakai seperti sebelumnya |
| H | Regresi: dua link, satu nama, Regular | Nama dilewati dengan peringatan, kedua file utuh |
| I | `/ytupload`: `ep1.m3u8`, `ep2.m3u8`, `ep3.m3u8` dengan `[Secret teaching eps 01]` sampai `03` | Tiga file `.mp4` dengan nama itu, thumbnail dari videonya |
| J | Dua nama sama (`[x]`, `[x]`) | Yang kedua dilewati dengan peringatan, tidak menimpa |
| K | Cancel di tengah batch, lalu task baru tanpa nama | `#TASK_STOPPED`; status task baru tidak menampilkan nama lama |

### 7.15 Kegagalan alat eksternal (BUG-008) ✅

Zip, 7z, unrar, tar, dan ffmpeg (split) yang gagal harus menghentikan task dengan `#TASK_STOPPED`, bukan `#LEECH_COMPLETE` dengan 0 file. Isi `/tmp` hilang saat PC di-restart, jadi buat ulang semua fixture sebelum menguji:

```fish
mkdir -p /tmp/leech-fixtures
pushd /tmp/leech-fixtures
printf 'halo\n' > a.txt
printf 'dunia\n' > b.txt
zip -q test.zip a.txt b.txt
rm -f enc.zip
7z a -tzip -p'pa ss"x' enc.zip a.txt b.txt
ffmpeg -y -loglevel error -f lavfi -i testsrc=duration=5:size=640x360:rate=25 -f lavfi -i sine=frequency=440:duration=5 -c:v libx264 -c:a aac -shortest clip.mov
ffmpeg -y -loglevel error -f lavfi -i testsrc2=duration=20:size=640x360:rate=25 -vf noise=alls=40:allf=t -c:v libx264 -crf 23 -g 25 -pix_fmt yuv420p clip_big.mp4
head -c 6291456 /dev/urandom > big.bin
head -c 6291456 /dev/urandom > rusak.mp4
popd

mkdir -p ~/drtest/sub
cp /tmp/leech-fixtures/clip.mov ~/drtest/
cp /tmp/leech-fixtures/a.txt ~/drtest/sub/
find ~/drtest -type f | sort > /tmp/drtest.before

mkdir -p /tmp/nozip-bin
for t in bash dirname aria2c ffmpeg ffprobe 7z unrar tar git
    ln -sf (command -s $t) /tmp/nozip-bin/$t
end
```

Server HTTP lokal (terminal terpisah): `python3 -m http.server 8000 --bind 127.0.0.1 -d /tmp/leech-fixtures`.

Uji C butuh batas split diturunkan sementara, **jangan di-commit**:

```fish
sed -i 's/SPLIT_SIZE_MB = [0-9]*/SPLIT_SIZE_MB = 2/' telegram_leecher/utility/constants.py
```

Uji D dan E butuh bot yang dijalankan tanpa `zip` di PATH: `env PATH=/tmp/nozip-bin ./run.sh`. Untuk uji lainnya jalankan bot seperti biasa.

| Uji | Input | Hasil |
|---|---|---|
| A | Extract, `enc.zip`, `(salah)` | `#TASK_STOPPED`, `Reason » Processing Error: 7z failed with exit code 2.`; tidak ada `#LEECH_COMPLETE` dan tidak ada log `Error When Uploading`; `BOT_WORK` terhapus. Sebelum perbaikan: `#LEECH_COMPLETE` dengan 0 file |
| B | Extract, `enc.zip`, `(pa ss"x)` | Dua file, `a.txt` dan `b.txt` (regresi, sandi benar) |
| C | Regular, `rusak.mp4`, batas split 2 MB | `#TASK_STOPPED` dengan `ffmpeg failed with exit code ...`; tidak ada bagian `.part` yang terkirim |
| D | Compress, `a.txt`, bot tanpa `zip` | `#TASK_STOPPED`, `zip could not be started. Is it installed?` |
| E | `/drupload` Compress pada `~/drtest`, bot tanpa `zip` | Gagal dengan alasan yang sama; folder asli utuh (`find ~/drtest -type f \| sort \| diff - /tmp/drtest.before`) |
| F | Cancel saat `ZIPPING` (`big.bin`, batas split normal) | Hanya satu `#TASK_STOPPED` (`User Cancelled !`), tanpa pesan kedua |
| G | Regresi: 7.2 A sampai C, 7.6 A dan B, 7.7 A dan B, 7.9, 7.10 | Sama seperti sebelumnya |

Setelah uji, kembalikan batas split dan pastikan tidak ada proses sisa:

```fish
git checkout -- telegram_leecher/utility/constants.py
grep -n "SPLIT_SIZE_MB =" telegram_leecher/utility/constants.py
pgrep -a aria2c; pgrep -a ffmpeg; pgrep -a zip; pgrep -a 7z
```

Uji A pertama kali menemukan celah di `Unzip_Handler`: `except Exception` menelan `TaskAbort`, sehingga task tetap berjalan dan meng-upload file 0 byte.

### 7.16 Docker ⏸

Ditunda sampai Docker dikerjakan (FEAT-003, setelah rilis 1.0.0). Rencana dan matriks 14 skenario ada di [plans/003_docker.md](plans/003_docker.md#matriks-uji-uji-716-di-002_testingmd).

Container tidak bisa memakai `127.0.0.1` milik host, jadi server uji harus bisa dijangkau dari container. Aktifkan baris `extra_hosts` di `compose.yaml` (dengan komentar "Hanya saat uji 7.16") selama uji, dan buat ulang fixture (isi `/tmp` hilang bila PC di-restart):

```fish
mkdir -p /tmp/leech-fixtures
pushd /tmp/leech-fixtures
printf 'halo\n' > a.txt
printf 'dunia\n' > b.txt
zip -q test.zip a.txt b.txt
ffmpeg -y -loglevel error -f lavfi -i testsrc=duration=5:size=640x360:rate=25 -f lavfi -i sine=frequency=440:duration=5 -c:v libx264 -c:a aac -shortest clip.mov
popd
python3 -m http.server 8000 --bind 0.0.0.0 -d /tmp/leech-fixtures
```

Dari container, link ujinya `http://host.docker.internal:8000/a.txt`. Server dibuka di semua antarmuka hanya selama uji; hentikan dengan Ctrl+C setelah selesai dan kembalikan `extra_hosts` jadi komentar. Setelah tiap uji, `docker top telegram-leecher` tidak boleh menampilkan `aria2c` atau `ffmpeg` sisa.

### 7.17 Status unduhan HLS (BUG-011) ✅

Stream HLS (m3u8) tidak punya `total_bytes`, hanya `total_bytes_estimate` dan jumlah fragmen. Status harus tetap menampilkan ukuran, persen, dan speed yang benar. Isi `/tmp` hilang saat PC di-restart, jadi buat ulang fixture (segmen dibuat besar dan lama supaya status sempat terlihat):

```fish
mkdir -p /tmp/leech-fixtures
pushd /tmp/leech-fixtures
ffmpeg -y -loglevel error -f lavfi -i testsrc2=duration=120:size=1280x720:rate=25 -vf noise=alls=40:allf=t -c:v libx264 -crf 20 -pix_fmt yuv420p -hls_time 2 -hls_playlist_type vod -hls_segment_filename '/tmp/leech-fixtures/big%d.ts' /tmp/leech-fixtures/big.m3u8
popd
python3 -m http.server 8000 --bind 127.0.0.1 -d /tmp/leech-fixtures
```

| Uji | Input | Hasil |
|---|---|---|
| A | `/ytupload` atau `/tupload`, `http://127.0.0.1:8000/big.m3u8`, Regular | `Total Size` terisi (`~...` bila berupa estimasi, atau `N fragments`), persen naik, `Speed` berakhiran `/s` |
| B | Sama, perhatikan persen sampai selesai | Persen tidak pernah melebihi 100 dan tidak ada error `Error Updating Status bar` di log |
| C | Regresi: video YouTube biasa (7.3) | `Total Size` berupa angka pasti tanpa `~`, persen normal |
| D | Regresi: 7.13 I (`ep1.m3u8` sampai `ep3.m3u8`) | Tiga file `.mp4` seperti sebelumnya |

Setelah uji, hentikan server dengan Ctrl+C dan pastikan `pgrep -a ffmpeg` kosong.

### 7.18 Cancel saat aria2c tidak mengeluarkan output (BUG-015) ✅

Magnet palsu (hash acak, tanpa peer) membuat aria2c diam, tanpa satu baris keluaran pun. Sebelum perbaikan, pembacaan keluaran yang sinkron membekukan event loop: Cancel tidak berefek dan bot baru bereaksi setelah Ctrl+C. Isi `/tmp` hilang saat PC di-restart, jadi buat ulang fixture dulu:

```fish
mkdir -p /tmp/leech-fixtures
printf 'halo\n' > /tmp/leech-fixtures/a.txt
printf 'dunia\n' > /tmp/leech-fixtures/b.txt
python3 -m http.server 8000 --bind 127.0.0.1 -d /tmp/leech-fixtures
```

Untuk uji D dan F, simpan server dari [7.12](#712-regresi-batch-resilience-) sebagai `/tmp/test_server.py` dan jalankan di terminal terpisah.

| Uji | Input | Hasil yang benar |
|---|---|---|
| A | `/tupload`, `magnet:?xt=urn:btih:0123456789abcdef0123456789abcdef01234567`, Regular, lalu **Cancel ❌** | `#TASK_STOPPED` dengan `User Cancelled !` langsung, tanpa Ctrl+C |
| B | Selagi magnet menunggu, kirim `/version` | Bot membalas |
| C | Setelah A, kirim `a.txt` | Task baru berjalan normal |
| D | `http://127.0.0.1:8001/lambat.bin`, Cancel saat `DOWNLOADING` | Seperti 7.10 |
| E | Regresi batch: `a.txt`, `tidak-ada.txt`, `b.txt` | Dua file terkirim, satu gagal (`The resource was not found.`) |
| F | Regresi: `http://127.0.0.1:8001/putus.bin` | Link gagal, tanpa file sisa |

Setelah tiap uji, `pgrep -a aria2c` harus kosong.

### 7.19 Antrean task (FEAT-011) ⏸

Ditunda sampai FEAT-011 dikerjakan (rilis MINOR berikutnya, 0.x.0). Matriks 21 skenario, termasuk `/queue`, `/cancel`, `/cancelall`, dan `/clearqueue`, ada di [plans/004_queue.md](plans/004_queue.md#matriks-uji-uji-719-di-002_testingmd).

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

Server port 8001 (`/lambat.bin`) disimpan sebagai `/tmp/test_server.py` dari skrip di [7.12](#712-regresi-batch-resilience-) dan dijalankan di terminal terpisah; skrip itu juga hilang bila PC di-restart. Setelah tiap uji, `pgrep -a aria2c; pgrep -a ffmpeg` harus kosong.

### 7.20 Path `/drupload` hilang sebelum task mulai (BUG-013) ✅

Bila folder sumber `/drupload` dihapus antara pengiriman path dan penekanan tombol mode, task harus berhenti dengan `#TASK_STOPPED`, bukan diam-diam dengan pesan `#STARTING_TASK` tertinggal. Isi `/tmp` hilang saat PC di-restart, jadi buat ulang fixture dulu:

```fish
mkdir -p /tmp/leech-fixtures
printf 'halo\n' > /tmp/leech-fixtures/a.txt
printf 'dunia\n' > /tmp/leech-fixtures/b.txt
python3 -m http.server 8000 --bind 127.0.0.1 -d /tmp/leech-fixtures
```

Untuk uji A, buat folder sumber (hapus sendiri saat prosedur menyuruh):

```fish
mkdir -p ~/drtest-hilang
printf 'halo\n' > ~/drtest-hilang/a.txt
```

| Uji | Input | Hasil yang benar |
|---|---|---|
| A | `/drupload`, kirim `~/drtest-hilang`, **hapus folder** (`rm -rf ~/drtest-hilang`), lalu tekan Regular | `#TASK_STOPPED`, `Reason » Processing Error: The provided directory path does not exist.`; pesan `#STARTING_TASK` hilang. Sebelum perbaikan: pesan itu tertinggal tanpa pemberitahuan |
| B | Setelah A, `/tupload` dengan `http://127.0.0.1:8000/a.txt`, Regular | Task baru berjalan normal |
| C | Regresi: 7.9 (Regular dan Compress), 7.15 A, 7.10 | Sama seperti sebelumnya |

Setelah tiap uji, `pgrep -a aria2c; pgrep -a ffmpeg` harus kosong, dan `grep -rn "TaskError" telegram_leecher/ --include="*.py"` harus kosong.

Catatan: log `Error Deleting Task Folder` boleh muncul di uji A bila `BOT_WORK` belum ada. Itu kosmetik, notifikasi tetap terkirim.

### 7.21 Sisa teks Colab (CHORE-004) ✅

Teks dan tombol milik proyek Colab asli sudah dihapus, dan teks `caution_msg` tetap tampil. Isi `/tmp` hilang saat PC di-restart, jadi buat ulang fixture dulu:

```fish
mkdir -p /tmp/leech-fixtures
printf 'halo\n' > /tmp/leech-fixtures/a.txt
python3 -m http.server 8000 --bind 127.0.0.1 -d /tmp/leech-fixtures
```

Untuk uji D, simpan server dari [7.12](#712-regresi-batch-resilience-) sebagai `/tmp/test_server.py` dan jalankan di terminal terpisah.

| Uji | Input | Hasil yang benar |
|---|---|---|
| A | `/start`, `/help` | Tanpa kata Colab dan tanpa `/colabxr`; `/start` punya satu tombol Repository, `/help` tanpa tombol |
| B | `/tupload`, `http://127.0.0.1:8000/a.txt`, Regular | Status berjudul `System Usage` dengan teks `caution_msg` di bawahnya; status akhir berjudul `Task Report` tanpa tombol |
| C | Log startup | `Bot Started !` diikuti versi |
| D | `http://127.0.0.1:8001/lambat.bin`, Cancel saat `DOWNLOADING` | `#TASK_STOPPED` tanpa tombol; `pgrep -a aria2c` kosong |
| E | `grep -rniI "colab" telegram_leecher/ --include="*.py"` | Kosong |

### 7.22 Batas path `/drupload` dan Disk Free (SEC-002, BUG-019) ✅

`/drupload` hanya menerima path yang ada di dalam folder home, dan `DISK Free` di status dibaca dari partisi folder home. Isi `/tmp` hilang saat PC di-restart, jadi buat ulang fixture dulu (`/tmp/luar-home` sengaja di luar home):

```fish
mkdir -p ~/drtest-uji/sub
printf 'halo\n' > ~/drtest-uji/sub/a.txt
find ~/drtest-uji -type f | sort > /tmp/drtest-uji.before
mkdir -p /tmp/luar-home
printf 'rahasia\n' > /tmp/luar-home/x.txt
ln -sfn /tmp/luar-home ~/tautan-keluar
echo ~/drtest-uji
```

| Uji | Input (`/drupload`, Regular) | Hasil yang benar |
|---|---|---|
| A | `/etc` | Balasan `Skipped 1 line(s)` dengan alasan `path is outside the home folder`; tidak ada task |
| B | `/tmp/luar-home` | Sama seperti A |
| C | `/home/<user>/tautan-keluar` (symlink ke luar home) | Ditolak dengan alasan yang sama |
| D | `/home/<user>/drtest-uji/../../../etc` | Ditolak (`..` di-resolve ke `/etc`) |
| E | `/home/<user>/drtest-uji` | Task jalan, `a.txt` terkirim; `find ~/drtest-uji -type f \| sort \| diff - /tmp/drtest-uji.before` kosong |
| F | Dua baris: `/home/<user>/drtest-uji` dan `/etc` | Satu pemberitahuan untuk `/etc`, task tetap jalan untuk path yang valid |
| G | Path home dihapus (`rm -rf ~/drtest-uji`) sebelum menekan mode | `#TASK_STOPPED`, `Reason » Processing Error: The provided directory path does not exist.` |
| H | Bandingkan `DISK Free` di pesan status dengan `df -h ~`, lalu `df -h /` | Angkanya sama dengan `df -h ~`; bila `/home` partisi terpisah, berbeda dari `df -h /` |
| I | Regresi: 7.9 (Regular dan Compress), 7.10, 7.20 | Sama seperti sebelumnya |

Setelah uji:

```fish
rm -rf ~/drtest-uji ~/tautan-keluar /tmp/luar-home /tmp/drtest-uji.before
pgrep -a aria2c; pgrep -a ffmpeg
git status --short
```

### 7.23 Header referer dan origin (FEAT-012)

Baris `referer:` dan `origin:` di bawah link dikirim sebagai header HTTP ke yt-dlp. Server uji di port 8003 membalas 403 kecuali `Referer` persis `https://contoh.test/` **dan** `Origin` persis `https://contoh.test`. Isi `/tmp` hilang saat PC di-restart, jadi buat ulang fixture dulu:

```fish
mkdir -p /tmp/leech-fixtures
pushd /tmp/leech-fixtures
ffmpeg -y -loglevel error -f lavfi -i testsrc=duration=6:size=320x240:rate=25 -c:v libx264 -pix_fmt yuv420p -hls_time 2 -hls_playlist_type vod -hls_segment_filename '/tmp/leech-fixtures/ep%d.ts' /tmp/leech-fixtures/ep.m3u8
popd
```

Simpan server ini sebagai `/tmp/test_header_server.py` dan jalankan di terminal terpisah (`python3 /tmp/test_header_server.py`):

    import functools
    from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer


    class H(SimpleHTTPRequestHandler):
        def do_GET(self):
            if (
                self.headers.get("Referer") != "https://contoh.test/"
                or self.headers.get("Origin") != "https://contoh.test"
            ):
                self.send_error(403, "bad referer or origin")
                return
            super().do_GET()


    handler = functools.partial(H, directory="/tmp/leech-fixtures")
    ThreadingHTTPServer(("127.0.0.1", 8003), handler).serve_forever()

Link uji: `http://127.0.0.1:8003/ep.m3u8`. Baris argumen ditulis di bawah link. Kecuali disebut lain, uji memakai `/ytupload` mode Regular.

| Uji | Input | Hasil yang benar |
|---|---|---|
| A | Link tanpa baris header | `#TASK_STOPPED` (satu-satunya link gagal) dengan alasan berisi `403`; tidak menggantung; `pgrep -a ffmpeg` kosong |
| B | Link, `referer: https://contoh.test/`, `origin: https://contoh.test` | `ep.mp4` terkirim, `File Count` 1; nama task bukan `UNKNOWN DOWNLOAD NAME` |
| C | Link, `origin: https://contoh.test/jalur/panjang`, `referer: https://contoh.test/` | Berhasil seperti B (path di `origin` dibuang) |
| D | Link, `Referrer: https://contoh.test/` dan `ORIGIN: https://contoh.test` | Berhasil seperti B (ejaan `referrer` dan huruf besar dikenali) |
| E | Link dan hanya `referer: https://contoh.test/` | Gagal 403 seperti A (server menuntut keduanya, jadi `origin` benar-benar dikirim terpisah) |
| F | Link, `referer: bukan-url` | Pesan `No task was started` yang menyebut baris `referer`; tidak ada task. Kirim ulang yang benar, task berjalan |
| G | Link, `[eps satu]`, `origin: https://contoh.test`, `referer: https://contoh.test/` (urutan bebas) | File bernama `eps satu.mp4`; nama dan header sama-sama terpakai |
| H | `/tupload` dengan link yang sama dan kedua header | Berhasil lewat jalur yt-dlp, `ep.mp4` terkirim |
| I | Setelah B, kirim task baru tanpa baris header | Gagal 403 seperti A; header task sebelumnya tidak terbawa |
| J | Regresi: 7.3 (YouTube), 7.13 I (`ep1.m3u8` sampai `ep3.m3u8` dengan tiga nama), 7.17 A | Sama seperti sebelumnya |

Tambahan: selama uji B, terminal bot tidak boleh memuat `contoh.test` (nilai header tidak dicatat ke log), dan `grep -n "http_headers" telegram_leecher/downlader/ytdl.py` harus menampilkan dua tempat (`YouTubeDL` dan `get_YT_Name`).

Setelah uji, hentikan server dengan Ctrl+C dan pastikan tidak ada proses sisa:

```fish
pgrep -a aria2c; pgrep -a ffmpeg
git status --short
```

### 7.24 Hanya satu prompt mode yang aktif (BUG-020)

Link atau media yang dikirim lagi sebelum memilih mode menggantikan yang sebelumnya. Isi `/tmp` hilang saat PC di-restart, jadi buat ulang fixture dulu:

```fish
mkdir -p /tmp/leech-fixtures
printf 'halo\n' > /tmp/leech-fixtures/a.txt
printf 'dunia\n' > /tmp/leech-fixtures/b.txt
python3 -m http.server 8000 --bind 127.0.0.1 -d /tmp/leech-fixtures
```

Link uji: `http://127.0.0.1:8000/a.txt` dan `.../b.txt`.

| Uji | Input | Hasil yang benar |
|---|---|---|
| A | `/tupload`, kirim link `a.txt`, lalu link `b.txt` sebelum menekan mode | Prompt pertama terhapus, tinggal satu prompt |
| B | Lanjutan A, tekan Regular | Satu task, hanya `b.txt` yang terkirim |
| C | `/tupload`, kirim link, lalu kirim file langsung ke bot | Prompt link diganti prompt media; hanya file itu yang diproses |
| D | `/tupload`, kirim file langsung, lalu link `a.txt` | Prompt media diganti prompt link; hanya `a.txt` yang diproses |
| E | Ketuk Regular dua kali secepat mungkin | Hanya satu task dan satu `#LEECH_COMPLETE` |
| F | Regresi: 7.2 A sampai C, 7.10, media langsung (FEAT-009) | Sama seperti sebelumnya |

Perintah baru (misalnya `/lcupload`) saat prompt mode masih terbuka belum menghapus prompt itu; itu BUG-007 dan bukan bagian uji ini. Setelah tiap uji, `pgrep -a aria2c` harus kosong.

### 7.25 Daftar ekstensi arsip dan video (CHORE-011) ✅

Regresi setelah daftar ekstensi disatukan. Isi `/tmp` hilang saat PC di-restart, jadi buat ulang fixture dulu:

```fish
mkdir -p /tmp/leech-fixtures
pushd /tmp/leech-fixtures
printf 'halo\n' > a.txt
printf 'dunia\n' > b.txt
rm -f test.zip vol.7z.*
zip -q test.zip a.txt b.txt
head -c 6291456 /dev/urandom > big.001
cp big.001 big.7z
head -c 5242880 /dev/urandom > isi.bin
7z a -mx=0 -v2m vol.7z isi.bin
ffmpeg -y -loglevel error -f lavfi -i testsrc=duration=5:size=640x360:rate=25 -c:v libx264 -pix_fmt yuv420p clip.mov
ffmpeg -y -loglevel error -i clip.mov -c copy clip.mp4
popd
python3 -m http.server 8000 --bind 127.0.0.1 -d /tmp/leech-fixtures
```

Turunkan batas split sementara, **jangan di-commit**:

```fish
sed -i 's/SPLIT_SIZE_MB = [0-9]*/SPLIT_SIZE_MB = 2/' telegram_leecher/utility/constants.py
```

| Uji | Input | Hasil yang benar |
|---|---|---|
| A | `big.001`, Regular | Zip split: `big.001.z01`, ..., `big.001.zip` |
| B | `big.7z`, Regular | Potongan mentah: `big.7z.001`, `.002`, `.003` |
| C | `test.zip`, Extract | `a.txt` dan `b.txt` |
| D | `vol.7z.001`, `.002`, `.003` (tiga link), Extract | `isi.bin`, dipecah lagi karena di atas 2 MB |
| E | `clip.mov` lalu `clip.mp4` (task terpisah), Regular, Convert Yes | `.mov` menjadi `.mp4`; `clip.mp4` tidak dikonversi |

Setelah uji:

```fish
git checkout -- telegram_leecher/utility/constants.py
grep -n "SPLIT_SIZE_MB =" telegram_leecher/utility/constants.py
pgrep -a aria2c; pgrep -a ffmpeg; pgrep -a zip; pgrep -a 7z
```

### 7.26 Konstanta di `constants.py` (CHORE-010) ✅

Regresi setelah batas dipindah; perilaku tidak boleh berubah. Isi `/tmp` hilang saat PC di-restart, jadi buat ulang fixture dulu:

```fish
mkdir -p /tmp/leech-fixtures
set nama (string repeat -n 80 a).txt
printf 'halo\n' > /tmp/leech-fixtures/$nama
printf 'halo\n' > /tmp/leech-fixtures/a.txt
head -c 6291456 /dev/urandom > /tmp/leech-fixtures/big.bin
echo "http://127.0.0.1:8000/$nama"
python3 -m http.server 8000 --bind 127.0.0.1 -d /tmp/leech-fixtures
```

Uji A butuh batas split diturunkan sementara, **jangan di-commit**:

```fish
sed -i 's/SPLIT_SIZE_MB = [0-9]*/SPLIT_SIZE_MB = 2/' telegram_leecher/utility/constants.py
```

| Uji | Input | Hasil yang benar |
|---|---|---|
| A | `big.bin`, Regular | Bagian `.z01`, `.z02`, `.zip` |
| B | Link bernama panjang (dicetak `echo` di atas), Regular | Nama file terkirim dipotong menjadi 60 karakter, ekstensi `.txt` tetap ada |
| C | 100 baris `http://127.0.0.1:8000/a.txt`, Compress | Ringkasan sumber terpecah menjadi 2 pesan |
| D | `/help`, tunggu | Balasan terhapus sendiri setelah sekitar 15 detik |

Setelah uji:

```fish
git checkout -- telegram_leecher/utility/constants.py
grep -n "SPLIT_SIZE_MB =" telegram_leecher/utility/constants.py
pgrep -a aria2c; pgrep -a zip
```

### 7.27 Fragmen yt-dlp yang gagal (BUG-021)

Fragmen yang tidak bisa diunduh tidak boleh dilewati diam-diam. Isi `/tmp` hilang saat PC di-restart, jadi buat ulang fixture dulu (playlist `ep.m3u8` dari 7.13 dan `big.m3u8` dari 7.17):

```fish
mkdir -p /tmp/leech-fixtures
pushd /tmp/leech-fixtures
ffmpeg -y -loglevel error -f lavfi -i testsrc=duration=6:size=320x240:rate=25 -c:v libx264 -pix_fmt yuv420p -hls_time 2 -hls_playlist_type vod -hls_segment_filename '/tmp/leech-fixtures/ep%d.ts' /tmp/leech-fixtures/ep.m3u8
popd
```

Simpan server ini sebagai `/tmp/test_frag_server.py` dan jalankan di terminal terpisah. `/ep1.ts` selalu 404 bila jalur diawali `/hilang/`, dan gagal dua kali dengan 503 lalu berhasil bila diawali `/goyah/`:

    import functools
    from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

    fails = {}


    class H(SimpleHTTPRequestHandler):
        def do_GET(self):
            path = self.path
            if path.startswith("/hilang/"):
                path = path[len("/hilang"):]
                if path.endswith("ep1.ts"):
                    self.send_error(404)
                    return
            elif path.startswith("/goyah/"):
                path = path[len("/goyah"):]
                if path.endswith("ep1.ts"):
                    fails["n"] = fails.get("n", 0) + 1
                    if fails["n"] <= 2:
                        self.send_error(503)
                        return
            self.path = path
            super().do_GET()


    handler = functools.partial(H, directory="/tmp/leech-fixtures")
    ThreadingHTTPServer(("127.0.0.1", 8004), handler).serve_forever()

Playlist memakai jalur relatif, jadi segmennya ikut diminta lewat awalan yang sama. Jalankan bot dengan `./run.sh 2>&1 | tee /tmp/leecher.log`.

| Uji | Input | Hasil yang benar |
|---|---|---|
| A | `/ytupload`, `http://127.0.0.1:8004/hilang/ep.m3u8`, Regular | Link gagal, `#TASK_STOPPED` dengan alasan yang menyebut fragmen; tidak ada file yang terunggah; tidak ada `.part-Frag*` tersisa; tidak menggantung |
| B | `/ytupload`, `http://127.0.0.1:8004/goyah/ep.m3u8`, Regular | Setelah dua kali 503 fragmen dicoba ulang dan `ep.mp4` terkirim utuh; durasi sama dengan `ffprobe` pada `ep.m3u8` asli |
| C | `big.m3u8` (7.17), matikan Wi-Fi sekitar 20 detik di tengah unduhan | Unduhan lanjut setelah koneksi kembali dan hasilnya utuh |
| D | Sama seperti C, tetapi putus lebih lama dari batas retry | Link gagal dengan alasan jelas, tanpa file sampah, tanpa status macet |
| E | Regresi: 7.13 I, 7.17 A, 7.3 | Sama seperti sebelumnya |

Tambahan: `grep -n "yt-dlp:" /tmp/leecher.log` harus menampilkan pesan yt-dlp, dan log tidak boleh memuat `__cf_bm` atau `Cookie`. Perilaku uji A (404 tidak dicoba ulang, lalu gagal) belum saya verifikasi di versi yt-dlp yang terpasang; kalau hasilnya berbeda, catat dan sesuaikan.

Setelah uji:

```fish
pgrep -a ffmpeg; pgrep -a aria2c
find ~/.local/share/telegram-leecher/BOT_WORK -name '*.part*'
git status --short
```
