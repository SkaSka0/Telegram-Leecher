# Telegram Leecher (lokal)

[![Lisensi: GPL-3.0](https://img.shields.io/badge/lisensi-GPL--3.0-blue.svg)](../LICENSE)
![Python 3.12](https://img.shields.io/badge/python-3.12-3776AB.svg)
![Platform: Arch Linux](https://img.shields.io/badge/platform-Arch%20Linux-1793D1.svg)
[![Versi](https://img.shields.io/github/v/tag/SkaSka0/Telegram-Leecher?sort=semver&label=versi&color=green)](https://github.com/SkaSka0/Telegram-Leecher/tags)

Bot Telegram berbasis [Pyrofork](https://github.com/Mayuri-Chan/pyrofork) untuk memindahkan file dan folder dari berbagai sumber ke Telegram atau ke disk lokal. Proyek ini adalah fork dari [XronTrix10/Telegram-Leecher](https://github.com/XronTrix10/Telegram-Leecher) yang dikerjakan ulang agar berjalan di **PC Arch Linux** (bukan Google Colab), dengan perbaikan bug, batch yang tahan-gagal, dan dokumentasi yang disesuaikan dengan kode.

> Bot dirancang untuk **satu pemilik dan satu task dalam satu waktu**. Semua perintah hanya dibalas untuk akun `USER_ID`; akun lain diabaikan sepenuhnya.

## Daftar isi

- [Fitur](#fitur)
- [Sumber yang didukung](#sumber-yang-didukung)
- [Persyaratan](#persyaratan)
- [Instalasi](#instalasi)
- [Konfigurasi](#konfigurasi)
- [Menjalankan](#menjalankan)
- [Cara memakai](#cara-memakai)
- [Struktur proyek](#struktur-proyek)
- [Dokumentasi lain](#dokumentasi-lain)
- [Berkontribusi](#berkontribusi)
- [Lisensi dan kredit](#lisensi-dan-kredit)

## Fitur

- Unduh dari direct link, YouTube dan situs lain (yt-dlp), link pesan Telegram, Google Drive, dan magnet.
- Empat mode pemrosesan: **Regular**, **Compress** (zip), **Extract**, dan **UnDoubleZip** (ekstrak lalu zip ulang).
- Konversi video ke MP4/MKV (GPU NVIDIA otomatis dipakai bila ada, jika tidak CPU), pembuatan thumbnail otomatis, dan pemecahan file di atas batas ukuran Telegram.
- Batch tahan-gagal: satu link bermasalah dilewati, sisanya tetap diproses, dan laporan akhir mencantumkan setiap link yang gagal beserta alasannya.
- Nama kustom per link: satu baris `[nama]` per link, dipasangkan menurut urutan (mode Regular).
- `/lcupload` menyalin hasil ke `~/Downloads/Leecher` tanpa mengunggah ke Telegram, dan `/drupload` mengunggah folder atau file lokal.
- Pengaturan lewat bot: Media/Document, opsi video, gaya caption, thumbnail, prefix, dan suffix.
- Nomor versi dan metadata build lewat `/version` atau `./run.sh --version`.

## Sumber yang didukung

| Sumber | Catatan |
|---|---|
| Direct link | Lewat aria2 |
| YouTube (`youtube.com`, `youtu.be`) | Lewat yt-dlp. Nama file hasil berupa ID video; tambahkan `[nama.mp4]` untuk nama lain |
| Link pesan Telegram (`t.me/c/...`) | Bot harus menjadi member chat itu |
| Google Drive | Butuh `token.pickle` ([008_GDRIVE.md](008_GDRIVE.md)) |
| Magnet/torrent | Lewat aria2, tidak dijamin |
| Path lokal | Hanya `/drupload` |
| Mega, Terabox | **Tidak didukung** (dihapus) |
| File media yang dikirim langsung | Setelah /tupload atau /lcupload, kirim file (dokumen, video, audio, voice, foto) sebagai pengganti link; boleh beberapa sekaligus. Foto terkompresi, kirim sebagai file untuk kualitas asli |
| HLS (`.m3u8`) | Lewat yt-dlp di `/tupload` dan `/lcupload`; dikenali dari ekstensi `.m3u8` di path URL |

## Persyaratan

- Arch Linux (perintah di bawah memakai `pacman` dan kompatibel dengan **fish shell**)
- Python 3.12 (dipasang lewat `uv`, bukan Python sistem)
- Akun Telegram, bot dari [@BotFather](https://t.me/BotFather), dan kredensial API dari <https://my.telegram.org>

### Paket sistem

| Paket pacman | Perintah yang dipakai | Dipakai untuk |
|---|---|---|
| `aria2` | `aria2c` | Unduh direct link dan magnet; juga gambar hero tiap task |
| `ffmpeg` | `ffmpeg`, `ffprobe` | Konversi video, split video, baca bitrate |
| `zip` | `zip` | Mode Compress tanpa password |
| `7zip` | `7z` | Compress dengan password, Extract (`.7z`, `.zip`, `.001`, `.z01`) |
| `unrar` | `unrar` | Extract arsip `.rar` |
| `git` | `git` | Clone repo dan commit |
| `base-devel` | `gcc`, `make` | Build `tgcrypto` saat instalasi dependensi |
| `uv` | `uv` | Membuat venv Python 3.12 dan memasang dependensi |

`tar` dan `gzip` (untuk `.tar` dan `.gz`) sudah termasuk paket dasar Arch.

Paket opsional:

| Paket pacman | Dipakai untuk | Bila tidak dipasang |
|---|---|---|
| `deno` (atau `nodejs`) | Runtime JavaScript yang dibutuhkan yt-dlp untuk YouTube | YouTube gagal dengan "no JS runtime" |
| `nvidia-utils` | `nvidia-smi`; konversi video lewat GPU (`h264_nvenc`) | Bot otomatis memakai CPU (`libx264`) |

Tidak diperlukan: `megatools` (integrasi Mega dihapus), `ffmpeg` versi GPU khusus, Docker, dan `p7zip` (di Arch sekarang diganti `7zip`).

## Instalasi

### 1. Pasang paket sistem

```fish
sudo pacman -S --needed aria2 ffmpeg zip 7zip unrar base-devel git uv
sudo pacman -S --needed deno            # opsional, untuk YouTube
sudo pacman -S --needed nvidia-utils    # opsional, hanya bila punya GPU NVIDIA
```

Sinkronkan jam sistem agar tidak muncul error `msg_id is too low/high` dari Telegram:

```fish
timedatectl set-ntp true
```

Pastikan tidak ada konfigurasi aria2 pribadi yang berisi `daemon=true` (`~/.aria2/aria2.conf` atau `~/.config/aria2/aria2.conf`). Gejalanya ada di [003_TROUBLESHOOTING.md](003_TROUBLESHOOTING.md).

Verifikasi; semua baris wajib harus berawalan `ok`:

```fish
for t in aria2c ffmpeg ffprobe zip 7z unrar tar git uv gcc make
    if type -q $t
        echo "ok       $t"
    else
        echo "MISSING  $t"
    end
end
for t in deno nvidia-smi
    if type -q $t
        echo "ok       $t (opsional)"
    else
        echo "absen    $t (opsional)"
    end
end
```

### 2. Clone dan pasang dependensi Python

```fish
mkdir -p ~/Projects; and cd ~/Projects
git clone -b lokal https://github.com/SkaSka0/Telegram-Leecher.git
cd Telegram-Leecher
uv venv --python 3.12 .venv
uv pip install -r requirements.txt
```

Branch `lokal` adalah branch kerja dan sudah memuat seluruh perubahan dari versi Colab. Branch `main` tetap sebagai cadangan versi Colab; bila Anda mengerjakan dari `main`, terapkan dulu patch di [007_PATCHES.md](007_PATCHES.md).

Aktivasi venv di fish dengan `source .venv/bin/activate.fish`, atau panggil `.venv/bin/python` langsung (lebih aman). Bila `python` biasa menghasilkan `ModuleNotFoundError: uvloop`, venv belum aktif.

Cek bahwa dependensi lengkap (butuh `credentials.json`, lihat bagian berikut):

```fish
.venv/bin/python -c 'import telegram_leecher.downlader.manager; print("import OK")'
```

## Konfigurasi

### Kredensial Telegram

Siapkan lima nilai:

| Kunci | Sumber |
|---|---|
| `API_ID`, `API_HASH` | <https://my.telegram.org> |
| `BOT_TOKEN` | [@BotFather](https://t.me/BotFather) |
| `USER_ID` | ID akun Telegram Anda (satu-satunya akun yang dilayani bot) |
| `DUMP_ID` | ID channel/grup dump, lengkap diawali `-100` |

Bot harus menjadi **admin** di channel dump, dan Anda harus **mengirim satu pesan manual** di sana sebelum task pertama. Tanpa itu Pyrogram tidak bisa me-resolve peer dan bot gagal dengan `PEER_ID_INVALID`.

Buat `credentials.json` di root repo lewat editor (`API_ID`, `USER_ID`, `DUMP_ID` berupa **angka**):

```json
{
    "API_ID": 123456,
    "API_HASH": "isi_api_hash",
    "BOT_TOKEN": "isi_bot_token",
    "USER_ID": 123456789,
    "DUMP_ID": -1001234567890
}
```

```fish
chmod 600 credentials.json
```

`credentials.json`, `token.pickle`, `client_secret.json`, `.venv/`, dan thumbnail pengguna sudah ada di `.gitignore`. Jangan pernah meng-commit file kredensial maupun `my_bot.session*`.

Verifikasi tanpa mencetak rahasia:

```fish
python -c 'import json; c=json.load(open("credentials.json")); print({k: type(c.get(k)).__name__ for k in ["API_ID","API_HASH","BOT_TOKEN","USER_ID","DUMP_ID"]}); print(str(c["DUMP_ID"]).startswith("-100"))'
git check-ignore -v credentials.json .venv
```

Hasil yang benar: tipe `int`, `str`, `str`, `int`, `int`, lalu `True`.

### Lokasi data

| Apa | Lokasi |
|---|---|
| Repo | `~/Projects/Telegram-Leecher` |
| Folder kerja dan token Drive | `~/.local/share/telegram-leecher/` |
| Hasil `/lcupload` | `~/Downloads/Leecher` |

```fish
mkdir -p ~/.local/share/telegram-leecher ~/Downloads/Leecher
```

> **Peringatan:** `~/.local/share/telegram-leecher/BOT_WORK` **dihapus total** di awal setiap task dan saat task dibatalkan. Jangan mengarahkannya ke folder yang berisi data penting.

## Menjalankan

Pastikan runtime Colab lama sudah dihentikan; dua instance dengan token yang sama saling berebut update.

```fish
./run.sh
```

Opsi `./run.sh --version` mencetak versi tanpa menjalankan bot dan tanpa butuh `credentials.json`.

Log yang sehat berisi `Bot Started !` diikuti nomor versi, dan `Started 16 HandlerTasks` (16 adalah worker dispatcher Pyrogram, bukan jumlah handler kita). Uji dari akun owner dengan `/start`, `/settings`, `/help`, dan `/version`. Dari akun lain, bot **tidak boleh membalas sama sekali**.

### Menjalankan dengan Docker

Direncanakan setelah rilis 1.0.0 ([FEAT-003](004_ISSUES.md)); **belum tersedia**. Rencana dan draf berkasnya ada di [plans/003_docker.md](plans/003_docker.md). Sampai saat itu, jalankan bot dengan `./run.sh`.

## Cara memakai

### Perintah

```markdown
start - Cek bot hidup 
tupload - Download dari link, lalu upload ke Telegram (channel dump) 
ytupload - Seperti /tupload, tetapi semua link diproses yt-dlp 
lcupload - Download dari link, lalu salin ke ~/Downloads/Leecher (tidak diupload ke Telegram) 
drupload - Upload folder atau file lokal ke Telegram. Kirim path absolut di dalam folder home (misalnya /home/<user>/folder); path di luar home ditolak 
settings - Pengaturan: Media/Document, video (convert, split, format, kualitas), caption, thumbnail, prefix, suffix 
setname - Set Nama file, lihat catatan di bawah 
unzipaswd - Set Unzip password, lihat catatan di bawah
zipaswd - Set Zip password, lihat catatan di bawah
version - Versi, build, versi Python, pyrofork, yt-dlp 
help - Daftar bantuan 
```

Kirim sebuah **gambar** kapan saja untuk menjadikannya thumbnail.

### Alur satu task

1. Kirim perintah (`/tupload`, dst.).
2. Kirim link, satu per baris (atau path untuk `/drupload`).
3. Pilih mode: **Regular** (unggah apa adanya), **Compress** (zip), **Extract** (ekstrak dulu), **UnDoubleZip** (ekstrak lalu zip ulang).

Mengirim link atau media lagi sebelum memilih mode menggantikan yang sebelumnya; hanya prompt terbaru yang berlaku.

```markdown
Bila alat pemrosesan (`zip`, `7z`, `unrar`, `tar`, `ffmpeg`) gagal, misalnya karena password arsip salah, task dihentikan dengan `#TASK_STOPPED` dan alasannya, bukan dilaporkan selesai dengan 0 file.
```

### Nama file kustom dan password

Argumen ditulis di **baris paling bawah** pesan, setelah semua link, dalam urutan bebas. Tidak ada batas jumlah baris.

| Awal baris | Fungsi |
|---|---|
| `[nama]` | Nama file kustom: satu untuk seluruh task, atau satu per link |
| `{password}` | Password untuk membuat zip |
| `(password)` | Password untuk membuka arsip |
| `referer: URL` | Header `Referer` untuk unduhan yt-dlp (juga `referrer:`). Berlaku untuk seluruh task |
| `origin: URL` | Header `Origin` untuk unduhan yt-dlp. Path dibuang, tinggal `scheme://host` |

Nama harus **di dalam kurung siku**. Tanpa kurung, baris itu dianggap link lain.

#### Satu nama untuk seluruh task

Tulis satu baris `[nama]` saja:

```
https://raw.githubusercontent.com/SkaSka0/Telegram-Leecher/main/custom_thmb.jpg
[foto-saya.jpg]
```

- Mode Regular: **sertakan ekstensi** (`[video-saya.mp4]`). Nama hanya diterapkan bila hasil unduhan tepat **satu file**; bila lebih, nama dilewati, file tetap bernama asli, dan laporan akhir memberi peringatan.
- Mode Compress: tulis nama **tanpa** `.zip` (`[arsip-saya]`), karena `.zip` ditambahkan otomatis. Nama itu menjadi nama arsip.

#### Satu nama per link

Tulis dua baris `[nama]` atau lebih. Nama ke-N dipasangkan dengan link ke-N:

```
https://contoh.com/ep1.m3u8
https://contoh.com/ep2.m3u8
https://contoh.com/ep3.m3u8
[Secret teaching eps 01]
[Secret teaching eps 02]
[Secret teaching eps 03]
```

- Jumlah `[nama]` harus sama dengan jumlah link. Bila berbeda, pesan ditolak, tidak ada task yang dimulai, dan Anda bisa langsung mengirim ulang.
- Pasangan ditentukan oleh **posisi di pesan**. Link yang gagal tidak menggeser nama link lain. Baris yang dilewati di awal (bukan link, Mega/Terabox, Drive tanpa token) membawa namanya ikut hilang.
- `[]` kosong mempertahankan nama asli link itu.
- Nama tanpa ekstensi diberi ekstensi file asli (`[eps 01]` menjadi `eps 01.mp4`). Nama yang sudah berakhir dengan ekstensi file asli tidak ditambah lagi, jadi `[x.mkv]` pada file `.mp4` menjadi `x.mkv.mp4`.
- Karakter `/` dalam nama diganti `-`.
- Nama yang bentrok dengan file yang sudah ada tidak menimpa; nama itu dilewati dengan peringatan.
- Link yang menghasilkan lebih dari satu file (playlist, folder Drive) tidak dinamai; filenya tetap bernama asli dan laporan akhir memberi peringatan.
- Hanya berlaku di mode **Regular** (termasuk `/lcupload`). Di Compress, Extract, dan UnDoubleZip nama per link diabaikan dengan peringatan; pakai satu nama saja. `/drupload` menerima satu `[nama]` paling banyak.
- Pesan status menampilkan nama per link untuk unduhan aria2, yt-dlp, dan Telegram. Google Drive masih menampilkan nama task.

### Catatan `/setname`, `/zipaswd`, `/unzipaswd`

Setiap kali Anda mengirim link, bot **mengosongkan** nama kustom dan kedua password. Jadi ketiga perintah itu hanya berlaku bila dikirim **setelah** link dan **sebelum** menekan tombol mode. Cara kurung (`[ ]`, `{ }`, `( )`) di atas lebih sederhana dan lebih aman.

### Banyak link sekaligus

- Link yang gagal atau tidak valid **dilewati**, sisanya tetap diproses. Task dibatalkan hanya bila semua link gagal, disk penuh, atau Anda menekan Cancel.
- Baris yang bukan link, link Mega/Terabox, dan link Google Drive (selama `token.pickle` belum ada) dilewati di awal dengan satu pesan pemberitahuan. Bila tidak ada baris valid, task tidak dimulai dan Anda bisa langsung mengirim ulang.
- Di akhir, `#LEECH_COMPLETE` memuat baris `⚠️ Failed » N link(s)`, dan pesan terpisah (di dump dan chat bot) berisi tiap link yang gagal beserta alasannya.
- File parsial dari link yang gagal dibersihkan dan tidak ikut terkirim.

### Perilaku normal (bukan bug)

- `BOT_WORK` **tidak** dihapus setelah task sukses. Isinya dibersihkan sebagian, dan folder ini dihapus total di awal task berikutnya atau saat task dibatalkan. `Hero.jpg` di dalamnya selalu di-overwrite, jadi tidak menumpuk.
- Potongan hasil split video tidak persis seukuran batas, karena pemotongan `-c copy` hanya bisa jatuh di keyframe.
- `/drupload` mode Regular tidak mengonversi video; file asli di folder Anda tidak disentuh.
- Arsip hasil Compress berisi folder dengan nama file di dalamnya (misalnya `a.txt/a.txt`); itu bawaan cara bot mengarsipkan.
- Pada unduhan streaming (m3u8/HLS), `Total Size` berawalan `~` karena itu perkiraan dari yt-dlp, dan angkanya bisa naik-turun di awal sampai beberapa puluh fragmen masuk. Bila yt-dlp tidak punya perkiraan sama sekali, yang tampil jumlah fragmen (misalnya `312 fragments`). Untuk format `video+audio`, angka reset saat pindah dari video ke audio.
- Link magnet tanpa peer tidak menampilkan progres: status tertahan di `Getting Download Info` sampai ada peer atau sampai Anda menekan Cancel (langsung berhenti).
- `/drupload` hanya menerima path di dalam folder home. Path di luar home (termasuk symlink di dalam home yang menunjuk ke luar, dan path dengan `..` yang keluar dari home) dilewati dengan pemberitahuan `path is outside the home folder`. Tilde (`~`) tidak dikenali; kirim path absolut.
- `DISK Free` di status menunjukkan ruang kosong partisi tempat folder home berada.
- Unduhan streaming (HLS) yang koneksinya putus mencoba ulang tiap fragmen. Bila tetap gagal, link ditandai gagal di laporan akhir; bot tidak mengunggah video yang berlubang. Untuk unduhan yang sangat panjang, pastikan koneksi stabil.

## Struktur proyek

```markdown
README.md                        => Ringkasan proyek
LICENSE                          => GPL-3.0
requirements.txt                 => Dependensi Python
run.sh                           => Menjalankan bot dengan Python dari .venv
custom_thmb.jpg                  => Gambar hero cadangan

telegram_leecher/                   => Paket bot
├── __init__.py                  => Membaca credentials.json, membuat klien Pyrogram
├── __main__.py                  => Titik masuk, handler perintah dan callback
├── _version.py                  => Satu sumber nomor versi dan metadata build
├── downlader/                   => Modul unduh
│   ├── aria2.py                 => Direct link dan magnet (aria2c)
│   ├── gdrive.py                => File dan folder Google Drive
│   ├── manager.py               => Router unduhan dan isolasi kegagalan per link
│   ├── telegram.py              => File dari link pesan Telegram
│   └── ytdl.py                  => YouTube dan situs lain (yt-dlp)
├── uploader/
│   └── telegram.py              => Unggah hasil ke Telegram
└── utility/
    ├── constants.py             => Batas tetap (split, Telegram, nama file, jeda)
    ├── converters.py            => Konversi video, zip, split, extract
    ├── errors.py                => LinkError dan TaskAbort
    ├── handler.py               => Leech, zip/unzip, laporan akhir, cancelTask
    ├── helper.py                => Status bar, deteksi link, thumbnail, utilitas
    ├── task_manager.py          => Alur utama satu task
    └── variables.py             => Variabel global, path, pengaturan, state

docs/                            => Dokumentasi (berkas ini dan lainnya)
```

## Dokumentasi lain

| Berkas | Isi | Kapan dibaca |
|---|---|---|
| [001_PROGRESS.md](001_PROGRESS.md) | Status, urutan pengerjaan, hasil uji, langkah berikutnya, log keputusan | **Mulai dari sini bila melanjutkan pekerjaan** |
| [002_TESTING.md](002_TESTING.md) | Prosedur uji fitur dengan file uji lokal | Menguji setelah perubahan |
| [003_TROUBLESHOOTING.md](003_TROUBLESHOOTING.md) | Gejala dan solusinya | Ada error |
| [004_ISSUES.md](004_ISSUES.md) | Pelacak tunggal bug, fitur, dan perbaikan yang belum dikerjakan | Memilih pekerjaan berikutnya |
| [005_VERSIONING.md](005_VERSIONING.md) | Aturan penomoran `MAJOR.MINOR.PATCH`, cara merilis, cara melihat versi | Sebelum merilis versi baru |
| [006_CHANGELOG.md](006_CHANGELOG.md) | Ringkasan fitur dan perbaikan per versi | Mengecek apa yang berubah |
| [007_PATCHES.md](007_PATCHES.md) | Semua perubahan kode dari versi Colab, lengkap dengan commit | Mengerjakan dari branch `main`, atau memahami kenapa kode berbeda |
| [008_GDRIVE.md](008_GDRIVE.md) | Token Google Drive (ditunda) | Kalau butuh download dari Drive |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Panduan berkontribusi | Sebelum mengirim perubahan |
| [plans/001_batch-resilience.md](plans/001_batch-resilience.md) | Rencana batch tahan-gagal (selesai di 0.2.0) | Memahami desain penanganan error |
| [plans/002_refactor-roadmap.md](plans/002_refactor-roadmap.md) | Alasan dan urutan refactor | Sebelum mulai refactor |
| [plans/003_docker.md](plans/003_docker.md) | Rencana menjalankan bot dengan Docker (setelah 1.0.0) | Sebelum mengerjakan FEAT-003 |
| [plans/004_queue.md](plans/004_queue.md) | Rencana antrean task (Draft, Job, runner) | Sebelum mengerjakan FEAT-011 |

## Berkontribusi

Kontribusi sangat disambut, baik berupa laporan bug, perbaikan, maupun fitur. Baca [CONTRIBUTING.md](CONTRIBUTING.md) untuk alur kerja, konvensi commit, dan daftar periksa sebelum mengirim perubahan. Pekerjaan yang masih terbuka ada di [004_ISSUES.md](004_ISSUES.md).

## Lisensi dan kredit

Dilisensikan di bawah [GNU General Public License v3.0](../LICENSE).

Proyek ini turunan dari [XronTrix10/Telegram-Leecher](https://github.com/XronTrix10/Telegram-Leecher). Terima kasih kepada XronTrix10 atas proyek aslinya.

> **Peringatan:** mengunduh video YouTube tanpa izin pemiliknya dapat menimbulkan masalah hak cipta. Gunakan dengan bijak dan hanya untuk konten yang Anda berhak mengunduhnya. Versi Colab dari bot ini bertentangan dengan kebijakan Google Colab (terutama soal torrent dan layanan hosting file); fork ini ditujukan untuk dijalankan di perangkat milik sendiri.
