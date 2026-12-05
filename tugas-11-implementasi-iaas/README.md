# Tugas 11 (Pekan 11) — Implementasi IaaS

**Materi terkait:** Infrastructure as a Service (IaaS).

## Studi Kasus

Sebuah perusahaan butuh **server Linux kustom** untuk menjalankan script otomasi internal (mis. backup rutin, pembersihan log, health check) dengan **biaya minimal**.

## Kenapa Docker, Bukan AWS/Azure Free Tier?

Materi IaaS biasanya diajarkan dengan provisioning VM sungguhan di AWS EC2/Azure Free Tier. Di kelas ini, kita **sengaja mengganti dengan Docker container** sebagai simulasi VM, supaya:
- Tidak ada risiko tidak sengaja kena biaya (VM cloud tetap bisa menagih walau "free tier" jika lupa dimatikan, kena data transfer, dsb).
- Tidak perlu kartu kredit/verifikasi identitas untuk daftar akun cloud.
- Semua bisa dikerjakan offline di laptop, kapan saja, tanpa kuota internet besar.

**Konsekuensi yang harus kalian sadari dan analisis** (bagian penting dari penilaian tugas ini): container Docker **bukan virtualisasi penuh** seperti VM sungguhan — container berbagi kernel dengan host, sedangkan VM (baik on-premise via VirtualBox maupun di cloud) punya kernel sendiri yang terisolasi penuh lewat hypervisor. Ini akan kalian bahas di bagian analisis.

## Tugas Kelompok

1. Buat `Dockerfile` yang mensimulasikan "VM Linux kustom" — mulai dari base image OS penuh (bukan `-slim`/`-alpine`), lalu install tools yang dibutuhkan skrip otomasi kalian (mis. `cron`, `rsync`, `curl`).
2. Tulis `provision.sh` — script Bash otomasi **perusahaan** yang benar-benar berguna, pilih salah satu skenario (atau buat versi kalian sendiri, jelaskan di README):
   - **Backup otomatis**: mem-backup sebuah folder ke folder lain terjadwal (pakai `cron`).
   - **Log rotation & cleanup**: menghapus/mengompres log lebih dari N hari.
   - **Health check**: mengecek periodik apakah sebuah service (mis. port tertentu) masih hidup, dan mencatat ke file log jika mati.
3. `Dockerfile` harus meng-copy `provision.sh` ke dalam image dan menjalankannya sebagai bagian dari startup container (simulasi: begitu "VM" menyala, otomasi langsung aktif — seperti *user data script* di EC2).
4. Buktikan otomasi benar-benar berjalan di dalam container (mis. tunjukkan file backup baru muncul, atau log rotation terjadi, atau health check mendeteksi service mati) — screenshot/log di `bukti/`.

## Cara Menjalankan

```bash
docker build -t foodgo-custom-vm .
docker run --rm -it foodgo-custom-vm
```

## Analisis yang Wajib Ditulis di `README.md`

1. Jelaskan mengapa skenario ini termasuk **IaaS** (bukan PaaS/SaaS) — kaitkan dengan siapa yang bertanggung jawab mengelola apa (OS, runtime, aplikasi) di model IaaS.
2. Jelaskan **perbedaan Docker container vs VM sungguhan** (isolasi kernel, overhead, use case mana yang lebih cocok untuk container vs VM) — dan kapan simulasi Docker ini **tidak cukup** merepresentasikan IaaS asli (mis. jika perusahaan butuh kernel Linux custom atau OS berbeda dari host).
3. Estimasi kasar: jika ini benar-benar di-deploy ke VM cloud (mis. AWS EC2 t2.micro Free Tier), instance seperti apa yang dibutuhkan dan berapa biayanya jika keluar dari batas free tier?

## Struktur Submission

```
tugas-11-implementasi-iaas/
├── README.md      # Analisis IaaS + perbedaan Docker vs VM
├── JURNAL.md
├── Dockerfile
├── provision.sh
└── bukti/          # Bukti otomasi berjalan (log, screenshot)
```

## Rubrik Penilaian (Tugas 11)

| Komponen | Bobot | Kriteria |
|---|---|---|
| `Dockerfile` valid & ter-build | 20% | Image berhasil dibangun dari base OS penuh |
| Script otomasi benar-benar berfungsi | 35% | Bukti nyata (log/screenshot) otomasi berjalan sesuai skenario dipilih |
| Analisis IaaS & keterbatasan simulasi Docker | 30% | Paham perbedaan container vs VM, bukan sekadar definisi |
| Proses & kontribusi kelompok | 15% | `JURNAL.md`, commit history |

## Batasan Penggunaan AI (Level 2)

Kebijakan **Level 2 (AI Assisted Idea Generation & Structuring)** berlaku — lihat [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Boleh bertanya opsi skenario otomasi apa saja yang umum dipakai; **tidak boleh** meminta AI menuliskan isi `provision.sh` atau `Dockerfile` secara lengkap. Catat pemakaian AI di "Log Penggunaan AI" pada `JURNAL.md`.

- `JURNAL.md` wajib menjelaskan fungsi tiap bagian `provision.sh` yang kalian tulis, termasuk apa yang terjadi jika salah satu baris dihapus (coba sendiri dan catat hasilnya).

---

# Laporan Submission Kelompok 3 — Implementasi IaaS (FoodGo Custom Linux VM)

**Kelompok:** Kelompok 3  

| Nama | NIM | Kontribusi |
|---|---|---|
| Stefanus Andri Hendrawan | 103072400115 | Perancangan [`Dockerfile`](file:///c:/Users/ASUS/OneDrive/Documents/smstr5/kadt/komputasi-awan-dan-terdistribusi-main/tugas-11-implementasi-iaas/Dockerfile) berbasis OS penuh (`ubuntu:22.04`), konfigurasi paket sistem (`cron`, `rsync`, `tar`, `gzip`), serta sanitasi *line-ending* dan entrypoint startup. |
| Fatih Khairu Alfifajri | 103072400105 | Implementasi skrip otomasi [`provision.sh`](file:///c:/Users/ASUS/OneDrive/Documents/smstr5/kadt/komputasi-awan-dan-terdistribusi-main/tugas-11-implementasi-iaas/provision.sh) (mode *user-data* awal & mode `--backup-only` terjadwal via `cron`), analisis retensi backup, dan penyusunan [`JURNAL.md`](file:///c:/Users/ASUS/OneDrive/Documents/smstr5/kadt/komputasi-awan-dan-terdistribusi-main/tugas-11-implementasi-iaas/JURNAL.md). |
| Moh Irham Maulana A.S | 103072400063 | Analisis klasifikasi model IaaS berdasarkan *Shared Responsibility Model*, perbandingan arsitektural Docker Container vs Virtual Machine (Hypervisor), dan penyusunan diagram alir otomasi. |
| Zain Ahmad Suraiban | 103072430001 | Analisis keterbatasan simulasi Docker terhadap IaaS produksi, perhitungan estimasi kapasitas & biaya deployment nyata pada AWS EC2 Free Tier vs On-Demand, serta dokumentasi bukti pengujian di `bukti/`. |

---

## 1. Desain Implementasi & Skenario Otomasi Perusahaan (`foodgo-custom-vm`)

Melanjutkan studi kasus **FoodGo** pada pekan-pekan sebelumnya, tim infrastruktur membutuhkan satu server Linux internal berbiaya minimal yang bertugas melakukan **pencadangan otomatis terjadwal (*Scheduled Automated Backup & Retention*)** terhadap data transaksi harian (`orders_harian.csv`), buku besar dompet digital (`wallet_ledger.json`), dan konfigurasi layanan produksi (`service_config.env`).

### 1.1 Spesifikasi *Custom VM Image* ([`Dockerfile`](file:///c:/Users/ASUS/OneDrive/Documents/smstr5/kadt/komputasi-awan-dan-terdistribusi-main/tugas-11-implementasi-iaas/Dockerfile))
1. **Base OS Penuh (`FROM ubuntu:22.04`):** Menggunakan distribusi Ubuntu LTS penuh (bukan varian `-slim` atau `-alpine`) agar merepresentasikan VM Linux standar di layanan IaaS yang memiliki pustaka sistem, `apt` package manager, dan struktur `/etc/cron.d` lengkap.
2. **Instalasi Utilitas Sistem:** Menginstal `cron` (penjadwal latar belakang), `rsync` (sinkronisasi delta file cepat), `tar` & `gzip` (kompresi arsip snapshot), `curl` (utilitas jaringan), dan `tzdata` dengan `DEBIAN_FRONTEND=noninteractive` serta zona waktu `Asia/Jakarta`.
3. **Simulasi *User Data Script* (`ENTRYPOINT ["./provision.sh"]`):** Setiap kali container ("VM") dinyalakan, `provision.sh` otomatis berjalan pada fase *boot* pertama, layaknya fitur *EC2 User Data* atau *cloud-init* pada IaaS cloud nyata.

### 1.2 Alur Kerja Skrip Otomasi ([`provision.sh`](file:///c:/Users/ASUS/OneDrive/Documents/smstr5/kadt/komputasi-awan-dan-terdistribusi-main/tugas-11-implementasi-iaas/provision.sh))

```mermaid
flowchart TD
    Start["VM / Container Start<br/>(ENTRYPOINT ./provision.sh)"] --> Init["1. Inisialisasi Direktori & Data Contoh<br/>/data/foodgo/transaksi & /data/backup"]
    Init --> FirstBackup["2. Baseline Snapshot Awal<br/>rsync mirror + arsip .tar.gz"]
    FirstBackup --> RegCron["3. Daftarkan Job ke /etc/cron.d/foodgo-backup<br/>(Interval tiap 1 menit, chmod 0644)"]
    RegCron --> StartCron["4. Aktifkan Daemon: service cron start"]
    StartCron --> Tail["5. Streaming Log Real-Time<br/>tail -n 0 -f /opt/provision/provision.log"]

    StartCron -.->|Setiap 1 menit| CronRun["Cron Memanggil:<br/>provision.sh --backup-only"]
    CronRun --> Delta["Simulasi Transaksi Baru + rsync --delete"]
    Delta --> Archive["Kompresi foodgo-backup-YYYYMMDD-HHMMSS.tar.gz"]
    Archive --> Retention{"Jumlah Arsip > 5?"}
    Retention -->|Ya| Cleanup["Hapus Arsip Paling Lama<br/>(Cegah Disk Penuh)"]
    Retention -->|Tidak| LogDone["Catat Hasil & Ukuran ke provision.log"]
    Cleanup --> LogDone
```

---

## 2. Analisis Model Layanan: Mengapa Skenario Ini Termasuk IaaS (Bukan PaaS/SaaS)?

Berdasarkan definisi **NIST SP 800-145** dan **Shared Responsibility Model**, skenario server otomasi internal FoodGo ini secara tegas termasuk kategori **Infrastructure as a Service (IaaS)** karena tingkat kontrol dan pembagian tanggung jawab pengelolaannya:

### 2.1 Matriks Pembagian Tanggung Jawab (*Shared Responsibility Model*)

| Lapisan Sistem | Di Model **IaaS** (Skenario Tugas 11) | Di Model **PaaS** | Di Model **SaaS** |
|---|---|---|---|
| **Aplikasi & Skrip Bisnis** (`provision.sh`, logika backup & retensi) | **Dikelola Pengguna (Tim FoodGo)** | Dikelola Pengguna | Dikelola Vendor |
| **Data & Direktori Kustom** (`/data/foodgo`, kebijakan retensi file) | **Dikelola Pengguna (Tim FoodGo)** | Dikelola Pengguna | Dikelola Vendor |
| **Runtime & Utilitas OS** (`cron`, `rsync`, `tar`, `bash`, `tzdata`) | **Dikelola Pengguna (Tim FoodGo)** | **Dikelola Vendor** | Dikelola Vendor |
| **Sistem Operasi & Konfigurasi** (`Ubuntu 22.04`, `apt update`, `chmod`, `/etc/cron.d`) | **Dikelola Pengguna (Tim FoodGo)** | **Dikelola Vendor** | Dikelola Vendor |
| **Virtualisasi / Hypervisor, Server Fisik, Jaringan, & Storage Fisik** | **Dikelola Provider Cloud** (di laptop: Docker Engine/Host) | Dikelola Provider Cloud | Dikelola Provider Cloud |

### 2.2 Mengapa Bukan PaaS atau SaaS?
1. **Bukan PaaS (*Platform as a Service*):** Pada PaaS (seperti Heroku, Railway, atau Google App Engine), pengguna hanya menyerahkan kode aplikasi (misal kode Python/Node.js) dan **tidak memiliki akses penuh ke sistem operasi dasar**, tidak bebas menginstal daemon sistem seperti `cron` level root melalui `apt-get`, serta tidak mengatur struktur direktori sistem `/etc/cron.d/` atau `/data/backup` secara langsung. Pada tugas ini, tim FoodGo sendiri yang memilih base OS (`Ubuntu 22.04`), menginstal paket sistem operasi, mengonfigurasi zona waktu, serta mengatur permission file daemon OS.
2. **Bukan SaaS (*Software as a Service*):** Pada SaaS (misal layanan backup cloud siap pakai seperti Backblaze/Dropbox Business), pengguna hanya memakai antarmuka web jadi tanpa pernah menyentuh terminal Linux, skrip Bash, ataupun manajemen daemon sistem.

---

## 3. Perbandingan Docker Container vs Virtual Machine (VM) Sungguhan & Keterbatasan Simulasi

Walaupun `Dockerfile` di atas mensimulasikan sebuah *"VM Linux kustom"*, secara arsitektural **Docker Container bukanlah Virtual Machine penuh**.

```mermaid
flowchart LR
    subgraph VM_ARCH["Arsitektur VM Sungguhan (IaaS Cloud / EC2)"]
        direction TB
        V_App["App + provision.sh + cron"]
        V_OS["Guest OS Lengkap + Guest Kernel Sendiri"]
        V_Hyp["Hypervisor (KVM / AWS Nitro / VirtualBox)"]
        V_Host["Physical Hardware (CPU, RAM, Disk)"]
        V_App --> V_OS --> V_Hyp --> V_Host
    end

    subgraph DOCKER_ARCH["Arsitektur Simulasi Tugas 11 (Docker Container)"]
        direction TB
        D_App["App + provision.sh + cron"]
        D_RootFS["User-Space Ubuntu 22.04 (/bin, apt, /etc)"]
        D_Engine["Docker Engine (Namespaces & cgroups)"]
        D_Kernel["Host OS Kernel (Dibagi Bersama Host!)"]
        D_App --> D_RootFS --> D_Engine --> D_Kernel
    end
```

### 3.1 Perbandingan Teknis Container vs Virtual Machine

| Aspek Teknis | Docker Container (Simulasi Lokal) | Virtual Machine Sungguhan (AWS EC2 / KVM) |
|---|---|---|
| **Isolasi Kernel** | **Berbagi Kernel (*Shared Host Kernel*):** Container hanya mengisolasi *user-space* (proses, jaringan, mount) memakai Linux *Namespaces* dan *cgroups*. Tidak memiliki kernel Linux sendiri. | **Isolasi Kernel Penuh (*Hardware Virtualization*):** Setiap VM menjalankan *Guest OS* dan **kernel Linux/Windows independen** yang dipisahkan secara keras oleh Hypervisor. |
| **Overhead & Waktu Boot** | Sangat ringan (MB). Container langsung menyala dalam hitungan **milidetik – 1 detik** karena tidak mem-boot kernel baru. | Lebih berat (GB untuk image disk lengkap). Butuh **30 detik – beberapa menit** untuk proses POST virtual, bootloader GRUB, dan *systemd init*. |
| **Dukungan `systemd` & Service Init** | Terbatas secara default (container umumnya menjalankan 1 proses foreground seperti `tail -f`, sehingga kita harus menyalakan `service cron start` secara manual). | Penuh: `systemd` berjalan sebagai PID 1 sebagaimana server fisik, lengkap dengan `systemctl enable`, `journald`, dan `udev`. |
| **Use Case Paling Cocok** | Microservices, aplikasi web *stateless* (seperti backend TicketGo pada Tugas 10), CI/CD build runner, dan lingkungan dev/test yang cepat. | Server monolitik/legacy, multi-tenant yang butuh batas keamanan keras, server yang memerlukan konfigurasi kernel/firewall `iptables` kompleks, atau aplikasi OS berbeda dari host. |

### 3.2 Kapan Simulasi Docker Tidak Cukup Merepresentasikan IaaS Asli?
Simulasi Docker di laptop **gagal/tidak memadai** untuk merepresentasikan IaaS cloud sungguhan pada kondisi berikut:
1. **Kebutuhan Kernel Linux Kustom atau Modul Kernel:** Jika skrip otomasi perusahaan memerlukan pemuatan modul kernel khusus (misalnya modul filesystem ZFS, modul *kernel-level* eBPF tertentu, atau konfigurasi parameter `sysctl` tingkat lanjut yang diblokir oleh sandbox Docker non-privileged), container tidak dapat mengubah kernel host.
2. **Menjalankan Sistem Operasi yang Berbeda dari Host:** Di IaaS asli (seperti AWS EC2), di atas server fisik Linux provider kita dapat menyalakan VM **Windows Server**, **FreeBSD**, atau **Ubuntu** dengan arsitektur/kernel berbeda secara bersamaan. Container Docker Linux hanya dapat menjalankan user-space Linux di atas kernel Linux.
3. **Isolasi Keamanan Multi-Tenant Tingkat Keras:** Jika terjadi celah *kernel exploit* pada satu container, penyerang berpotensi menembus ke kernel host dan memengaruhi container lain. VM dengan hypervisor (seperti AWS Nitro) memberikan isolasi perangkat keras (*VT-x / AMD-V*) yang jauh lebih kuat.
4. **Manajemen Perangkat Penyimpanan Fisik & Jaringan Lapisan Bawah:** Dalam IaaS asli, kita mengelola *Block Storage* (partisi `/dev/xvda`, LVM, RAID disk fisik, format filesystem XFS/ext4 secara langsung) serta *Security Group / VPC Subnet* di level hypervisor, yang pada Docker hanya disimulasikan lewat overlay filesystem dan virtual bridge.

---

## 4. Estimasi Spesifikasi & Biaya Deployment ke Cloud IaaS Nyata (AWS EC2)

Jika skrip otomasi `foodgo-custom-vm` ini dipindahkan dari simulasi laptop ke layanan IaaS produksi seperti **Amazon Web Services (AWS EC2)** (misalnya di Region Asia Pacific Jakarta `ap-southeast-3` atau Singapore `ap-southeast-1`):

### 4.1 Rekomendasi Spesifikasi Instance
Karena beban kerja utamanya adalah penjadwalan `cron`, sinkronisasi `rsync`, dan kompresi arsip `tar.gz` berukuran ringan hingga menengah (bukan pemrosesan ML atau database berat):
* **Tipe Instance:** **`t2.micro`** (Free Tier klasik) atau **`t3.micro`** (generasi lebih baru, lebih hemat dan stabil dengan *burstable CPU credits*):
  * `t2.micro`: 1 vCPU, 1 GiB RAM.
  * `t3.micro`: 2 vCPU, 1 GiB RAM.
* **Sistem Operasi (AMI):** Ubuntu Server 22.04 LTS (HVM, SSD Volume Type).
* **Penyimpanan (EBS Volume):** **30 GiB SSD (`gp3`)** — cukup untuk OS Ubuntu (~8–10 GB), log operasional, data sumber `/data/foodgo`, dan retensi 5–30 hari arsip `.tar.gz`.

### 4.2 Estimasi Biaya: Batas Free Tier vs Setelah Melewati Free Tier

> *Catatan: Harga berikut merupakan estimasi tarif referensi publik AWS Region Singapore (`ap-southeast-1`) / Jakarta (`ap-southeast-3`) sebagai gambaran perencanaan kapasitas di atas kertas.*

| Komponen Biaya AWS | Dalam Batas **AWS Free Tier** (12 Bulan Pertama) | Estimasi Biaya **Setelah Keluar dari Free Tier** (On-Demand 24/7) |
|---|---|---|
| **Compute Instance** (`t2.micro` / `t3.micro`) | **\$0 / bulan** *(Gratis hingga 750 jam/bulan, cukup untuk 1 VM menyala nonstop 24/7)* | Sekitar **\$0.0116 – \$0.0146 / jam** $\times$ 730 jam/bulan $\approx$ **\$8,50 – \$10,66 / bulan** |
| **Storage SSD (EBS `gp3` 30 GB)** | **\$0 / bulan** *(Gratis hingga 30 GB EBS per bulan di Free Tier)* | Sekitar **\$0.08 – \$0.096 / GB-bulan** $\times$ 30 GB $\approx$ **\$2,40 – \$2,88 / bulan** |
| **Snapshot Backup Tambahan** (mis. 10 GB di EBS Snapshot/S3) | Sebagian tercakup dalam batas gratis 1 GB snapshot / 5 GB S3 Standard | Sekitar **\$0.05 / GB-bulan** $\times$ 10 GB $\approx$ **\$0,50 / bulan** |
| **Data Transfer Keluar (*Egress Internet*)** | **\$0** *(Gratis hingga 100 GB pertama keluar ke internet)* | **\$0** jika backup tetap di internal VPC; sekitar **\$0.09–\$0.12 / GB** jika diunduh ke luar AWS |
| **Total Estimasi Biaya Bulanan** | **\$0 / bulan** *(Wajib tetap pasang Billing Alarm agar tidak kebablasan!)* | **~ \$11,40 – \$14,04 / bulan** *(setara **Rp 180.000 – Rp 225.000 / bulan** dengan kurs Rp 16.000)* |

### 4.3 Strategi Optimasi Biaya IaaS di Dunia Nyata
1. **Memanfaatkan *Instance Scheduler* (Start/Stop Otomatis):** Jika backup FoodGo hanya perlu berjalan malam hari (misal 2 jam/hari), biaya compute On-Demand dapat ditekan hingga >90% (menjadi < **\$1 / bulan** untuk compute) dengan mematikan EC2 saat tidak dipakai.
2. **Offloading Arsip Lama ke S3 Glacier:** Daripada memperbesar volume SSD EBS yang mahal, arsip lama lebih dari 7 hari dapat dikirim ke Amazon S3 Standard-IA atau Glacier untuk biaya penyimpanan yang jauh lebih murah.
