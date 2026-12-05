# Simulasi "VM Linux kustom" - pakai base image OS penuh, BUKAN slim/alpine,
# supaya mendekati pengalaman provisioning VM (banyak tool tersedia).
FROM ubuntu:22.04

# Hindari prompt interaktif saat instalasi package (mis. tzdata)
ENV DEBIAN_FRONTEND=noninteractive \
    TZ=Asia/Jakarta

# TODO 1: install tool yang dibutuhkan script otomasi perusahaan (cron, rsync, tar/gzip, curl, tzdata)
RUN apt-get update && \
    apt-get install -y cron rsync curl tar gzip tzdata && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /opt/provision

COPY provision.sh .
# Pastikan format line ending LF (aman jika diedit di Windows) dan beri izin eksekusi
RUN sed -i 's/\r$//' provision.sh && chmod +x provision.sh

# TODO 2: tentukan entrypoint yang menjalankan provision.sh saat container start
# (simulasi user-data script yang jalan otomatis saat VM cloud pertama kali menyala).
ENTRYPOINT ["./provision.sh"]
