"""
Tugas 12 - Aplikasi Flask sederhana untuk dideploy ke platform PaaS.
"""

import os
import datetime
from flask import Flask, jsonify

app = Flask(__name__)

NAMA_KELOMPOK = "PANUS FULL WINTER" 


@app.route("/")
def index():
    server_time = datetime.datetime.now(datetime.timezone.utc).isoformat()
    return jsonify(
        {
            "nama_kelompok": NAMA_KELOMPOK,
            "service": "FoodGo PaaS Demo",
            "server_time_utc": server_time,
        }
    )


@app.route("/health")
def health():
    return jsonify(
        {
            "status": "ok",
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        }
    ), 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
