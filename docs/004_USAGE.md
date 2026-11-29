# Cara Memakai Bot

Semua perintah hanya dibalas untuk akun owner (`USER_ID` di `credentials.json`); akun lain diabaikan.

## Perintah

| Perintah | Fungsi |
|---|---|
| `/start` | Cek bot hidup |
| `/tupload` | Download dari link, lalu upload ke Telegram (channel dump) |
| `/ytupload` | Seperti `/tupload`, tetapi semua link diproses yt-dlp |
| `/lcupload` | Download dari link, lalu salin ke `~/Downloads/Leecher` (tidak diupload ke Telegram) |
| `/drupload` | Upload folder atau file **lokal** ke Telegram (kirim path absolut, misalnya `/mnt/data/folder`) |
| `/settings` | Pengaturan: Media/Document, video (convert, split, format, kualitas), caption, thumbnail, prefix, suffix |
| `/setname`, `/zipaswd`, `/unzipaswd` | Nama file dan password; lihat catatan di bawah |
| `/help` | Daftar bantuan |

Kirim sebuah **gambar** kapan saja untuk menjadikannya thumbnail.

## Alur satu task

1. Kirim perintah (`/tupload`, dst.).
2. Kirim link, satu per baris (atau path untuk `/drupload`).
3. Pilih mode: **Regular** (unggah apa adanya), **Compress** (zip), **Extract** (ekstrak dulu), **UnDoubleZip** (ekstrak lalu zip ulang).

## Nama file kustom dan password

Argumen ditulis di **baris paling bawah** pesan (maksimal tiga, urutan bebas), masing-masing satu baris:

| Awal baris | Fungsi |
|---|---|
| `[nama]` | Nama file kustom |
| `{password}` | Password untuk membuat zip |
| `(password)` | Password untuk membuka arsip |

Contoh:

```
https://raw.githubusercontent.com/SkaSka0/Telegram-Leecher/main/custom_thmb.jpg
[foto-saya.jpg]
```

Aturan:

- Nama harus **di dalam kurung siku**. Tanpa kurung, baris itu dianggap link lain.
- Mode Regular: **sertakan ekstensi** (`[video-saya.mp4]`).
- Mode Compress: tulis nama **tanpa** `.zip` (`[arsip-saya]`), karena `.zip` ditambahkan otomatis.
- **Hanya ada satu slot nama kustom per task.** Bila Anda menulis beberapa baris `[nama]`, hanya yang **paling atas** yang dipakai. Nama itu hanya diterapkan bila hasil unduhan tepat **satu file**; bila lebih, nama dilewati, file tetap bernama asli, dan laporan akhir memberi peringatan. Nama per link belum didukung (FEAT-008), jadi untuk banyak link yang butuh nama berbeda, kirim sebagai task terpisah. Pada mode Compress, nama kustom menjadi nama arsip.

### Catatan `/setname`, `/zipaswd`, `/unzipaswd`

Setiap kali Anda mengirim link, bot **mengosongkan** nama kustom dan kedua password. Jadi ketiga perintah itu hanya berlaku bila dikirim **setelah** link dan **sebelum** menekan tombol mode. Cara kurung (`[ ]`, `{ }`, `( )`) di atas lebih sederhana dan lebih aman.

## Banyak link sekaligus

- Link yang gagal atau tidak valid **dilewati**, sisanya tetap diproses. Task dibatalkan hanya bila semua link gagal, disk penuh, atau Anda menekan Cancel.
- Baris yang bukan link, link Mega/Terabox, dan link Google Drive (selama `token.pickle` belum ada) dilewati di awal dengan satu pesan pemberitahuan. Bila tidak ada baris valid, task tidak dimulai dan Anda bisa langsung mengirim ulang.
- Di akhir, `#LEECH_COMPLETE` memuat baris `⚠️ Failed » N link(s)`, dan pesan terpisah (di dump dan chat bot) berisi tiap link yang gagal beserta alasannya.
- File parsial dari link yang gagal dibersihkan dan tidak ikut terkirim.

## Sumber yang didukung

| Sumber | Catatan |
|---|---|
| Direct link | Lewat aria2 |
| YouTube (`youtube.com`, `youtu.be`) | Lewat yt-dlp. Nama file hasil berupa ID video; tambahkan `[nama.mp4]` untuk nama lain |
| Link pesan Telegram (`t.me/c/...`) | Bot harus menjadi member chat itu |
| Google Drive | Butuh `token.pickle` ([011_GDRIVE.md](011_GDRIVE.md)) |
| Magnet/torrent | Lewat aria2, tidak dijamin |
| Path lokal | Hanya `/drupload` |
| Mega, Terabox | **Tidak didukung** (dihapus) |

## Perilaku normal (bukan bug)

- `BOT_WORK` **tidak** dihapus setelah task sukses. Isinya dibersihkan sebagian, dan folder ini dihapus total di awal task berikutnya atau saat task dibatalkan. `Hero.jpg` di dalamnya selalu di-overwrite, jadi tidak menumpuk.
- Potongan hasil split video tidak persis seukuran batas, karena pemotongan `-c copy` hanya bisa jatuh di keyframe.
- `/drupload` mode Regular tidak mengonversi video; file asli di folder Anda tidak disentuh.
- Arsip hasil Compress berisi folder dengan nama file di dalamnya (misalnya `a.txt/a.txt`); itu bawaan cara bot mengarsipkan.
