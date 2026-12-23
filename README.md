# Telegram Leecher (lokal)

[![Lisensi: GPL-3.0](https://img.shields.io/badge/lisensi-GPL--3.0-blue.svg)](LICENSE)
![Python 3.12](https://img.shields.io/badge/python-3.12-3776AB.svg)
![Platform: Arch Linux](https://img.shields.io/badge/platform-Arch%20Linux-1793D1.svg)
[![Versi](https://img.shields.io/github/v/tag/SkaSka0/Telegram-Leecher?sort=semver&label=versi&color=green)](https://github.com/SkaSka0/Telegram-Leecher/tags)

Bot Telegram berbasis [Pyrofork](https://github.com/Mayuri-Chan/pyrofork) untuk memindahkan file dan folder dari berbagai sumber ke Telegram atau ke disk lokal. Proyek ini adalah fork dari [XronTrix10/Telegram-Leecher](https://github.com/XronTrix10/Telegram-Leecher) yang dikerjakan ulang agar berjalan di **PC Arch Linux** (bukan Google Colab), dengan perbaikan bug, batch yang tahan-gagal, dan dokumentasi yang disesuaikan dengan kode.

> Bot dirancang untuk **satu pemilik dan satu task dalam satu waktu**. Semua perintah hanya dibalas untuk akun `USER_ID`; akun lain diabaikan sepenuhnya.

## Fitur

- Unduh dari direct link, YouTube dan situs lain (yt-dlp), link pesan Telegram, Google Drive, dan magnet.
- Kirim file langsung ke bot (dokumen, video, audio, voice, foto) setelah `/tupload` atau `/lcupload` sebagai pengganti link; boleh beberapa sekaligus dan semua mode berlaku.
- Empat mode: **Regular**, **Compress** (zip), **Extract**, dan **UnDoubleZip** (ekstrak lalu zip ulang).
- Konversi video ke MP4/MKV (GPU NVIDIA dipakai bila ada, jika tidak CPU), thumbnail otomatis, dan pemecahan file di atas 1800 MB.
- Batch tahan-gagal: link bermasalah dilewati, sisanya tetap diproses, dan laporan akhir mencantumkan tiap link yang gagal beserta alasannya.
- Nama kustom per link (`[nama]`, satu per link, mode Regular), password zip `{...}`, dan password extract `(...)`.
- `/lcupload` menyalin hasil ke `~/Downloads/Leecher` tanpa mengunggah ke Telegram, dan `/drupload` mengunggah folder atau file lokal.
- Pengaturan lewat bot: Media/Document, opsi video, gaya caption, thumbnail, prefix, dan suffix.
- Kegagalan zip, 7z, unrar, tar, dan ffmpeg menghentikan task dengan alasan yang jelas, bukan dilaporkan selesai dengan 0 file.

## Sumber yang didukung

| Sumber | Catatan |
|---|---|
| Direct link | Lewat aria2 |
| YouTube dan situs lain | Lewat yt-dlp |
| Link pesan Telegram | Bot harus menjadi member chat itu |
| Google Drive | Butuh `token.pickle` ([docs/008_GDRIVE.md](docs/008_GDRIVE.md)); tanpa itu, link Drive dilewati |
| Magnet/torrent | Lewat aria2, tidak dijamin |
| Path lokal | Hanya `/drupload` |
| File media yang dikirim langsung | Setelah `/tupload` atau `/lcupload`, kirim file sebagai pengganti link. Foto terkompresi oleh Telegram; kirim sebagai file untuk kualitas asli |
| Mega, Terabox | **Tidak didukung** (sengaja dihapus) |

## Mulai cepat

Persyaratan: Arch Linux, Python 3.12 (lewat `uv`), bot dari [@BotFather](https://t.me/BotFather), dan kredensial API dari <https://my.telegram.org>. Contoh di bawah memakai **fish shell**.

```fish
sudo pacman -S --needed aria2 ffmpeg zip 7zip unrar base-devel git uv
git clone -b lokal https://github.com/SkaSka0/Telegram-Leecher.git
cd Telegram-Leecher
uv venv --python 3.12 .venv
uv pip install -r requirements.txt
```

Buat `credentials.json` di root repo (`API_ID`, `USER_ID`, `DUMP_ID` berupa angka, `DUMP_ID` diawali `-100`), lalu jalankan:

```fish
chmod 600 credentials.json
./run.sh
```

Bot harus menjadi admin di channel dump, dan Anda harus mengirim satu pesan manual di sana sebelum task pertama; tanpa itu bot gagal dengan `PEER_ID_INVALID`.

Daftar paket lengkap (termasuk yang opsional), isi `credentials.json`, lokasi data, dan cara memakai ada di **[docs/README.md](docs/README.md)**.

## Perintah

| Perintah | Fungsi |
|---|---|
| `/tupload` | Unduh dari link, unggah ke Telegram |
| `/ytupload` | Sama, tetapi semua link diproses yt-dlp |
| `/lcupload` | Unduh dari link, salin ke `~/Downloads/Leecher` |
| `/drupload` | Unggah folder atau file lokal (kirim path absolut di dalam folder home) |
| `/settings` | Pengaturan bot |
| `/version` | Versi dan metadata build (`./run.sh --version` tanpa menjalankan bot) |

Kirim sebuah gambar kapan saja untuk menjadikannya thumbnail.
Selama `/tupload` atau `/lcupload` menunggu sumber, gambar dianggap media, bukan thumbnail.

## Struktur proyek

```
README.md                  => Ringkasan proyek
LICENSE                    => GPL-3.0
requirements.txt           => Dependensi Python
run.sh                     => Menjalankan bot dengan Python dari .venv
custom_thmb.jpg            => Gambar hero cadangan
google_auth.py             => Skrip token Drive versi Colab (akan diganti, lihat docs/008_GDRIVE.md)

telegram_leecher/             => Paket bot
├── __init__.py            => Membaca credentials.json, membuat klien Pyrogram
├── __main__.py            => Titik masuk, handler perintah dan callback
├── _version.py            => Satu sumber nomor versi dan metadata build
├── downlader/             => Modul unduh
│   ├── aria2.py           => Direct link dan magnet (aria2c)
│   ├── gdrive.py          => File dan folder Google Drive
│   ├── manager.py         => Router unduhan dan isolasi kegagalan per link
│   ├── telegram.py        => File dari link pesan Telegram
│   └── ytdl.py            => YouTube dan situs lain (yt-dlp)
├── uploader/
│   └── telegram.py        => Unggah hasil ke Telegram
└── utility/
    ├── constants.py       => Batas tetap (split, Telegram, nama file, jeda)
    ├── converters.py      => Konversi video, zip, split, extract
    ├── errors.py          => LinkError dan TaskAbort
    ├── handler.py         => Leech, zip/unzip, laporan akhir, cancelTask
    ├── helper.py          => Status bar, deteksi link, thumbnail, utilitas
    ├── task_manager.py    => Alur utama satu task
    └── variables.py       => Variabel global, path, pengaturan, state

docs/                      => Dokumentasi lengkap
```

## Dokumentasi

Mulai dari [docs/README.md](docs/README.md) untuk instalasi, konfigurasi, dan cara memakai. Dokumen lain:

| Berkas | Isi |
|---|---|
| [docs/001_PROGRESS.md](docs/001_PROGRESS.md) | Status, urutan pengerjaan, hasil uji, langkah berikutnya |
| [docs/002_TESTING.md](docs/002_TESTING.md) | Prosedur uji fitur |
| [docs/003_TROUBLESHOOTING.md](docs/003_TROUBLESHOOTING.md) | Gejala error dan solusinya |
| [docs/004_ISSUES.md](docs/004_ISSUES.md) | Bug, fitur, dan perbaikan yang belum dikerjakan |
| [docs/006_CHANGELOG.md](docs/006_CHANGELOG.md) | Perubahan per versi |
| [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md) | Panduan berkontribusi |

## Berkontribusi

Kontribusi disambut: laporan bug, perbaikan, maupun fitur. Baca [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md) untuk alur kerja dan konvensi commit, dan lihat [docs/004_ISSUES.md](docs/004_ISSUES.md) untuk pekerjaan yang masih terbuka.

## Lisensi dan kredit

Dilisensikan di bawah [GNU General Public License v3.0](LICENSE).

Proyek ini turunan dari [XronTrix10/Telegram-Leecher](https://github.com/XronTrix10/Telegram-Leecher). Fork ini dipelihara secara mandiri dan memuat perbaikan bug, peningkatan, dan fitur tambahan, dengan lisensi GPL-3.0 asli tetap dipertahankan. Terima kasih kepada XronTrix10 atas proyek aslinya.

> **Peringatan:** mengunduh video YouTube tanpa izin pemiliknya dapat menimbulkan masalah hak cipta. Gunakan hanya untuk konten yang Anda berhak mengunduhnya. Versi Colab dari bot ini bertentangan dengan kebijakan Google Colab (terutama soal torrent dan layanan hosting file); fork ini ditujukan untuk dijalankan di perangkat milik sendiri.