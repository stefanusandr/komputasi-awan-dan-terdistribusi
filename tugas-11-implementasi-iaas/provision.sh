#!/bin/bash
# Tugas 11 - Script Otomasi Perusahaan (FoodGo Custom Linux VM)
#
# Skenario yang dipilih:
#   1. Backup Otomatis Terjadwal (rsync mirror + arsip tar.gz + rotasi retensi + cron)
#      untuk melindungi data transaksi dan konfigurasi operasional FoodGo.

set -euo pipefail
export PATH="/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"

LOG_FILE="/opt/provision/provision.log"
CRON_EXEC_LOG="/opt/provision/cron_exec.log"
SOURCE_DIR="/data/foodgo/transaksi"
MIRROR_DIR="/data/backup/latest"
ARCHIVE_DIR="/data/backup/archives"
CRON_FILE="/etc/cron.d/foodgo-backup"
MAX_ARCHIVES=5

log() {
    echo "$(date '+%Y-%m-%d %H:%M:%S') - $1" | tee -a "$LOG_FILE"
}

inisialisasi_data_contoh() {
    mkdir -p "$SOURCE_DIR" "$MIRROR_DIR" "$ARCHIVE_DIR"
    if [ ! -f "$SOURCE_DIR/orders_harian.csv" ]; then
        cat <<'EOF' > "$SOURCE_DIR/orders_harian.csv"
order_id,user_id,merchant,total_rp,status
FG-1001,user1,Warung Nusantara,45000,COMPLETED
FG-1002,user2,Bakmi Jaya,32000,COMPLETED
FG-1003,user3,Kopi Senja,28000,COMPLETED
EOF
    fi

    if [ ! -f "$SOURCE_DIR/wallet_ledger.json" ]; then
        cat <<'EOF' > "$SOURCE_DIR/wallet_ledger.json"
{"service": "foodgo-ewallet", "region": "jakarta-primary", "saldo_tercatat": 105000}
EOF
    fi

    if [ ! -f "$SOURCE_DIR/service_config.env" ]; then
        cat <<'EOF' > "$SOURCE_DIR/service_config.env"
APP_ENV=production
REPLICA_MODE=read-your-writes
EOF
    fi
    log "Direktori sumber ($SOURCE_DIR) dan target ($ARCHIVE_DIR) siap."
}

jalankan_backup() {
    local timestamp
    timestamp=$(date '+%Y%m%d-%H%M%S')
    local archive_path="$ARCHIVE_DIR/foodgo-backup-${timestamp}.tar.gz"

    # Sinkronisasi mirror terbaru dengan rsync
    rsync -a --delete "$SOURCE_DIR/" "$MIRROR_DIR/"

    # Kompresi snapshot ke arsip bertanggal
    tar -czf "$archive_path" -C "$SOURCE_DIR" .
    local archive_size
    archive_size=$(du -h "$archive_path" | cut -f1)

    # Kebijakan retensi: simpan maksimal MAX_ARCHIVES arsip terbaru
    local archives=()
    mapfile -t archives < <(ls -1t "$ARCHIVE_DIR"/foodgo-backup-*.tar.gz 2>/dev/null || true)
    local total_archives=${#archives[@]}
    if [ "$total_archives" -gt "$MAX_ARCHIVES" ]; then
        for ((i=MAX_ARCHIVES; i<total_archives; i++)); do
            rm -f "${archives[$i]}"
            log "Retensi backup: menghapus arsip lama $(basename "${archives[$i]}")"
        done
    fi

    local sisa_arsip
    sisa_arsip=$(ls -1 "$ARCHIVE_DIR"/foodgo-backup-*.tar.gz 2>/dev/null | wc -l | tr -d ' ')
    log "Backup selesai: $(basename "$archive_path") (ukuran: $archive_size, total arsip tersimpan: $sisa_arsip)"
}

pasang_cron() {
    cat <<EOF > "$CRON_FILE"
SHELL=/bin/bash
PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
* * * * * root /opt/provision/provision.sh --backup-only >> $CRON_EXEC_LOG 2>&1
EOF
    chmod 0644 "$CRON_FILE"
    log "Jadwal cron terpasang di $CRON_FILE (interval setiap 1 menit)."
}

# Mode eksekusi terjadwal oleh daemon cron
if [ "${1:-}" = "--backup-only" ]; then
    log "[CRON] Menjalankan siklus backup terjadwal..."
    echo "FG-$(date '+%H%M%S'),user_auto,Merchant Auto,25000,COMPLETED" >> "$SOURCE_DIR/orders_harian.csv"
    jalankan_backup
    exit 0
fi

# Mode startup awal container (simulasi user-data script IaaS VM)
log "Provisioning dimulai - simulasi VM baru menyala (FoodGo Custom Linux VM)"
inisialisasi_data_contoh
log "Menjalankan backup awal (baseline snapshot)..."
jalankan_backup
pasang_cron
service cron start
log "Daemon cron aktif. Menunggu siklus backup otomatis berikutnya..."
log "Provisioning selesai - memantau $LOG_FILE secara real-time (Ctrl+C untuk berhenti)"

# Jaga container tetap hidup sekaligus streaming log baru ke terminal
tail -n 0 -f "$LOG_FILE"
