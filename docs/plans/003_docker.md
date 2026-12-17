# Rencana: Menjalankan Bot dengan Docker

**Status:** rencana, belum dikerjakan. Arah dikonfirmasi 3 Desember 2026.
**Pelacak:** [FEAT-003 di 004_ISSUES.md](../004_ISSUES.md)
**Prasyarat:** rilis **1.0.0** (bot stabil) dan [FEAT-007](../004_ISSUES.md) (`.env`) selesai.

Rencana ini menggantikan rencana layanan systemd. Semua isi di bawah selain bagian "Keputusan" adalah **usulan** dan boleh diubah saat dikerjakan. Draf `Dockerfile` dan `compose.yaml` belum pernah dijalankan.

## Keputusan (dikonfirmasi 3 Desember 2026)

1. Bot dijalankan lewat Docker (container dan Compose), **bukan** layanan systemd.
2. Docker baru dibuat setelah bot stabil, yaitu rilis `1.0.0` atau lebih. Sebelum itu bot dijalankan dengan `./run.sh`.

## Kenapa menunggu 1.0.0

`Dockerfile` dan `compose.yaml` bergantung pada daftar paket sistem, path data, cara membaca konfigurasi, dan struktur modul. Semuanya masih bisa berubah (FEAT-007, BUG-008, CHORE-005). Membuat Docker sekarang berarti menulis ulangnya tiap kali itu berubah.

## Cakupan

Masuk:

- `Dockerfile`, `.dockerignore`, `compose.yaml` (berkas baru di root repo).
- Perubahan kecil di kode supaya path dan sesi bisa diatur lewat environment (lihat "Perubahan kode").
- Dokumentasi: bagian Docker di [README.md](../README.md), uji 7.16 di [002_TESTING.md](../002_TESTING.md), baris troubleshooting yang muncul saat uji.

Tidak masuk:

- Dukungan multi-task atau lebih dari satu pemilik (tetap satu pemilik, satu task).
- Publikasi image ke registry. Image dibangun lokal.
- Orkestrasi (Kubernetes, Swarm).
- Menjalankan beberapa instance bot dengan token yang sama (saling berebut update).

## Desain

### 1. Image

Dua tahap build (multi-stage) supaya image akhir tidak membawa compiler:

- **Tahap build:** `python:3.12-slim-bookworm` + `build-essential`, membuat venv di `/opt/venv` dan memasang `requirements.txt` (butuh compiler untuk `tgcrypto`). Pemasangan memakai `uv`.
- **Tahap akhir:** `python:3.12-slim-bookworm` + paket sistem + salinan `/opt/venv` dan kode.

Paket sistem di tahap akhir (padanan paket pacman di README):

| Dibutuhkan | Paket Debian | Catatan |
|---|---|---|
| `aria2c` | `aria2` | |
| `ffmpeg`, `ffprobe` | `ffmpeg` | |
| `zip` | `zip` | |
| `7z` | `p7zip-full` | Nama paket Debian berbeda dari Arch (`7zip`) |
| `unrar` | `unrar` | Ada di repo **non-free**; lihat "Pertanyaan terbuka" |
| runtime JS untuk yt-dlp | `nodejs` | Pengganti `deno` |
| `tar`, `gzip` | bawaan image | |

`nvidia-smi` tidak dipasang. Tanpa itu `videoConverter` otomatis memakai CPU (`libx264`).

### 2. User dan izin

- Proses berjalan sebagai **user biasa** (UID/GID 1000 secara bawaan), bukan root.
- Di Compose, UID/GID bisa disesuaikan dengan user host lewat `PUID` dan `PGID` di `.env`, supaya berkas hasil `/lcupload` di host dimiliki user Anda, bukan root.
- Folder bind mount **harus dibuat lebih dulu** oleh user host. Bila tidak ada, Docker membuatnya dengan pemilik root dan bot gagal menulis.

### 3. Konfigurasi

Lewat `env_file: .env` (hasil FEAT-007): `API_ID`, `API_HASH`, `BOT_TOKEN`, `USER_ID`, `DUMP_ID`. `.env` tidak masuk ke image (`.dockerignore`) dan tidak di-commit (`.gitignore`).

Variabel baru yang dibutuhkan Docker (lihat "Perubahan kode"):

| Variabel | Bawaan (tanpa Docker) | Di container |
|---|---|---|
| `DATA_DIR` | `~/.local/share/telegram-leecher` | `/data/state` |
| `SESSION_DIR` | root repo | `/data/state/session` |
| `MIRROR_DIR` | `~/Downloads/Leecher` | `/data/mirror` |
| `LEECHER_BUILD` | kosong (pakai `git describe`) | diisi saat build |
| `DRUPLOAD_ROOT` | folder home (`Paths.HOME_DIR`) | `/data/host` |

Tanpa variabel itu, perilaku bot di luar Docker **tidak berubah**.

### 4. Volume

| Host | Container | Isi | Catatan |
|---|---|---|---|
| `./data/state` | `/data/state` | `BOT_WORK`, `token.pickle`, thumbnail pengguna, sesi Pyrogram | Harus di disk biasa, **bukan** tmpfs/RAM. `BOT_WORK` bisa puluhan GB |
| `~/Downloads/Leecher` | `/data/mirror` | Hasil `/lcupload` | |
| (opsional) folder sumber | `/data/host` | Sumber `/drupload` | Pasang **read-only** (`:ro`) |

Peringatan yang sama dengan non-Docker: apa pun di bawah `BOT_WORK` **dihapus total** di awal tiap task. Jangan memetakan folder berisi data penting ke sana.

`/drupload`: bot hanya melihat path **di dalam container**. Bila folder host `/mnt/data/foto` dipasang ke `/data/host`, path yang dikirim ke bot adalah `/data/host/foto`. Mount read-only aman karena mode Regular tidak mengubah sumber (patch 4.7).

### 5. Proses dan siklus hidup

- `init: true` di Compose (proses init kecil sebagai PID 1) supaya sinyal `docker compose stop` sampai ke bot dan proses anak (`aria2c`, `ffmpeg`) tidak jadi yatim.
- `restart: unless-stopped` menggantikan `Restart=on-failure` milik systemd.
- Log lewat `docker compose logs -f`, dengan rotasi `json-file` (`max-size: 10m`, `max-file: 3`) supaya disk tidak penuh.
- Tidak ada port yang dibuka. Bot hanya membuat koneksi keluar ke Telegram dan sumber unduhan.
- Pengerasan opsional: `security_opt: [no-new-privileges:true]`, `cap_drop: [ALL]`.

### 6. Versi dan build

`.dockerignore` mengecualikan `.git`, sehingga `git describe` tidak jalan di dalam image. Solusi: `_version.py` membaca `LEECHER_BUILD` (diisi lewat build arg `BUILD_INFO`) bila ada, dan jatuh kembali ke `git describe` bila tidak. `_version.py` **tetap tidak boleh meng-import** apa pun dari paket.

### 7. Pembaruan

```fish
git pull --ff-only
env BUILD_INFO=(git describe --tags --always --dirty) docker compose build --pull
docker compose up -d
```

Bot hanya boleh berjalan di **satu tempat** pada satu waktu: hentikan `./run.sh` sebelum menyalakan container.

## Perubahan kode

Kecil, dan semuanya harus mempertahankan perilaku bawaan bila variabel tidak diisi.

| Berkas | Perubahan |
|---|---|
| `telegram_leecher/utility/variables.py` | `_DATA` dan `local_mirror_dir` membaca `DATA_DIR` dan `MIRROR_DIR` bila ada |
| `telegram_leecher/utility/variables.py` | `THMB_PATH` pindah dari `telegram_leecher/Thumbnail.jpg` ke `<DATA_DIR>/Thumbnail.jpg`. Folder kode tidak boleh ditulis (di container hanya-baca/milik user lain). Perlu migrasi: bila berkas lama ada, pindahkan sekali |
| `telegram_leecher/__init__.py` | `workdir` Client membaca `SESSION_DIR` bila ada (bawaan: root repo). `my_bot.session` harus berada di volume |
| `telegram_leecher/_version.py` | `git_build()` membaca `LEECHER_BUILD` lebih dulu |
| `.gitignore` | Tambah `.env`, `data/`; hapus entri `telegram_leecher/Thumbnail.jpg` bila `THMB_PATH` sudah pindah |
| `telegram_leecher/utility/variables.py`, `utility/helper.py` | `Paths.HOME_DIR` membaca `DRUPLOAD_ROOT` bila ada. Itu batas path `/drupload` (SEC-002). Pembacaan `Disk Free` di `sysINFO()` diarahkan ke `DATA_DIR`, karena di container `HOME` adalah `/tmp` |

Karena ini mengubah kode, rilisnya **MINOR** (`1.1.0` bila 1.0.0 sudah terbit).

## Draf `Dockerfile`

```dockerfile
# syntax=docker/dockerfile:1

FROM python:3.12-slim-bookworm AS build
RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential \
    && rm -rf /var/lib/apt/lists/*
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
COPY requirements.txt .
RUN uv venv /opt/venv \
    && uv pip install --python /opt/venv/bin/python -r requirements.txt

FROM python:3.12-slim-bookworm
# unrar ada di repo non-free: lihat "Pertanyaan terbuka" sebelum menambahkannya.
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        aria2 ffmpeg zip p7zip-full nodejs \
    && rm -rf /var/lib/apt/lists/*

RUN groupadd -g 1000 leecher \
    && useradd -m -u 1000 -g 1000 leecher

ENV PATH=/opt/venv/bin:$PATH \
    PYTHONUNBUFFERED=1
WORKDIR /app
COPY --from=build /opt/venv /opt/venv
COPY telegram_leecher ./telegram_leecher
COPY custom_thmb.jpg ./

ARG BUILD_INFO=""
ENV LEECHER_BUILD=${BUILD_INFO}

USER leecher
CMD ["python", "-m", "telegram_leecher"]
```

## Draf `.dockerignore`

```
.git
.venv
.env
credentials.json
client_secret.json
token.pickle
*.session
*.session-journal
telegram_leecher/Thumbnail.jpg
data/
docs/
**/__pycache__
test*.*
testing_purpose/
```

## Draf `compose.yaml`

```yaml
services:
  leecher:
    build:
      context: .
      args:
        BUILD_INFO: ${BUILD_INFO:-}
    image: telegram-leecher:local
    container_name: telegram-leecher
    init: true
    restart: unless-stopped
    user: "${PUID:-1000}:${PGID:-1000}"
    env_file: .env
    environment:
      DATA_DIR: /data/state
      SESSION_DIR: /data/state/session
      MIRROR_DIR: /data/mirror
      HOME: /tmp
    volumes:
      - ./data/state:/data/state
      - ${HOME}/Downloads/Leecher:/data/mirror
      # Sumber /drupload, hanya-baca. Path di bot: /data/host/...
      # - /mnt/data:/data/host:ro
    # Hanya saat uji 7.16 (agar container bisa menjangkau server uji di host):
    # extra_hosts:
    #   - "host.docker.internal:host-gateway"
    security_opt:
      - no-new-privileges:true
    cap_drop:
      - ALL
    logging:
      driver: json-file
      options:
        max-size: "10m"
        max-file: "3"
```

GPU (opsional, **tidak** bagian dari 1.1.0): butuh `nvidia-container-toolkit` di host, image dasar yang membawa `nvidia-smi`, dan berkas `compose.gpu.yaml` terpisah. Tanpa itu bot memakai CPU.

## Langkah pakai (setelah dikerjakan)

```fish
mkdir -p data/state ~/Downloads/Leecher
cp .env.example .env
chmod 600 .env
printf 'PUID=%s\nPGID=%s\n' (id -u) (id -g) >> .env
env BUILD_INFO=(git describe --tags --always --dirty) docker compose build
docker compose up -d
docker compose logs -f
```

Log yang sehat berisi `Bot Started !` diikuti nomor versi. Cek versi: `docker compose run --rm leecher python telegram_leecher/_version.py`.

Token Google Drive (`token.pickle`) dibuat **di host** (browser tidak ada di container) lalu ditaruh di `data/state/` ([008_GDRIVE.md](../008_GDRIVE.md)).

## Urutan commit (bahasa Inggris, satu per langkah)

Dikerjakan dari branch topik, setelah 1.0.0 terbit dan FEAT-007 selesai.

1. `build(docker): add .dockerignore`
2. `refactor(paths): read data, session and mirror directories from the environment`
3. `refactor(paths): keep the user thumbnail in the data directory`
4. `feat(version): accept build metadata from the environment`
5. `build(docker): add the Dockerfile`
6. `build(docker): add compose.yaml`
7. `docs: document running the bot with Docker`
8. `chore(release): v1.1.0` + `git tag -a v1.1.0 -m "v1.1.0"`

Langkah 2 sampai 4 harus lolos uji bot di luar Docker (`./run.sh`, regresi Regular, Compress, `/lcupload`, thumbnail) **sebelum** langkah 5, karena itu mengubah kode.

## Matriks uji (uji 7.16 di [002_TESTING.md](../002_TESTING.md))

| # | Skenario | Hasil yang benar |
|---|---|---|
| 1 | `docker compose build` dari repo bersih | Berhasil; `docker history` dan `docker run --rm telegram-leecher:local ls -a /app` tidak memuat `.env`, `credentials.json`, atau `*.session` |
| 2 | `up -d`, `/start` dan `/version` dari owner | Balas; `/version` menampilkan build yang diisi lewat build arg |
| 3 | Pesan dari akun selain owner | Tidak dibalas sama sekali |
| 4 | `docker compose down` lalu `up -d` | Tidak minta login ulang; thumbnail dan `token.pickle` tetap ada |
| 5 | Regular, Compress, Extract, UnDoubleZip | Sama seperti uji 7.2 |
| 6 | Konversi video dan split (batas diturunkan sementara) | Sama seperti uji 7.6 dan 7.7; `Handler » CPU` |
| 7 | `/lcupload` | File muncul di `~/Downloads/Leecher` dan dimiliki user host (bukan root) |
| 8 | `/drupload` dengan mount `:ro` | Berhasil; folder sumber utuh |
| 9 | `/ytupload` | Sama seperti uji 7.3 (butuh `nodejs` di image) |
| 10 | Cancel di tengah unduhan, lalu task baru | Sama seperti uji 7.10; `docker top telegram-leecher` tidak menampilkan `aria2c` sisa |
| 11 | `docker compose stop` saat task berjalan | Berhenti dalam batas waktu bawaan, tanpa proses sisa |
| 12 | `docker kill telegram-leecher` | Container hidup lagi sendiri (`restart: unless-stopped`) |
| 13 | Batch dengan satu link gagal | Sama seperti matriks 7.12 |
| 14 | Bot di luar Docker setelah perubahan kode | `./run.sh` tetap berjalan dengan path bawaan |

## Risiko

- **Izin folder.** Bind mount milik root atau UID berbeda membuat bot gagal menulis. Gejalanya `PermissionError` saat start; solusi di troubleshooting setelah ditemukan saat uji.
- **Dua instance, satu token.** `./run.sh` dan container sama-sama aktif saling berebut update.
- **Disk.** `BOT_WORK` besar; volume di partisi kecil membuat unduhan gagal (aria2c exit 9, sudah ditangani sebagai `TaskAbort`).
- **yt-dlp cepat usang.** Image yang lama dibangun bisa gagal untuk YouTube.
- **Jaringan uji.** Container tidak bisa memakai `127.0.0.1` milik host; server uji harus dibuka di `0.0.0.0` hanya selama uji.
- **Batas path `/drupload`.** Tanpa `DRUPLOAD_ROOT=/data/host`, `/drupload` di container selalu menolak karena `HOME` adalah `/tmp` dan mount sumber ada di `/data/host`.

## Pertanyaan terbuka

1. **`unrar`:** paket Debian ada di `non-free` (perlu mengaktifkan repo itu di image), atau memakai biner resmi RARLAB. Tanpa itu, Extract `.rar` tidak jalan (BUG-009 sudah menandai `.rar` belum teruji).
2. **Strategi yt-dlp:** pin versi di `requirements.txt` dan bangun ulang berkala, atau perbarui `yt-dlp` saat container mulai.
3. **Bind mount atau named volume** untuk `/data/state`. Usulan di sini bind mount supaya `BOT_WORK` dan sesi mudah dilihat dan dicadangkan.
4. **Syarat 1.0.0:** apakah uji 7.5 (Google Drive, ditunda) menghalangi 1.0.0 atau Drive dianggap di luar cakupan 1.0. Ini keputusan di [005_VERSIONING.md](../005_VERSIONING.md), bukan di rencana ini.
5. **`run.sh`:** dipertahankan untuk pengembangan, dan Docker untuk penggunaan harian (usulan).
