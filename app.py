from flask import Flask, jsonify
import requests
from flask_cors import CORS
from dotenv import load_dotenv
import os

app = Flask(__name__)
CORS(app)

# Acessa a variável de ambiente
ESP32_IP = os.getenv('ESP_SERVER_IP')
TIMEOUT = 2  # segundos


def chamar_esp(endpoint):
    try:
        r = requests.get(f"{ESP32_IP}{endpoint}", timeout=TIMEOUT)
        r.raise_for_status()
        return r
    except requests.exceptions.RequestException as e:
        print(f"Erro ao conectar com ESP: {e}")
        return None


@app.route("/led/on")
def led_on():
    r = chamar_esp("/on")
    if r:
        return jsonify({"status": True})
    return jsonify({"status": False, "error": "offline"}), 200 # Retorne 200 para evitar o .catch do JS

@app.route("/led/off")
def led_off():
    r = chamar_esp("/off")
    if r:
        return jsonify({"status": False})
    return jsonify({"status": True, "error": "offline"}), 200


@app.route("/led/status")
def status():
    r = chamar_esp("/status")

    if r:
        # assumindo que o ESP retorna "1" ou "0"
        estado = r.text.strip() == "1"
        return jsonify({"status": estado})
    else:
        return jsonify({"error": "ESP indisponível"}), 500

@app.route("/health")
def health():
    r = chamar_esp("/status")

    if r:
        return jsonify({"online": True})
    else:
        return jsonify({"online": False}), 500

if __name__ == "__main__":
    app.run(debug=True)