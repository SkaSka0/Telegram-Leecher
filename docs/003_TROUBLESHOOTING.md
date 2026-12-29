# Troubleshooting

Gejala yang pernah muncul selama migrasi beserta solusinya.

| Gejala | Penyebab dan solusi |
|---|---|
| `aria2c` keluar seketika dengan exit 0 tanpa output, bot melapor `UNKNOWN DOWNLOAD NAME` / `0 Files` | Konfigurasi aria2 pribadi (`~/.aria2/aria2.conf` atau `~/.config/aria2/aria2.conf`) berisi `daemon=true`, sehingga aria2c langsung ke background. Ganti nama kedua file jadi `.bak` (jangan hapus), hentikan daemon dengan `pkill aria2c`, dan jalankan daemon RPC secara eksplisit lewat `--conf-path` bila perlu. Jangan menaruh `console-log-level` atau `summary-interval` di konfigurasi default karena bot membaca nama file dari keluaran level `notice` |
| `aria2c` exit code 22 | Server mengirim respons HTTP tak terduga, biasanya diblokir ISP. Pakai link dari host lain |
| `ModuleNotFoundError` saat `python -c ...` | venv belum aktif. Pakai `.venv/bin/python` atau `source .venv/bin/activate.fish` |
| `PEER_ID_INVALID` | Belum ada pesan di `DUMP_ID`, atau ID tidak diawali `-100`. Kirim pesan manual ke channel dump |
| `ModuleNotFoundError: moviepy.editor` | moviepy 2.x terpasang. Pastikan `moviepy<2` |
| `ModuleNotFoundError: distutils` | `GPUtil` masih ter-import. Selesaikan patch 4.6 |
| `tgcrypto` gagal build | Pasang `base-devel`, pakai Python 3.12 |
| `msg_id is too low/high` | Jam sistem tidak sinkron: `timedatectl set-ntp true` |
| Menekan tombol mode dibalas `This prompt is no longer valid` | Prompt itu sudah digantikan oleh link atau media yang lebih baru, atau task sudah berjalan. Pakai prompt terbaru, atau kirim ulang perintah dan link |
| Bot hidup tapi diam | `USER_ID` salah, filter owner menolak Anda |
| Error session aneh setelah ganti token | Hapus `my_bot.session*`, jalankan ulang |
| YouTube gagal / "no JS runtime" | Pasang `deno` atau `nodejs`, update `yt-dlp` |
| Perintah terminal dengan `<<'EOF'` gagal | Itu sintaks bash. Di fish pakai `printf`, `python -c '...'`, atau editor |
| `grep` menampilkan "binary file matches" di `__pycache__` | File bytecode lama, abaikan atau pakai `grep -I --include="*.py"` |
| YouTube gagal dengan `Requested format is not available` | Selector `best` menuntut satu berkas gabungan video+audio yang makin jarang ada di YouTube. Bot memakai `bv*[ext=mp4]+ba[ext=m4a]/bv*+ba/b`. Bandingkan dengan `.venv/bin/yt-dlp --simulate -f best URL` dan `.venv/bin/yt-dlp --simulate URL` |
| Peringatan `n challenge solving failed` dari yt-dlp | Runtime JS ada tetapi paket pemecah tantangan `yt-dlp-ejs` belum terpasang. Jalankan `uv pip install -U "yt-dlp[default]"` dan cek `.venv/bin/python -c "import yt_dlp_ejs"`. Tanpa itu, format resolusi tinggi bisa hilang |
| Bot membalas "No task was started" dan menyebut jumlah `[nama]` | Jumlah baris `[nama]` berbeda dari jumlah link. Kirim satu `[nama]` per link menurut urutan, atau satu `[nama]` untuk seluruh task. `[]` mempertahankan nama asli sebuah link. `/drupload` hanya menerima satu `[nama]` |
| `#TASK_STOPPED` dengan `Processing Error: 7z failed with exit code 2` (atau `unrar`, `zip`, `tar`) | Alat arsip gagal. Kode 2 pada 7z biasanya password salah atau arsip rusak; periksa baris `(password)` dan keluaran alat di log. Kode 1 pada 7z dan unrar hanya peringatan dan tidak menghentikan task |
| `#TASK_STOPPED` dengan `zip could not be started. Is it installed?` (atau `7z`, `unrar`, `ffmpeg`) | Alatnya tidak ada di PATH proses bot. Pasang paketnya (`sudo pacman -S --needed zip 7zip unrar ffmpeg`) dan cek dengan `type -q zip`. Di layanan systemd, PATH bisa berbeda dari shell Anda |
| Link magnet diam di `Getting Download Info`, tanpa progres | Info hash tidak punya peer yang bisa dihubungi (magnet palsu, mati, atau tanpa seeder), sehingga aria2c tidak mengeluarkan apa pun. Tekan Cancel; sejak BUG-015 tombol itu langsung bekerja. Magnet palsu tidak membuktikan unduhan magnet berfungsi; uji dengan magnet yang punya seeder |
| Bagian split hasil `/lcupload` (`.z01`, `.001`, `.zip`) muncul di `~/Downloads/Leeched_Files`, bukan `~/Downloads/Leecher` | Bug di versi sebelum perbaikan BUG-NNN: bagian split dihitung relatif terhadap folder sumber, sehingga path tujuan keluar dari folder mirror. Pindahkan file secara manual, lalu perbarui ke versi yang memuat perbaikannya |
| `/drupload` dibalas `Skipped 1 line(s)` dengan `path is outside the home folder` | Path (setelah `..` dan symlink di-resolve) berada di luar folder home. Pindahkan atau salin foldernya ke bawah home, atau buat folder di home lalu kirim path absolutnya. Tilde tidak diterima; ambil path lengkap dengan `echo ~/nama-folder` |
| `/drupload` dibalas `path does not exist` padahal folder ada | Path bukan absolut (mis. diawali `~`), salah ketik, atau folder hilang. Cek dengan `ls -d <path>` |
| `#TASK_STOPPED` atau laporan link gagal dengan `Download incomplete: N temp file(s) left behind.` | yt-dlp selesai tetapi meninggalkan file sementara (`.part`, `.ytdl`, `.part-FragN.part`), biasanya karena koneksi putus di tengah unduhan HLS. Link dianggap gagal supaya video berlubang tidak terunggah. Ulangi saat koneksi stabil; cari alasan aslinya di log dengan `grep -n "yt-dlp:" /tmp/leecher.log` |
| Unduhan YouTube atau HLS gagal dengan `Read timed out` atau `Failed to resolve`, lalu link gagal | Internet putus lebih lama dari batas retry fragmen (sekitar 30 percobaan dengan jeda hingga 30 detik). Cek `ping 1.1.1.1` dan DNS, lalu kirim ulang. Bot tidak lagi melewati fragmen yang hilang secara diam-diam |
