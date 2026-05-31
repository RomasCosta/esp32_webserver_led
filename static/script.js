const API = "http://127.0.0.1:5000";
let carregando = false;

async function fazerLogin() {
    const pass = document.getElementById('password').value;
    const response = await fetch('/login_page', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ password: pass })
    });

    if (response.ok) {
        // Redireciona o navegador para a rota /controls do seu Flask
        window.location.href = '/controls';
    } else {
        alert("Senha incorreta!");
    }
}

async function fazerLogout() {
    try {
        const response = await fetch('/logout', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });

        if (response.ok) {
            // Sucesso! Redireciona o usuário para a página inicial (login)
            window.location.href = '/'; 
        } else {
            alert("Erro ao tentar sair. Tente novamente.");
        }
    } catch (error) {
        console.error("Erro na comunicação:", error);
    }
}

async function alternar(elemento) {
    if (carregando) return;
    
    setLoading(true);
    const rota = elemento.checked ? "/led/on" : "/led/off";

    try {
        const res = await fetch(`${API}${rota}`);
        const data = await res.json();
        
        if (data.error) throw new Error("ESP Offline");
        
        atualizarInterface(data.status);
    } catch (e) {
        console.error("Erro:", e);
        elemento.checked = !elemento.checked; // Reverte o botão
        document.getElementById("status").innerText = "Erro de conexão";
    } finally {
        removerLoading();
    }
}

async function verificarEstadoGlobal() {
    if (carregando) return;
    try {
        const res = await fetch(`${API}/led/status`);
        const data = await res.json();
        
        atualizarInterface(data.status);
        
        const conexao = document.getElementById("conexao");
        conexao.innerText = data.online ? "🟢 Online" : "🔴 Offline";
        conexao.className = data.online ? "status-online" : "status-offline";
    } catch (err) {
        document.getElementById("conexao").innerText = "🔴 Offline";
    }
}

function atualizarInterface(estaLigado) {
    const status = document.getElementById("status");
    const toggle = document.getElementById("toggle");

    toggle.checked = estaLigado;
    status.innerText = "Status: " + (estaLigado ? "Ligado" : "Desligado");
    status.className = estaLigado ? "status-on" : "status-off";
}

function setLoading(estado) {
    carregando = true;
    document.querySelector(".switch").classList.add("loading");
    document.getElementById("status").innerText = "Atualizando...";
}

function removerLoading() {
    carregando = false;
    document.querySelector(".switch").classList.remove("loading");
}

window.onload = () => {
    // Configura o evento de clique no botão
    const toggle = document.getElementById("toggle");
    toggle.addEventListener('change', () => alternar(toggle));

    // Faz a primeira checagem de estado
    verificarEstadoGlobal();
    
    // Inicia o monitoramento periódico
    setInterval(verificarEstadoGlobal, 5000);
};