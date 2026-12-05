# Jurnal Proses — Tugas 11

**Kelompok:** Kelompok 3  
**Anggota:**
- Stefanus Andri Hendrawan (103072400115)
- Fatih Khairu Alfifajri (103072400105)
- Moh Irham Maulana A.S (103072400063)
- Zain Ahmad Suraiban (103072430001)

---

## 1. Pemilihan Skenario Otomasi

- **Skenario Dipilih:** **Backup Otomatis Terjadwal (`rsync` + kompresi `tar.gz` + rotasi retensi arsip + `cron`)** untuk data transaksi dan konfigurasi server internal **FoodGo**.
- **Alasan Pemilihan:**
  1. Selaras langsung dengan skenario bisnis FoodGo pada tugas-tugas sebelumnya: data transaksi (`orders_harian.csv`), catatan ledger saldo (`wallet_ledger.json`), dan konfigurasi layanan (`service_config.env`) merupakan aset operasional kritis yang wajib memiliki salinan cadangan berkala agar terhindar dari risiko kehilangan data (*data loss*).
  2. Menggabungkan utilitas standar administrator sistem Linux IaaS (`rsync` untuk sinkronisasi mirror terbaru, `tar`/`gzip` untuk arsip bertanggal hemat ruang disk, kebijakan retensi `MAX_ARCHIVES=5` untuk mencegah disk penuh, dan daemon `cron` untuk penjadwalan otomatis).
  3. Mudah diverifikasi secara nyata di dalam container tanpa perlu menyiapkan server web eksternal tambahan: setiap kali VM menyala (*startup*) langsung terbentuk baseline snapshot, dan setiap 1 menit berikutnya `cron` secara otomatis membentuk arsip `.tar.gz` baru.

---

## 2. Penjelasan Fungsi Tiap Bagian `provision.sh` & Efek Jika Baris Dihapus

Sesuai instruksi wajib pada `README.md`, berikut adalah analisis teknis fungsi setiap bagian pada [`provision.sh`](file:///c:/Users/ASUS/OneDrive/Documents/smstr5/kadt/komputasi-awan-dan-terdistribusi-main/tugas-11-implementasi-iaas/provision.sh) beserta dampak nyata apabila baris penting tersebut dihapus:

| Bagian / Baris Kode | Fungsi Utama | Apa yang Terjadi Jika Baris Ini Dihapus? |
|---|---|---|
| `set -euo pipefail` | Mengaktifkan mode ketat Bash: skrip langsung berhenti jika ada perintah gagal (`-e`), variabel belum diset (`-u`), atau kesalahan dalam *pipe* (`-o pipefail`). | Jika `rsync` atau `tar` gagal (misal direktori sumber hilang atau disk penuh), skrip akan **tetap lanjut secara diam-diam** dan tetap menulis log *"Backup selesai"* meskipun arsip sebenarnya rusak atau kosong (*silent failure*). |
| `export PATH="/usr/local/sbin:..."` | Menetapkan jalur eksekusi biner sistem secara eksplisit agar perintah seperti `rsync`, `tar`, `service`, dan `du` selalu ditemukan. | Saat dijalankan oleh daemon `cron` (yang secara default berjalan dengan `PATH` sangat minimal `/usr/bin:/bin`), perintah administrasi sistem di `/sbin` atau `/usr/sbin` berisiko gagal dengan error `command not found`. |
| `log() { echo ... \| tee -a "$LOG_FILE"; }` | Mencetak pesan berstempel waktu ke terminal (*stdout*) sekaligus menyimpannya ke file `/opt/provision/provision.log`. | Riwayat eksekusi hanya tampil sesaat di console atau hilang tidak terekam di file log, sehingga `tail -n 0 -f "$LOG_FILE"` tidak bisa memantau output siklus `cron` yang berjalan di latar belakang. |
| `inisialisasi_data_contoh()` | Membuat direktori `/data/foodgo/transaksi`, `/data/backup/latest`, `/data/backup/archives`, serta file data operasional awal jika belum ada. | Ketika `rsync` dan `tar` dipanggil pada VM yang baru menyala (masih kosong), perintah gagal dengan error `No such file or directory` dan seluruh proses provisioning langsung berhenti karena `set -e`. |
| `rsync -a --delete "$SOURCE_DIR/" "$MIRROR_DIR/"` | Menyinkronkan isi direktori sumber ke folder mirror `/data/backup/latest` sambil mempertahankan atribut file (`-a`) dan menghapus file yang sudah tidak ada di sumber (`--delete`). | Folder mirror terbaru tidak terbentuk/tidak ikut ter-update. Jika hanya `--delete` yang dihapus, file yang sudah dihapus di sumber akan tetap menumpuk di folder mirror (*stale backup files*). |
| `tar -czf "$archive_path" -C "$SOURCE_DIR" .` | Mengompresi isi direktori sumber menjadi satu arsip terkompresi `.tar.gz` bertanda waktu unik (`YYYYMMDD-HHMMSS`). | Tidak ada snapshot historis (*point-in-time recovery*) yang tersimpan. Jika data sumber rusak/korup dan mirror `rsync` tertimpa, data lama tidak dapat dipulihkan lagi. |
| Blok retensi (`if [ "$total_archives" -gt "$MAX_ARCHIVES" ] ... rm -f`) | Menjaga agar jumlah arsip `.tar.gz` tidak melebihi batas maksimal 5 file terbaru dengan menghapus arsip paling tua. | Arsip backup baru terus menumpuk setiap menit tanpa batas. Pada VM IaaS berkapasitas disk terbatas (misal 30 GB EBS), hal ini akhirnya menyebabkan **Disk Full (100% usage)** dan melumpuhkan server. |
| `chmod 0644 "$CRON_FILE"` | Memberikan izin baca standar (`rw-r--r--`) pada file `/etc/cron.d/foodgo-backup`. | Daemon `cron` di Ubuntu memiliki aturan keamanan ketat: file di `/etc/cron.d/` yang memiliki izin tulis group/other (atau tidak valid) akan **diabaikan total** (`WRONG FILE MODE`) sehingga backup terjadwal tidak pernah berjalan. |
| `service cron start` | Menyalakan layanan daemon `cron` di latar belakang pada container Ubuntu. | Karena container Docker tidak menjalankan `systemd` sebagai PID 1, `cron` **tidak menyala otomatis** saat boot. Tanpa baris ini, backup hanya jalan 1 kali di awal dan tidak akan pernah terpicu ulang setiap menit. |
| `tail -n 0 -f "$LOG_FILE"` | Menahan proses utama container (*PID 1*) tetap aktif sambil menampilkan baris log baru yang ditulis `cron` secara real-time. | Begitu skrip provisioning selesai dieksekusi dalam <1 detik, **container langsung exit/mati** (status `Exited (0)`), sehingga daemon `cron` di dalamnya ikut mati seketika sebelum sempat menjalankan jadwal menit berikutnya. |

---

## 3. Kendala Saat Build / Run & Cara Mengatasinya

1. **Prompt Interaktif `tzdata` Saat `docker build`:**
   - *Kendala:* Pada base image penuh `ubuntu:22.04`, penginstalan paket yang bergantung pada zona waktu (`cron` / `tzdata`) dapat berhenti macet di tengah proses `docker build` karena menunggu input pemilihan wilayah geografis dari pengguna.
   - *Solusi:* Menambahkan `ENV DEBIAN_FRONTEND=noninteractive TZ=Asia/Jakarta` di dalam `Dockerfile` sebelum perintah `apt-get install`.
2. **Perbedaan Format Line-Ending Windows (CRLF) vs Linux (LF):**
   - *Kendala:* Mengedit file `provision.sh` di host Windows berpotensi menyisipkan karakter carriage return (`\r\n`), yang jika disalin langsung ke image Linux akan menimbulkan error `/bin/bash^M: bad interpreter: No such file or directory` saat `ENTRYPOINT` dijalankan.
   - *Solusi:* Menambahkan langkah sanitasi `RUN sed -i 's/\r$//' provision.sh && chmod +x provision.sh` pada `Dockerfile` untuk menjamin file selalu berformat Unix LF.
3. **Nama File Cron di `/etc/cron.d/`:**
   - *Kendala:* Pada Debian/Ubuntu, penjadwal `cron` mengabaikan file di `/etc/cron.d/` apabila nama filenya mengandung titik (`.sh` atau `.cron`).
   - *Solusi:* Menamai berkas jadwal secara bersih tanpa titik: `/etc/cron.d/foodgo-backup`.

---

## 4. Bukti Otomasi Berjalan

Verifikasi sintaks skrip [`provision.sh`](file:///c:/Users/ASUS/OneDrive/Documents/smstr5/kadt/komputasi-awan-dan-terdistribusi-main/tugas-11-implementasi-iaas/provision.sh) (`bash -n`) serta uji build & eksekusi container melalui Docker Desktop telah berhasil dijalankan:

```bash
docker build -t foodgo-custom-vm .
docker run --rm -it --name foodgo-vm foodgo-custom-vm
docker exec foodgo-vm ls -lh /data/backup/archives /data/backup/latest
```

### Ringkasan Hasil Pengujian & Artefak di `bukti/`:
1. **Build Image & Startup + Eksekusi Cron Real-Time ([`bukti/WhatsApp Image 2026-12-05 at 23.01.14.jpeg`](file:///c:/Users/ASUS/OneDrive/Documents/smstr5/kadt/komputasi-awan-dan-terdistribusi-main/tugas-11-implementasi-iaas/bukti/WhatsApp%20Image%202026-12-05%20at%2023.01.14.jpeg)):**
   - Image `foodgo-custom-vm:latest` berhasil di-build dari base image `ubuntu:22.04` dalam `59.0s` (5/5 langkah sukses).
   - Saat container menyala (`22:58:29`), baseline snapshot awal langsung terbentuk: `foodgo-backup-20261205-225830.tar.gz` (`4.0K`, total arsip: 1) dan daemon `cron` aktif (`[ OK ]`).
   - Siklus terjadwal `cron` otomatis berjalan setiap menit: tercatat `[CRON] Menjalankan siklus backup terjadwal...` membentuk arsip `foodgo-backup-20261205-155901.tar.gz` (arsip ke-2) dan `foodgo-backup-20261205-160001.tar.gz` (arsip ke-3). *(Catatan teknis: timestamp log di dalam child process `cron` menggunakan UTC `15:59`/`16:00` karena `cron` mereset environment `TZ` saat memanggil job).*
2. **Verifikasi Arsip & Kebijakan Retensi Maksimal 5 File ([`bukti/WhatsApp Image 2026-12-05 at 23.04.05.jpeg`](file:///c:/Users/ASUS/OneDrive/Documents/smstr5/kadt/komputasi-awan-dan-terdistribusi-main/tugas-11-implementasi-iaas/bukti/WhatsApp%20Image%202026-12-05%20at%2023.04.05.jpeg)):**
   - Perintah `docker exec foodgo-vm ls -lh /data/backup/archives /data/backup/latest` membuktikan tepat **5 arsip terbaru** tersimpan di `/data/backup/archives`:
     - `foodgo-backup-20261205-155901.tar.gz` (462 byte)
     - `foodgo-backup-20261205-160001.tar.gz` (469 byte)
     - `foodgo-backup-20261205-160101.tar.gz` (472 byte)
     - `foodgo-backup-20261205-160201.tar.gz` (476 byte)
     - `foodgo-backup-20261205-160301.tar.gz` (477 byte)
   - Arsip awal (`225830`) otomatis terhapus oleh mekanisme retensi `MAX_ARCHIVES=5` saat arsip ke-6 (`160301`) dibuat, sedangkan ukuran arsip meningkat bertahap (`462` $\to$ `477` byte) seiring bertambahnya data transaksi pada `orders_harian.csv` (421 byte) di `/data/backup/latest`.

---

## 5. Log Penggunaan AI (Level 2)

> Wajib diisi sesuai kebijakan Level 2 di [`../RUBRIK-UMUM.md`](../RUBRIK-UMUM.md). Tulis "Tidak memakai AI" pada baris pertama jika memang tidak dipakai. Hanya untuk brainstorming ide/outline — bukan untuk kode/analisis/teks akhir.

| Tanggal | Tool AI | Prompt yang diberikan | Ringkasan saran/ide AI | Bagaimana diolah jadi tulisan/kode sendiri |
|---|---|---|---|---|
| 2026-12-05 | Antigravity (Gemini) | Brainstorming opsi skenario otomasi perusahaan untuk server Linux kustom IaaS dan struktur perbedaan fundamental Docker Container vs VM Hypervisor | AI menyarankan skenario backup terjadwal (`cron` + `rsync` + retensi) serta outline komparasi arsitektural (isolasi kernel, namespaces vs hypervisor, overhead boot, dan estimasi kalkulasi AWS EC2 `t2.micro`/`t3.micro`). | Skenario dikontekstualisasikan langsung dengan aset data FoodGo dari tugas-tugas sebelumnya (`orders_harian.csv`, `wallet_ledger.json`), menyusun `Dockerfile` dan `provision.sh` secara mandiri, membuat diagram Mermaid, serta merinci efek penghapusan tiap baris skrip di `JURNAL.md`. |
