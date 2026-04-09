# Sentinel Sentiment Crawler

Toolkit Python untuk ekstraksi komentar TikTok dan pembuatan laporan forensik.

## Fitur Utama

- TXT ke Excel: parsing hasil copy/paste komentar TikTok dari file `.txt`.
- HTML Forensic Report: parsing file save page TikTok (`.html`) lalu generate laporan HTML.
- Unified App: semua fitur utama dalam 1 GUI.

## Struktur Folder (Ringkas)

- `app_main.py`: entry point standar untuk aplikasi utama.
- `app_v44.py`: entry point standar mode V44.
- `app_txt.py`: entry point standar mode TXT.
- `sentinel_core/`: modul reusable parser, sentiment, bridge, reporting.
- `run_sentinel.py`: launcher mode aplikasi.
- `run_sentinel.bat`: launcher cepat di Windows.
- `data_samples/`: contoh input data mentah (misal `comments.txt`).
- `archive/`: arsip script/output versi lama.
- `.gitignore`: mencegah cache/output lokal mengotori workspace.

File lama (`Sentinel_Main_GUI.py`, `Sentinel_V44_GUI.py`, `Tiktok-Scraping-GUI.py`) tetap ada untuk kompatibilitas.

## Prasyarat

- Windows + Python 3.10+ (disarankan gunakan virtualenv yang sudah ada: `env_sintel`).

## Instalasi Dependensi

### Opsi 1 (disarankan): pakai virtualenv project

```powershell
env_sintel\Scripts\python.exe -m pip install -r requirements.txt
```

### Opsi 2: Python global

```powershell
python -m pip install -r requirements.txt
```

## Cara Menjalankan

### 1) Jalankan aplikasi utama (paling mudah)

```powershell
python run_sentinel.py --app main
```

Atau dari Windows Explorer / terminal:

```powershell
run_sentinel.bat
```

`run_sentinel.bat` otomatis memakai `env_sintel\Scripts\python.exe` jika tersedia.

### 2) Jalankan mode kompatibilitas

```powershell
python run_sentinel.py --app v44
python run_sentinel.py --app txt
```

Dengan `.bat`:

```powershell
run_sentinel.bat v44
run_sentinel.bat txt
```

### 3) Jalankan mode legacy (opsional)

```powershell
python run_sentinel.py --app legacy-main
python run_sentinel.py --app legacy-v44
python run_sentinel.py --app legacy-txt
```

## Menjalankan Test

Test parser dasar tersedia di folder `tests/`.

```powershell
env_sintel\Scripts\python.exe -m unittest discover -s tests -v
```

Jika tidak memakai virtualenv project:

```powershell
python -m unittest discover -s tests -v
```

## Alur Pakai Cepat

### A. TXT -> Excel

1. Buka app `main`.
2. Masuk tab **TXT -> Excel**.
3. Klik **Upload TXT & Convert ke Excel**.
4. Pilih file `.txt` komentar.
5. Pilih lokasi simpan `.xlsx`.

### B. HTML Forensic

1. Buka app `main`.
2. Masuk tab **HTML Forensic**.
3. Klik **Load HTML & Generate Forensic Report**.
4. Pilih file `.html` TikTok (hasil save page).
5. Simpan file laporan `.html`.

## Catatan Penting

- Untuk mode HTML Forensic, idealnya file `.html` disertai folder pendamping `_files` agar avatar/media lokal bisa terdeteksi.
- Jika bridge eksternal (SocialBlade/Urlebird) gagal diakses, report tetap dibuat dengan fallback value.
- File versi lama tidak dihapus, hanya dipindahkan ke folder `archive/`.
- Cache Python (`__pycache__`) dibersihkan dan di-ignore agar struktur tetap rapi.

## Troubleshooting

- Jika `Import ... could not be resolved`:
  - Pastikan instal dependensi ke interpreter yang sama dengan yang dipakai run app.
- Jika GUI tidak muncul:
  - Pastikan menjalankan perintah dari folder project ini.
- Jika parsing TXT minim hasil:
  - Pastikan format sumber memang hasil copy komentar TikTok (bukan teks campuran besar dari sumber lain).

## Release Checklist

Sebelum distribusi/serah terima versi baru:

1. Pastikan dependensi terpasang dari `requirements.txt`.
2. Jalankan test parser: `python -m unittest discover -s tests -v`.
3. Cek launcher: `python run_sentinel.py --help`.
4. Uji manual mode `main`, `v44`, dan `txt` minimal sekali.
5. Pastikan output lokal tidak ikut commit (sesuai `.gitignore`).
