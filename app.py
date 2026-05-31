from flask import Flask, jsonify, redirect, render_template, request, session, url_for
import requests
from flask_cors import CORS
from dotenv import load_dotenv
import os
from functools import wraps

app = Flask(__name__)
CORS(app)
app.secret_key = os.getenv('APP_SECRET_KEY') # Importante para segurança

# Acessa a variável de ambiente
ESP32_IP = os.getenv('ESP_SERVER_IP')
USER = os.getenv('FLASK_SECRET_USER')
PASS = os.getenv('FLASK_SECRET_KEY')
TIMEOUT = 2.5  # segundos

# Este é o seu "segurança" (wrapper)
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('logged_in'):
            return redirect(url_for('login_page')) # Redireciona se não estiver logado
        return f(*args, **kwargs)
    return decorated_function

# Rota para carregar o seu HTML
@app.route('/')
def index():
    return render_template('login_page.html')

# Rota de Login
@app.route('/login_page', methods=['POST'])
def login():
    data = request.json
    # Em um projeto real, você buscaria isso num banco de dados
    password = data.get('password')
    
    if data.get('password') == app.secret_key:
        session['logged_in'] = True
        return jsonify({"success": True})
    return jsonify({"success": False}), 401

# Rota para a página de controle
@app.route('/controls')
@login_required # <-- A mágica acontece aqui!
def controls():
    # Segurança: Se o usuário não estiver logado, não deixa nem carregar a página
    if not session.get('logged_in'):
        return redirect(url_for('login_page')) # Volta para o login
    
    return render_template('controls.html')

@app.route('/logout', methods=['POST'])
def logout():
    session.clear()  # Isso apaga todos os dados da sessão (incluindo o 'logged_in')
    return jsonify({"success": True})

def chamar_esp(endpoint):
    try:
        # Enviando usuário e senha para o ESP32
        r = requests.get(f"{ESP32_IP}{endpoint}", auth=(USER, PASS), timeout=TIMEOUT)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        print(f"Erro na comunicação: {e}")
        return None

@app.route("/led/on", methods=['GET'])
def led_on():
    # 1. Proteção de Acesso
    if not session.get('logged_in'):
        return jsonify({"error": "Não autorizado"}), 401
    
    # 2. Comunicação com Hardware
    res = chamar_esp("/on")
    
    # 3. Tratamento de Resposta
    if res:
        # Se res já for um dicionário vindo da sua função chamar_esp
        return jsonify(res), 200
    else:
        # O hardware não respondeu (offline)
        return jsonify({"status": False, "error": "Hardware offline"}), 503 # 503 Service Unavailable é melhor que 200 aqui

@app.route("/led/off", methods=['GET'])
def led_off():
    res = chamar_esp("/off")
    return jsonify(res) if res else (jsonify({"status": True, "error": "offline"}), 200)

@app.route("/led/status")
@app.route("/health")
def status():
    res = chamar_esp("/status")
    if res:
        return jsonify({"status": res.get("status"), "online": True})
    return jsonify({"status": False, "online": False}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)