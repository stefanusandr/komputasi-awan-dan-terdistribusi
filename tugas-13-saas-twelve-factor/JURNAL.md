# Jurnal Proses — Tugas 13

## Proses audit
- **Pelanggaran yang ditemukan pertama kali:** Hardcoded credentials (`DATABASE_URL` dan `PAYMENT_API_KEY`). Ini adalah pelanggaran yang paling mencolok dan membawa risiko keamanan tertinggi.
- **Pelanggaran yang baru ketemu setelah diskusi ulang:** 
  1. Ketidakhadiran `requirements.txt` untuk `import requests`. Awalnya terlewat karena fokus analisis hanya pada logika di dalam fungsi.
  2. Hardcoded `LOG_PATH` ke direktori `/Users/developer-a/...`. Sempat dianggap sebagai "hanya string path biasa", tetapi setelah dikaitkan dengan prinsip Twelve-Factor, ini jelas merupakan asumsi lingkungan lokal yang akan gagal total di server produksi.


## Proses perbaikan
- **Kendala saat membuat `fixed_app.py`:** 
  - Memastikan aplikasi gagal dengan pesan error yang jelas (*fail-fast*) jika environment variable tidak diset, alih-alih menggunakan nilai default yang bisa berbahaya atau menyebabkan error yang membingungkan di kemudian hari. Solusinya adalah membuat fungsi helper `get_required_env()` yang secara eksplisit me-raise `ValueError`.
  - Menjaga agar `bad_app.py` tetap utuh sesuai instruksi, sambil membuat `fixed_app.py` tetap mudah dibaca dan tidak terlalu rumit dengan library tambahan (seperti `python-dotenv`). Kami memilih menggunakan modul bawaan `os` agar tetap ringan dan sesuai prinsip isolasi dependency.
- **Refleksi:** Pemisahan config dari kode (Factor III) bukan hanya soal keamanan, tetapi juga soal portabilitas dan elegansi arsitektur. Aplikasi yang baik harus bisa berjalan di mana saja asalkan environment variable-nya disediakan dengan benar, tanpa perlu menyentuh satu baris kode pun.

## Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| ... | ... | ... | ... | ... |
