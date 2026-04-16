const API = "http://127.0.0.1:5000";

let carregando = false;
let loadingStart = 0;
const MIN_LOADING_TIME = 300; // ms

function alternar(elemento) {
    if (carregando) return;

    setLoading(true);

    if (elemento.checked) {
        ligar();
    } else {
        desligar();
    }
}

function ligar() {
    fetch(`${API}/led/on`)
        .then(() => atualizar())
        .catch(erro)
        .finally(finalizarLoading);
}

function desligar() {
    fetch(`${API}/led/off`)
        .then(() => atualizar())
        .catch(erro)
        .finally(finalizarLoading);
}

function atualizar() {
    // SE estiver carregando (esperando ligar/desligar), não atualiza o botão agora
    if (carregando) return Promise.resolve(); 

    return fetch(`${API}/led/status`)
        .then(res => res.json())
        .then(data => {
            const status = document.getElementById("status");
            const toggle = document.getElementById("toggle");

            // Só atualiza o check se não estivermos no meio de uma transição
            if (!carregando) {
                toggle.checked = data.status;
                status.innerText = "Status: " + (data.status ? "Ligado" : "Desligado");
                status.className = data.status ? "status-on" : "status-off";
            }
        })
        .catch(() => {
            // Em caso de erro na rota de status, não limpa tudo, só avisa
            console.log("Erro ao buscar status do LED");
        });
}

function setLoading(estado) {
    carregando = estado;

    const switchEl = document.querySelector(".switch");
    const status = document.getElementById("status");

    if (estado) {
        loadingStart = Date.now();
        switchEl.classList.add("loading");
        status.innerText = "Atualizando...";
    }
}

function finalizarLoading() {
    const tempoPassado = Date.now() - loadingStart;
    const tempoRestante = MIN_LOADING_TIME - tempoPassado;

    if (tempoRestante > 0) {
        setTimeout(removerLoading, tempoRestante);
    } else {
        removerLoading();
    }
}

function removerLoading() {
    carregando = false;
    document.querySelector(".switch").classList.remove("loading");
}

function erro() {
    document.getElementById("status").innerText = "Erro de conexao";
}

function verificarConexao() {
    fetch(`${API}/health`)
        .then(res => {
            if (!res.ok) throw new Error();
            return res.json();
        })
        .then(data => {
            const el = document.getElementById("conexao");

            if (data.online) {
                el.innerText = "🟢 Online";
                el.className = "status-online";
            } else {
                el.innerText = "🔴 Offline";
                el.className = "status-offline";
            }
        })
        .catch(() => {
            const el = document.getElementById("conexao");
            el.innerText = "🔴 Offline";
            el.className = "status-offline";
        });
}

window.onload = () => {
    atualizar();          // já atualiza estado do LED
    verificarConexao();   // verifica conexão inicial

    // verifica a cada 3 segundos
    setInterval(verificarConexao, 3000);
};