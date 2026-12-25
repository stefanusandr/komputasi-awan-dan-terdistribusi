#TIDAK MEMAKAI AI#
# Jurnal Proses — Tugas 12 (Implementasi PaaS)

## Platform PaaS Dipilih
- **Nama platform & alasan:** PythonAnywhere (Free Tier / Beginner — akun `SinyoVNT`). Dipilih karena tidak meminta kartu kredit, mendukung hosting aplikasi web Python/Flask secara langsung, otomatis menyediakan sertifikat HTTPS, dan sesuai dengan rekomendasi tugas[cite: 3, 7].

## Link Aplikasi Aktif
- URL Utama: `https://SinyoVNT.pythonanywhere.com/`
- Health Check: `https://SinyoVNT.pythonanywhere.com/health`
- Rilis / Bukti GitHub: Tag/Release `TUGAS12` (`tugas12`) di repository `stefanusandr/komputasi-awan-dan-terdistribusi`

## Kendala saat Deploy
- **Salah direktori saat uji lokal (`cd app` gagal):** Terminal masih berada di root repository (`C:\komputasi-awan-dan-terdistribusi`), bukan di `tugas-12-implementasi-paas\app`. Solusi: masuk ke `.\tugas-12-implementasi-paas\app` lalu jalankan `pip install -r requirements.txt` dan `python app.py`[cite: 1].
- **Konflik port saat menjalankan `flask_app.py` langsung (`OSError: [Errno 98] Address already in use`):** Blok `app.run(host="0.0.0.0", port=port)` ikut tereksekusi di PythonAnywhere dan mencoba bind port 5000. Solusi: biarkan WSGI PythonAnywhere yang menjalankan objek `app`, hapus/komentari blok `if __name__ == "__main__":` jika perlu, lalu klik **Reload** di tab Web[cite: 5, 6].
- **Sinkronisasi Git fork:** Repository `stefanusandr/komputasi-awan-dan-terdistribusi` merupakan fork yang tertinggal dari upstream (`aldonesia/komputasi-awan-dan-terdistribusi:main`), sehingga perlu sinkronisasi branch/commit sebelum push[cite: 2].

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| ... | ... | ... | ... | ... |
