"""
Tugas 10 - Load Test Sederhana

Mengirim banyak request konkuren ke Load Balancer (http://localhost:8080)
dan menghitung berapa kali masing-masing instance app menangani request,
untuk membuktikan distribusi beban.
"""

import urllib.request
import threading
import time
from collections import Counter

TARGET_URL = "http://localhost:8080/"
TOTAL_REQUESTS = 300
CONCURRENCY = 30

hasil = Counter()
lock = threading.Lock()
semaphore = threading.Semaphore(CONCURRENCY)


def kirim_request():
    # TODO 1 & 2: lakukan GET request ke TARGET_URL, baca body response
    # (yang berisi INSTANCE_ID dari app/app.py), lalu update `hasil`
    # (Counter) dengan lock supaya thread-safe.
    with semaphore:
        try:
            req = urllib.request.Request(
                TARGET_URL,
                headers={"User-Agent": "TicketGo-LoadTester/1.0"}
            )
            with urllib.request.urlopen(req, timeout=5) as resp:
                body = resp.read().decode("utf-8")
                # Ekstrak instance_id dari body: format "Ditangani oleh instance: <INSTANCE_ID>\n"
                instance_id = "UNKNOWN"
                if "Ditangani oleh instance:" in body:
                    instance_id = body.split("Ditangani oleh instance:")[1].strip()
                elif body.strip():
                    instance_id = body.strip()
                with lock:
                    hasil[instance_id] += 1
        except Exception as e:
            with lock:
                hasil[f"ERROR ({type(e).__name__})"] += 1


def main():
    print(f"Mengirim {TOTAL_REQUESTS} request dengan concurrency {CONCURRENCY} ke {TARGET_URL} ...")
    start = time.time()

    threads = []
    for _ in range(TOTAL_REQUESTS):
        t = threading.Thread(target=kirim_request)
        threads.append(t)
        t.start()
        # TODO 3: batasi jumlah thread aktif bersamaan sesuai CONCURRENCY (menggunakan Semaphore)

    for t in threads:
        t.join()

    durasi = time.time() - start
    print(f"\nSelesai dalam {durasi:.2f} detik")
    print("Distribusi beban per instance:")
    total_berhasil = 0
    for instance_id, jumlah in hasil.most_common():
        persentase = (jumlah / TOTAL_REQUESTS) * 100
        print(f"  {instance_id}: {jumlah} request ({persentase:.1f}%)")
        if not instance_id.startswith("ERROR"):
            total_berhasil += jumlah

    print(f"Total request berhasil: {total_berhasil}/{TOTAL_REQUESTS}")


if __name__ == "__main__":
    main()
