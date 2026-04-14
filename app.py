from flask import Flask, jsonify
import requests

app = Flask(__name__)

ESP32_IP = "http://192.168.0.105"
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
    else:
        return jsonify({"error": "ESP indisponível"}), 500


@app.route("/led/off")
def led_off():
    r = chamar_esp("/off")

    if r:
        return jsonify({"status": False})
    else:
        return jsonify({"error": "ESP indisponível"}), 500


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