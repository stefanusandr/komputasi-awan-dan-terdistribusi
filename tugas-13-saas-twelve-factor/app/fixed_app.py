"""
Tugas 13 - Contoh Aplikasi "Sesudah" Audit Twelve-Factor App

Versi perbaikan dari bad_app.py yang mematuhi prinsip Twelve-Factor App:
- Factor II: Dependencies dideklarasikan secara eksplisit di requirements.txt.
- Factor III: Konfigurasi (DATABASE_URL, PAYMENT_API_KEY, LOG_PATH) 
  diambil dari environment variable, bukan di-hardcode.
"""

import os
import requests


def get_required_env(var_name: str) -> str:
    """
    Mengambil environment variable dan memastikan nilainya ada.
    Menerapkan prinsip 'fail-fast' agar aplikasi tidak gagal secara diam-diam.
    """
    value = os.getenv(var_name)
    if value is None:
        raise ValueError(
            f"Konfigurasi lingkungan '{var_name}' tidak ditemukan. "
            "Silakan atur environment variable sebelum menjalankan aplikasi."
        )
    return value


# Factor III: Config disimpan di environment variable, bukan di kode
DATABASE_URL = get_required_env("DATABASE_URL")
PAYMENT_API_KEY = get_required_env("PAYMENT_API_KEY")
LOG_PATH = get_required_env("LOG_PATH")


def kirim_notifikasi_pembayaran(user_id, jumlah):
    """Kirim notifikasi ke payment gateway eksternal."""
    response = requests.post(
        "https://api.paymentgateway.example.com/v1/notify",
        headers={"Authorization": f"Bearer {PAYMENT_API_KEY}"},
        json={"user_id": user_id, "jumlah": jumlah},
    )
    return response.status_code


def catat_log(pesan):
    # Catatan: Sesuai Factor XI (Logs), idealnya log ditulis ke stdout.
    # Namun, untuk memperbaiki Factor III (Config) dari bad_app.py, 
    # path log sekarang bersifat dinamis melalui environment variable.
    with open(LOG_PATH, "a") as f:
        f.write(pesan + "\n")


if __name__ == "__main__":
    print(f"Menghubungkan ke database: {DATABASE_URL}")
    catat_log("Aplikasi dimulai")