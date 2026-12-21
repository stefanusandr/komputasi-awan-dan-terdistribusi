# Laporan Audit Twelve-Factor App — `bad_app.py`

**Kelompok:** [nama kelompok]

## Factor I — Codebase

**Temuan:** Komentar pada `bad_app.py` menyatakan "JANGAN diubah file ini". Dalam konteks Twelve-Factor, harus ada **satu codebase** yang dilacak dalam version control (seperti Git) yang dapat di-deploy ke berbagai lingkungan. Jika tidak ada version control, atau jika kode tersebar di banyak tempat tanpa pelacakan, akan sulit memastikan konsistensi antara lingkungan development dan production.

**Perbaikan:** Pastikan seluruh proyek berada dalam satu repository Git. `bad_app.py` dipertahankan sebagai bukti historis ("before"), sementara `fixed_app.py` menjadi versi aktif yang di-track dan di-deploy. Setiap perubahan dicatat melalui commit yang jelas dan deskriptif.

## Factor II — Dependencies

**Temuan:** Modul `requests` diimpor dan digunakan dalam kode, tetapi tidak dideklarasikan dalam file dependency manapun (tidak ada `requirements.txt`). Ini akan menyebabkan error `ModuleNotFoundError` saat aplikasi dijalankan di lingkungan server baru yang bersih.

**Perbaikan:** Membuat file `app/requirements.txt` yang mendeklarasikan dependency secara eksplisit dengan versi yang terkunci (*locked version*), contohnya: `requests==2.32.3`. Ini menjamin konsistensi lingkungan di mana pun aplikasi di-deploy.

## Factor III — Config

**Temuan 1:** `DATABASE_URL` dan `PAYMENT_API_KEY` di-hardcode langsung di dalam kode sumber.

**Perbaikan 1:** Mengambil nilai tersebut melalui environment variable menggunakan `os.getenv()`. 
*Alasan:* Menyimpan konfigurasi di environment variable memisahkan konfigurasi dari kode. Jika di-hardcode, ada risiko tinggi kredensial ter-commit ke repository publik (misalnya GitHub), yang dapat dieksploitasi oleh pihak tidak bertanggung jawab untuk mengakses database atau melakukan transaksi finansial palsu. Selain itu, hardcoded membuat aplikasi tidak bisa dipindahkan dari lingkungan development ke production tanpa memodifikasi kode sumber, yang melanggar prinsip portabilitas.

**Temuan 2:** `LOG_PATH` di-hardcode ke path lokal spesifik milik developer (`/Users/developer-a/foodgo/logs/app.log`).

**Perbaikan 2:** Mengubah `LOG_PATH` agar dibaca dari environment variable (`os.getenv("LOG_PATH")`). Path lokal developer tidak akan pernah ada di server produksi (misalnya Linux server), yang pasti akan menyebabkan error `FileNotFoundError` saat aplikasi dijalankan di produksi.

## Ringkasan Perubahan di `fixed_app.py`

[Daftar singkat semua perubahan dibanding `bad_app.py`]
