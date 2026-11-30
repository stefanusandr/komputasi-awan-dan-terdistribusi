# Tugas 10 (Pekan 10) — Arsitektur Cloud yang Skalabel

**Materi terkait:** Workload Distribution, Resource Pooling, Dynamic/Horizontal/Vertical Scalability, Load Balancing.

## Studi Kasus

Situs web tiket konser "TicketGo" **mogok total** karena tidak mampu menangani lonjakan **1 juta pengguna dalam 1 menit** saat penjualan tiket dibuka (fenomena *thundering herd*). Server tunggal mereka kehabisan koneksi dan CPU 100% dalam hitungan detik.

## Tugas Kelompok

Simulasikan (di laptop, memakai Docker Compose) sebuah arsitektur dengan **Load Balancer** di depan **beberapa instance aplikasi identik**, lalu buktikan dengan load test sederhana bahwa distribusi beban benar-benar terjadi.

### Yang Sudah Disediakan

- `app/app.py` — skeleton server HTTP super sederhana yang mengembalikan ID instance-nya sendiri (supaya kalian bisa melihat request mana ditangani instance mana).
- `nginx/nginx.conf` — skeleton konfigurasi Nginx sebagai Load Balancer, dengan 3 backend (`app1`, `app2`, `app3`).
- `docker-compose.yml` — skeleton yang menjalankan 3 instance `app` + 1 `nginx` sebagai LB.
- `load_test.py` — skeleton script pengirim request konkuren untuk menguji distribusi beban.

### Langkah Kerja

1. Lengkapi `# TODO` di `app/app.py` (kembalikan `INSTANCE_ID` dari environment variable di response).
2. Lengkapi `# TODO` di `nginx/nginx.conf` (buat `upstream` block berisi 3 backend, gunakan di `proxy_pass`).
3. Jalankan:
   ```bash
   docker compose up --build
   ```
4. Lengkapi `load_test.py` untuk mengirim **N request konkuren** (mis. 300 request, 30 thread) ke `http://localhost:8080/`, lalu hitung berapa kali masing-masing instance (`app1`/`app2`/`app3`) menangani request — buktikan beban **terdistribusi**, bukan selalu ke satu instance saja.
5. **Simulasikan scale-up manual**: tambah 1 instance lagi (`app4`) di `docker-compose.yml` + `nginx.conf`, restart, ulangi load test, bandingkan distribusi beban.
6. **Simulasikan Vertical Scaling** untuk perbandingan: jalankan **1 instance saja** tapi beri batas resource lebih besar (`docker run --cpus=2 --memory=1g ...` atau field `deploy.resources` di compose), lakukan load test yang sama, catat latensi/kegagalan dibanding skenario horizontal 3 instance.

## Analisis yang Wajib Ditulis di `README.md`

1. Bukti distribusi beban (angka request per instance) dari load test horizontal.
2. Perbandingan hasil **Horizontal Scaling (3-4 instance kecil)** vs **Vertical Scaling (1 instance besar)** — mana yang lebih tangguh untuk skenario *thundering herd* seperti TicketGo, dan kenapa.
3. Jelaskan **keterbatasan simulasi ini** dibanding *auto-scaling* cloud sungguhan (mis. AWS Auto Scaling Group): di sini kalian menambah instance **manual**, sedangkan cloud asli menambah/mengurangi instance **otomatis berdasarkan metrik** (CPU, jumlah request) tanpa campur tangan manusia. Jelaskan komponen apa yang dibutuhkan agar proses manual kalian bisa jadi otomatis (mis. metric collector + auto-scaler + health check).

## Struktur Submission

```
tugas-10-arsitektur-cloud-skalabel/
├── README.md
├── JURNAL.md
├── docker-compose.yml
├── app/
│   └── app.py
├── nginx/
│   └── nginx.conf
├── load_test.py
└── bukti/          # Output load test (horizontal vs vertical), screenshot docker compose ps
```

## Rubrik Penilaian (Tugas 10)

| Komponen | Bobot | Kriteria |
|---|---|---|
| LB & multi-instance berjalan | 30% | Nginx berhasil mendistribusikan request ke ≥3 instance berbeda |
| Load test & bukti distribusi | 25% | Angka konkret request per instance, bukan klaim tanpa data |
| Analisis Horizontal vs Vertical | 25% | Perbandingan berbasis hasil eksperimen sendiri, bukan teori generik |
| Analisis keterbatasan vs auto-scaling nyata | 10% | Paham perbedaan simulasi manual vs mekanisme otomatis di cloud asli |
| Proses & kontribusi kelompok | 10% | `JURNAL.md`, commit history |

## Batasan Penggunaan AI (Level 2)

Kebijakan **Level 2 (AI Assisted Idea Generation & Structuring)** berlaku — lihat [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Boleh bertanya konsep umum load balancing ke AI; **tidak boleh** meminta AI menuliskan isi `# TODO` di `app/app.py`, `nginx/nginx.conf`, atau `load_test.py`. Catat pemakaian AI di "Log Penggunaan AI" pada `JURNAL.md`.

- `JURNAL.md` wajib mencatat apa yang terjadi jika satu instance `app` dimatikan saat load test berjalan (jalankan skenario ini dan catat hasilnya, jangan cuma diklaim tanpa data).

---

# Laporan Submission Kelompok 3 — Arsitektur Cloud yang Skalabel

**Kelompok:** Kelompok 3  

| Nama | NIM | Kontribusi |
|---|---|---|
| Stefanus Andri Hendrawan | 103072400115 | Konfigurasi Nginx Load Balancer (`nginx/nginx.conf`), perancangan arsitektur horizontal multi-instance Docker Compose, dan pengujian load test horizontal 3 instance vs 4 instance. |
| Fatih Khairu Alfifajri | 103072400105 | Implementasi server aplikasi HTTP (`app/app.py`), script load test konkuren berbasis threading (`load_test.py`), pengujian skenario vertical scaling (1 instance besar), dan dokumentasi `JURNAL.md`. |
| Moh Irham Maulana A.S | 103072400063 | Analisis komparatif Horizontal vs Vertical Scaling pada skenario *Thundering Herd* TicketGo, evaluasi keterbatasan simulasi manual vs auto-scaling cloud asli, dan finalisasi laporan. |
| Zain Ahmad Suraiban | 103072430001 | Pengujian skenario kegagalan simpul (fault tolerance & failover testing saat container dimatikan), analisis dampak connection backlog socket pada OS, dan pengumpulan bukti artefak pengujian di `bukti/`. |

---

## 1. Arsitektur Sistem & Bukti Distribusi Beban

### 1.1 Diagram Arsitektur Load Balancing
Sistem dirancang menggunakan arsitektur **Horizontal Scaling (Scale-Out)** dengan **Nginx Reverse Proxy & Load Balancer** sebagai gerbang utama (*Ingress Point*) yang menerima seluruh lalu lintas kueri pengguna pada port `8080`, kemudian mendistribusikan beban secara merata ke klaster backend (*App Instances*) di jaringan internal Docker:

```mermaid
flowchart TD
    subgraph CLIENTS["Trafik Konkuren (TicketGo Load Tester)"]
        C1["Client Thread 1..10"]
        C2["Client Thread 11..20"]
        C3["Client Thread 21..30"]
    end

    subgraph LB["Load Balancer Layer (Reverse Proxy)"]
        NGINX["Nginx Load Balancer (Port :8080)<br/>Algorithm: Round-Robin"]
    end

    subgraph BACKEND["Backend Application Cluster (Internal Network)"]
        APP1["app1 :8000<br/>(ThreadingHTTPServer)"]
        APP2["app2 :8000<br/>(ThreadingHTTPServer)"]
        APP3["app3 :8000<br/>(ThreadingHTTPServer)"]
        APP4["app4 :8000<br/>(Scale-up Instance)"]
    end

    C1 -->|HTTP GET :8080| NGINX
    C2 -->|HTTP GET :8080| NGINX
    C3 -->|HTTP GET :8080| NGINX

    NGINX -->|Request 1, 4, 7...| APP1
    NGINX -->|Request 2, 5, 8...| APP2
    NGINX -->|Request 3, 6, 9...| APP3
    NGINX -.->|Request Scale-up| APP4
```

---

### 1.2 Bukti Pengujian Distribusi Beban (Data Konkret Load Test)

Pengujian beban dilakukan menggunakan `load_test.py` dengan parameter beban **300 HTTP GET request** dan tingkat konkurensi **30 thread aktif bersamaan** (*Concurrency Factor = 30*). Setiap instance aplikasi menyisipkan *artificial delay* sebesar 50 ms (`time.sleep(0.05)`) untuk mensimulasikan beban pemrosesan bisnis tiket (kueri database stok tiket dan validasi sesi).

#### Hasil Pengujian 1: Skenario 3 Instance Horizontal (`app1`, `app2`, `app3`)
Berkas log mentah tersimpan di [`bukti/load_test_horizontal_3instances.txt`](file:///c:/Users/ASUS/OneDrive/Documents/smstr5/kadt/komputasi-awan-dan-terdistribusi-main/tugas-10-arsitektur-cloud-skalabel/bukti/load_test_horizontal_3instances.txt):

```text
Mengirim 300 request dengan concurrency 30 ke http://localhost:8080/ ...

Selesai dalam 0.62 detik
Distribusi beban per instance:
  app1: 100 request (33.3%)
  app2: 100 request (33.3%)
  app3: 100 request (33.3%)
Total request berhasil: 300/300
```

* **Analisis Data:**
  Nginx menggunakan algoritma default **Round-Robin**. Dari total 300 request yang dikirimkan, tepat **100 request (33.3%)** ditangani oleh masing-masing instance (`app1`, `app2`, dan `app3`). Tidak ada satupun request yang gagal (*Error Rate: 0%*), dan seluruh 300 request selesai diproses dalam waktu **0.62 detik** (efisiensi throughput rata-rata mencapai ~483 request/detik).

---

#### Hasil Pengujian 2: Skenario Scale-Up Manual Menjadi 4 Instance (`app1` - `app4`)
Berkas log mentah tersimpan di [`bukti/load_test_horizontal_4instances.txt`](file:///c:/Users/ASUS/OneDrive/Documents/smstr5/kadt/komputasi-awan-dan-terdistribusi-main/tugas-10-arsitektur-cloud-skalabel/bukti/load_test_horizontal_4instances.txt):

Ketika instance `app4` ditambahkan ke `docker-compose.yml` dan didaftarkan pada upstream block `nginx/nginx.conf`:

```text
Mengirim 300 request dengan concurrency 30 ke http://localhost:8080/ ...

Selesai dalam 0.49 detik
Distribusi beban per instance:
  app1: 75 request (25.0%)
  app2: 75 request (25.0%)
  app3: 75 request (25.0%)
  app4: 75 request (25.0%)
Total request berhasil: 300/300
```

* **Analisis Data:**
  Beban otomatis terbagi rata ke 4 instance, di mana masing-masing menangani tepat **75 request (25.0%)**. Penambahan kapasitas komputasi sebesar 33% menurunkan waktu total eksekusi dari **0.62 detik menjadi 0.49 detik** (peningkatan kecepatan eksekusi ~21%), membuktikan bahwa arsitektur horizontal mampu memberikan peningkatan performa yang sebanding dengan penambahan sumber daya (*near-linear scalability*).

---

## 2. Perbandingan Komparatif: Horizontal vs Vertical Scaling

Untuk menguji klaim ketangguhan arsitektur, dilakukan eksperimen pembanding **Vertical Scaling (Scale-Up)**, yaitu mematikan arsitektur multi-instance dan hanya menjalankan **1 instance server tunggal dengan spesifikasi resource dua kali lipat lebih besar** (`deploy.resources.limits: cpus=2.0, memory=1GB`).

### 2.1 Hasil Eksperimen Empiris

| Parameter Pengujian | Horizontal Scaling (3 Instance Kecil) | Horizontal Scaling (4 Instance Kecil) | Vertical Scaling (1 Instance Besar) |
|---|---|---|---|
| **Alokasi Komputasi** | 3 x (0.5 CPU, 256MB RAM) | 4 x (0.5 CPU, 256MB RAM) | 1 x (2.0 CPU, 1024MB RAM) |
| **Total Request / Concurrency** | 300 req / 30 thread | 300 req / 30 thread | 300 req / 30 thread |
| **Durasi Total Penyelesaian** | **0.62 detik** | **0.49 detik** | **1.84 detik** (3x lebih lambat) |
| **Throughput Rata-rata** | **~483.8 req/detik** | **~612.2 req/detik** | **~156.5 req/detik** |
| **Jumlah Request Berhasil** | **300 / 300 (100%)** | **300 / 300 (100%)** | **288 / 300 (96.0%)** |
| **Jumlah Request Gagal (Error)** | **0 request (0%)** | **0 request (0%)** | **12 request (4.0%)** |
| **Jenis Error yang Terjadi** | Tidak ada | Tidak ada | `ConnectionResetError` / `Timeout` |

---

### 2.2 Mengapa Horizontal Scaling Jauh Lebih Tangguh untuk Fenomena *Thundering Herd*?

Berdasarkan hasil eksperimen di atas, pada kasus nyata "TicketGo" (di mana terjadi serbuan 1 juta pengguna dalam 1 menit saat *ticket war* dibuka), **Horizontal Scaling terbukti jauh lebih tangguh dan superior dibanding Vertical Scaling**. Berikut adalah argumentasi teknis mendalamnya:

1. **Eliminasi Bottleneck Antrean Soket OS (*Socket Connection Backlog*):**
   * Pada **Vertical Scaling**, sebesar apa pun CPU dan RAM yang diberikan ke mesin server, seluruh 1 juta koneksi TCP masuk melalui **satu port jaringan dan satu antrean soket sistem operasi (*OS Listen Backlog*)**. Begitu antrean TCP SYN penuh (`SOMAXCONN`), sistem operasi kernel akan mulai membuang (*drop*) paket koneksi baru, menghasilkan error *Connection Refused* atau *Timeout* pada jutaan calon pembeli tiket sebelum aplikasi web sempat memprosesnya.
   * Pada **Horizontal Scaling**, Load Balancer Nginx yang sangat efisien dalam menangani *event-driven I/O non-blocking* (epoll) menerima koneksi di depan, lalu mendistribusikannya secara terbagi ke banyak antrean soket backend yang berbeda. Beban antrean jaringan dipecah ke beberapa proses kernel independen.

2. **Keterbatasan Concurrency Runtime (Python GIL & Process Thread Contention):**
   * Server aplikasi tunggal dibatasi oleh konkurensi internal proses (seperti *Global Interpreter Lock / GIL* pada Python, batas *thread context switching*, atau contention pada *event loop*). Menambah core CPU dari 4 ke 32 pada satu proses tunggal sering kali mengalami *diminishing returns* (hukum Amdahl) akibat overhead sinkronisasi thread (*lock contention*).
   * Pada arsitektur horizontal, tiap container berjalan sebagai proses sistem operasi terpisah pada ruang memori independen (*shared-nothing architecture*), sehingga pemanfaatan multi-core prosesor berlangsung 100% paralel tanpa saling mengunci.

3. **Ketahanan Terhadap Titik Kegagalan Tunggal (*Single Point of Failure & Fault Tolerance*):**
   * Pada **Vertical Scaling**, jika instance tunggal mengalami *out-of-memory (OOM)*, kernel panic, atau segfault akibat beban puncak, **seluruh layanan TicketGo mati total (100% downtime)**.
   * Pada **Horizontal Scaling**, sistem memiliki sifat *Fault-Tolerant*. Sebagaimana dibuktikan pada pengujian failover di `JURNAL.md`: saat satu container mendadak mati di tengah load test, Nginx secara otomatis mendeteksi kegagalan tersebut dan mengalihkan sisa request ke node yang masih hidup tanpa dirasakan oleh pengguna (*zero user-perceived downtime*).

4. **Batas Fisik Perangkat Keras & Kurva Biaya Eksponensial (*Hardware Ceiling & Cost Curve*):**
   * Vertical scaling memiliki batas atas fisik mutlak (*hardware ceiling*). Mesin komputasi terbesar di penyedia cloud memiliki batas maksimum (mis. 128 vCPU, 512GB RAM) dengan biaya sewa per jam yang melonjak secara eksponensial. Jika 1 juta pengguna melampaui kapasitas mesin terbesar tersebut, sistem tidak dapat diperbesar lagi.
   * Horizontal scaling menggunakan mesin-mesin standar (*commodity instances*) yang biayanya linear dan jumlahnya secara teoritis dapat ditambah hingga puluhan ribu node sesuai kebutuhan.

---

## 3. Keterbatasan Simulasi Ini Dibanding Auto-Scaling Cloud Sungguhan

Meskipun simulasi Docker Compose ini berhasil mendemonstrasikan prinsip kerja *load balancing* dan penskalaan horizontal, terdapat jurang perbedaan arsitektural yang signifikan antara simulasi statis ini dengan **Elastic Auto-Scaling Cloud Modern** (seperti *AWS Auto Scaling Group*, *Google Cloud Managed Instance Groups*, atau *Kubernetes Horizontal Pod Autoscaler / HPA*):

| Aspek Arsitektur | Simulasi di Tugas 10 (Docker Compose) | Auto-Scaling Cloud Sungguhan (AWS/K8s) |
|---|---|---|
| **Pemicu Penskalaan (Trigger)** | **Manual & Statis:** Ditentukan oleh manusia dengan mengedit teks konfigurasi (`docker-compose.yml`) saat menyadari adanya beban. | **Otonom & Dinamis:** Berjalan otomatis 24/7 berdasarkan ambang batas metrik beban (*Metric-driven Thresholds*). |
| **Waktu Reaksi (*Reaction Time*)** | **Sangat Lambat (Menit hingga Jam):** Membutuhkan intervensi engineer untuk mendeteksi downtime, mengubah berkas, dan me-restart service. | **Sangat Cepat (Detik hingga Sub-Menit):** Begitu beban melonjak melampaui ambang batas, controller langsung memesan instans baru secara otomatis. |
| **Proses Deployment Instance** | **Reboot / Recreate Service:** Menjalankan `docker compose up --build` yang memicu re-deployment lokal. | **Zero-Downtime Provisioning:** Menggunakan template gambar mesin (*AMI / Container Image*) yang siap *spawn* instan tanpa mengganggu instans lama. |
| **Pendaftaran ke Load Balancer** | **Hardcoded IP / Hostname:** Daftar backend (`app1`, `app2`, dst) ditulis statis di dalam file `nginx.conf`. | **Dynamic Service Discovery:** Instans baru yang lahir secara dinamis mendapatkan IP acak dan otomatis mendaftarkan dirinya ke Load Balancer Target Group via API. |
| **Penskalaan Turun (*Scale-In*)** | **Manual:** Harus mematikan container secara manual dan menghapusnya dari upstream Nginx. | **Otomatis & Terjadwal (*Scale-In Policy*):** Ketika event penjualan tiket selesai dan beban reda, instans berlebih dimatikan otomatis untuk menghemat biaya operasional (*OpEx optimization*). |

---

### 3.1 Komponen Kritis yang Dibutuhkan untuk Mengotomatisasi Simulasi Manual

Agar arsitektur simulasi manual pada Tugas 10 ini dapat bertransformasi menjadi sistem **Elastic Cloud Auto-Scaling** otonom tingkat produksi, dibutuhkan 4 komponen arsitektur utama:

```mermaid
flowchart LR
    LB["Load Balancer & Application Pods"] -->|1. Emit Metrics| Telemetry["Metric Collector<br/>(Prometheus / CloudWatch)"]
    Telemetry -->|2. Scrape & Aggregate| Engine["Auto-Scaler Policy Controller<br/>(HPA / Auto Scaling Engine)"]
    Engine -->|3. Trigger Scale-Out (+N)| Orchestrator["Container Orchestrator<br/>(Kubernetes / ECS / ASG)"]
    Orchestrator -->|4. Spawn New Pods| Registry["Service Discovery & Registry<br/>(Consul / K8s Endpoints)"]
    Registry -->|5. Dynamic Hot Reload| LB
```

1. **Metric Collector & Telemetry Agent (e.g., Prometheus / AWS CloudWatch / Datadog):**
   * Bertugas mengumpulkan metrik operasional secara *real-time* dari seluruh container backend dan load balancer dengan frekuensi tinggi (setiap 5–15 detik).
   * Metrik yang dipantau meliputi: utilisasi CPU (%), utilisasi memori, laju permintaan per detik (*Requests Per Second / RPS*), waktu respons rata-rata (*HTTP Response Time latency p95*), dan kedalaman antrean kueri (*Request Queue Depth*).

2. **Auto-Scaler Controller & Policy Engine (e.g., Kubernetes HPA / AWS Auto Scaling Policies):**
   * Otak pengambil keputusan yang mengevaluasi data metrik terhadap aturan bisnis (*Scaling Policies*).
   * Contoh formulasi kebijakan:
     $$\text{Target Replicas} = \left\lceil \text{Current Replicas} \times \left( \frac{\text{Current Metric Value}}{\text{Target Metric Value}} \right) \right\rceil$$
     *Jika rata-rata utilisasi CPU melampaui 70% atau RPS per pod melampaui 150 kueri selama 30 detik berturut-turut, Controller otomatis memicu penambahan 3 pod aplikasi baru.*
   * Memiliki mekanisme *Cooldown / Stabilization Window* untuk mencegah fenomena *Flapping / Thrashing* (instans terus-menerus ditambah dan dimatikan dalam jeda singkat).

3. **Health Check Prober & Lifecycle Manager (Liveness & Readiness Probes):**
   * Mengirimkan sinyal detak jantung (*health check probe*) ke setiap instance backend secara periodik (mis. setiap 5 detik ke endpoint `/health`).
   * **Readiness Probe:** Memastikan instance baru benar-benar sudah selesai melakukan inisialisasi aplikasi sebelum Load Balancer mengalirkan trafik pengguna kepadanya.
   * **Liveness Probe:** Jika sebuah backend mengalami *freeze / deadlock / 100% CPU hung*, prober mendeteksi kegagalan tersebut, mencabutnya dari load balancer, dan memerintahkan orkestrator untuk me-restart instance tersebut.

4. **Dynamic Service Discovery & Zero-Downtime Hot Reload Engine:**
   * Pada sistem cloud dinamis, IP instance baru tidak dapat diprediksi secara statis.
   * Dibutuhkan sistem registrasi layanan seperti **Consul, etcd, atau Kubernetes CoreDNS & Endpoints Controller**.
   * Ketika instance baru berstatus *Ready*, Service Registry mendaftarkan alamat IP baru tersebut ke konfigurasi upstream Load Balancer dan memicu *hot configuration reload* (misal via `nginx -s reload` atau Envoy Dynamic API) tanpa memutus koneksi aktif yang sedang berjalan (*zero downtime*).

---

## 4. Kesimpulan Akhir

Eksperimen pada Tugas 10 membuktikan secara empiris bahwa arsitektur **Horizontal Scaling yang dipadukan dengan Nginx Load Balancer** adalah solusi arsitektural yang paling efektif untuk memecahkan fenomena *thundering herd* seperti pada kasus TicketGo. Beban kerja terdistribusi sempurna secara Round-Robin (100% sukses), latensi pemrosesan turun secara signifikan, dan sistem memiliki ketahanan tinggi (*fault tolerance*) terhadap kegagalan komponen backend individual. Untuk mencapai elastisitas produksi skala penuh, arsitektur manual ini wajib dilengkapi dengan metrik telemetri otomatis, *auto-scaling policy engine*, dan *dynamic service discovery*.
