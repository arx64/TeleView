# TeleView

TeleView adalah aplikasi web lokal untuk menjelajah media Telegram Android melalui ADB tanpa root. Aplikasi membaca metadata dan file dari perangkat Android secara read-only, lalu menyediakan gallery, preview, cache, dan download ke Windows.

## Fitur

- Deteksi status perangkat ADB USB.
- Dukungan koneksi ADB Wi-Fi melalui API.
- Validasi direktori Telegram secara langsung.
- Penemuan folder Telegram secara dinamis.
- Index metadata media ke SQLite.
- Kategori foto, video, dan dokumen.
- Gallery dengan pencarian dan filter.
- Pagination maksimal **20 item per halaman**.
- Thumbnail foto menggunakan Pillow.
- Preview video pada thumbnail.
- Modal preview untuk foto, video, dan dokumen.
- Tombol thumbnail dan tombol Preview memakai modal yang sama.
- Download file original dari Android ke folder download lokal.
- Cache media lokal dan penghapusan cache.

## Persyaratan

- Windows 10/11
- Python 3.11+ (Python 3.12+ direkomendasikan)
- Android SDK Platform Tools (`adb`)
- Flask
- Pillow
- Android dengan USB debugging aktif
- Telegram Messenger

FFmpeg/FFprobe dapat digunakan untuk pengembangan thumbnail dan metadata video lanjutan, tetapi versi saat ini memakai elemen HTML5 `<video>` untuk preview.

## Struktur

```text
TeleView/
├── app.py
├── config.py
├── backend/
│   ├── adb_manager.py
│   ├── app_helpers.py
│   ├── database.py
│   ├── media_scanner.py
│   └── thumbnail.py
├── templates/index.html
├── static/
│   ├── css/style.css
│   └── js/app.js
├── cache/
├── data/
└── downloads/
```

## Menjalankan

Dari folder proyek:

```bash
py -3 app.py
```

Buka:

```text
http://127.0.0.1:8080
```

Konfigurasi opsional:

```text
TELEVIEW_ADB          Lokasi executable adb, default: adb
TELEVIEW_TELEGRAM_ROOT Direktori Telegram Android
TELEVIEW_HOST         Host Flask, default: 127.0.0.1
TELEVIEW_PORT         Port Flask, default: 8080
```

## Alur penggunaan

1. Aktifkan USB debugging di Android.
2. Hubungkan HP dan izinkan fingerprint RSA.
3. Pastikan `adb devices` menunjukkan status `device`.
4. Jalankan TeleView.
5. Tekan **Sinkronkan**.
6. Klik thumbnail atau **Preview** untuk membuka modal.
7. Klik **Download** untuk menyalin file original ke folder `downloads/`.

## Endpoint utama

- `GET /api/device/status`
- `GET /api/device/list`
- `POST /api/device/connect`
- `GET /api/media?page=1&limit=20`
- `GET /api/media/thumbnail/<id>`
- `GET /api/media/stream/<id>`
- `POST /api/sync`
- `POST /api/download`
- `GET /api/cache/info`
- `DELETE /api/cache`

## Keamanan dan privasi

- TeleView tidak menghapus atau memodifikasi file sumber di Android.
- Operasi ADB scan hanya membaca metadata.
- File media hanya ditarik ke komputer ketika thumbnail, preview, atau download dibutuhkan.
- Database, cache media, dan hasil download lokal tidak dimasukkan ke Git.
- Jangan memasukkan token, password, atau credential ke repository.

## Verifikasi pengembangan

```bash
node --check static/js/app.js
py -3 -m compileall -q .
```

## Status

Versi awal sudah berjalan dengan perangkat Xiaomi `M2007J20CG`, path Telegram Android berhasil diakses, dan metadata media berhasil diindeks ke SQLite.
