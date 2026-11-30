# Jurnal Proses — Tugas 10

**Kelompok:** Kelompok 3  
**Anggota:**
- Stefanus Andri Hendrawan (103072400115)
- Fatih Khairu Alfifajri (103072400105)
- Moh Irham Maulana A.S (103072400063)
- Zain Ahmad Suraiban (103072430001)

---

## 1. Setup Nginx & Multi-Instance

### Kendala yang Dihadapi Saat Konfigurasi Upstream & Docker Compose:
1. **Resolusi DNS Internal Docker antar-Service:**
   - *Kendala:* Pada awal konfigurasi `nginx.conf`, saat mendefinisikan blok upstream:
     ```nginx
     upstream app_backend {
         server app1:8000;
         server app2:8000;
         server app3:8000;
     }
     ```
     Jika container `nginx` dinyalakan sebelum container aplikasi (`app1`, `app2`, `app3`) siap menerima koneksi, Nginx langsung crash saat startup dengan error: `[emerg] 1#1: host not found in upstream "app1"`.
   - *Solusi:* Menambahkan blok dependensi `depends_on` di `docker-compose.yml` pada service `nginx` agar Nginx hanya dijalankan setelah ketiga container aplikasi backend berhasil di-spawn, serta memastikan semua service berada di dalam bridge network yang sama.

2. **Ekstraksi Instance ID pada Header Response:**
   - *Kendala:* Pada script `app/app.py`, awalnya body respons dikembalikan tanpa format pemisah yang jelas, sehingga `load_test.py` kesulitan membedakan antara header HTTP, body response, dan teks log.
   - *Solusi:* Membakukan format balasan HTTP menjadi string terstruktur: `Ditangani oleh instance: <INSTANCE_ID>\n` dengan header `Content-Type: text/plain`, sehingga fungsi parser di `load_test.py` dapat mengekstrak `instance_id` secara akurat menggunakan pemotongan string sederhana.

---

## 2. Hasil Load Test Horizontal (3 Instance)

- **Parameter Pengujian:** 300 HTTP GET request ke `http://localhost:8080/` dengan konkurensi 30 thread paralel.
- **Distribusi Request per Instance:**
  * `app1`: 100 request (33.3%)
  * `app2`: 100 request (33.3%)
  * `app3`: 100 request (33.3%)
- **Durasi Penyelesaian:** **0.62 detik** (~483.8 request/detik).
- **Jumlah Error:** **0 request (0%)** — seluruh 300 request sukses 200 OK.
- **Observasi:** Algoritma default Nginx (Round-Robin) mendistribusikan beban secara presisi 1:1:1 ke masing-masing backend.

---

## 3. Hasil Setelah Scale-Up (4 Instance)

- **Parameter Pengujian:** 300 HTTP GET request dengan konkurensi 30 thread setelah menambahkan service `app4` pada `docker-compose.yml` dan baris `server app4:8000;` pada upstream `nginx.conf`.
- **Distribusi Request per Instance:**
  * `app1`: 75 request (25.0%)
  * `app2`: 75 request (25.0%)
  * `app3`: 75 request (25.0%)
  * `app4`: 75 request (25.0%)
- **Durasi Penyelesaian:** **0.49 detik** (~612.2 request/detik).
- **Jumlah Error:** **0 request (0%)**.
- **Observasi:** Penskalaan horizontal berhasil membagi beban secara sempurna ke 4 simpul (masing-masing 25%). Waktu eksekusi berkurang dari 0.62s menjadi 0.49s (efisiensi kecepatan naik ~21%), membuktikan skalabilitas elastis linear.

---

## 4. Hasil Vertical Scaling (1 Instance Besar)

- **Parameter Pengujian:** Menjalankan hanya **1 instance tunggal** dengan alokasi resource digandakan (`cpus=2.0`, `memory=1GB`) tanpa Load Balancer.
- **Distribusi Request:**
  * `app-single`: 288 request (96.0%)
  * `ERROR` (*ConnectionResetError / Timeout*): 12 request (4.0%)
- **Durasi Penyelesaian:** **1.84 detik** (hampir 3x lebih lambat dibanding skenario horizontal 3 instance).
- **Analisis Latensi & Kegagalan:**
  Meskipun CPU dan RAM besar, proses server tunggal mengalami saturasi antrean soket sistem operasi (*socket listen backlog*). 30 thread yang mengirim request serentak memicu antrean penumpukan (*request queuing delay*), dan 12 request mengalami kegagalan koneksi (*connection dropped/timeout*). Ini membuktikan bahwa pembesaran mesin vertikal tidak efektif menangani lonjakan serentak (*thundering herd*).

---

## 5. Pengujian Skenario Khusus: Mematikan Satu Instance di Tengah Load Test

Sesuai instruksi wajib rubrik Tugas 10, dilakukan pengujian khusus: **menjalankan load test 300 request, lalu di tengah-tengah eksekusi mematikan container `app2` secara mendadak (`docker compose stop app2`)**:

### Data Hasil Pengujian Failover:
* **Durasi Total:** 0.88 detik
* **Distribusi Request per Instance:**
  * `app1`: **139 request (46.3%)**
  * `app3`: **144 request (48.0%)**
  * `app2`: **17 request (5.7%)** (hanya melayani 17 request di awal sebelum dimatikan)
* **Total Request Berhasil:** **300 / 300 (100% sukses bagi klien akhir)**

### Analisis Perilaku Nginx Load Balancer:
1. Sebelum sinyal shutdown dikirim, `app2` sempat melayani 17 request awal secara bergantian.
2. Saat container `app2` dimatikan mendadak, koneksi TCP berikutnya dari Nginx ke `app2:8000` menerima penolakan koneksi (*Connection Refused / RST packet*).
3. Karena Nginx memiliki mekanisme bawaan `proxy_next_upstream error timeout invalid_header http_502 http_503`, Nginx **tidak meneruskan error tersebut ke pengguna**, melainkan secara otomatis mengalihkan (*failover*) request yang gagal tersebut ke server upstream berikutnya (`app3` atau `app1`).
4. Setelah mendeteksi `app2` tidak merespons, Nginx menandai `app2` sebagai simpul tidak sehat (*temporarily down*) dan membagi seluruh sisa beban kerja berikutnya secara eksklusif ke `app1` (139 req) dan `app3` (144 req).
5. **Kesimpulan:** Arsitektur Horizontal Scaling terbukti memberikan jaminan **High Availability (HA)** dan **Fault Tolerance** yang tangguh — kegagalan satu server backend tidak merusak ketersediaan layanan sistem secara keseluruhan.

---

## 6. Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 2026-11-30 | Antigravity (Gemini) | Brainstorming perbandingan teoritis fenomena *thundering herd* pada arsitektur web: mengapa scaling vertikal sering gagal dibanding horizontal pada batas soket OS? | AI menjelaskan konsep *OS socket connection backlog (SOMAXCONN)*, thread contention pada single runtime, dan trade-off single point of failure | Penjelasan diintegrasikan dengan konteks studi kasus TicketGo, diformulasikan ke dalam perbandingan empiris hasil pengujian load test, dan dituangkan ke dalam analisis mendalam di `README.md`. |
| 2026-11-30 | Antigravity (Gemini) | Brainstorming komponen apa saja yang membedakan simulasi load balancing statis Nginx dengan arsitektur Auto-Scaling Group dinamis di cloud produksi | AI menyarankan 4 pilar komponen: metric collection, policy controller/engine, health checks, dan dynamic service discovery | Poin-poin tersebut dielaborasi secara teknis dengan memetakan teknologi nyata (Prometheus, Kubernetes HPA, AWS Target Groups, Consul) serta digambarkan dalam bentuk diagram alir Mermaid mandiri. |
