// O painel do Viking (D77): a esfera e o que se atualiza sozinho. Sem biblioteca e sem build.
// - a cada segundo, GET /agora: o estado da voz, a palavra, a hora e a data;
// - a cada 30 s, GET /faixa: os pedidos (D83) e os 4 resumos, já escapados pelo servidor (tela.py);
// - sem resposta do servidor, a tela diz "Sem conexão com o painel" no lugar da palavra.
// A P3 troca a pergunta da voz por um canal da ponte, com o envelope de volume de verdade.
// Desde a D81 a página age em duas coisas, só pelo clique do dono:
// - o interruptor da Casa: POST /acao/casa, e a faixa é lida de novo (o estado é o que o HA diz);
// - concluir um lembrete: o item vira "Concluído · Desfazer" por 5 s e só então sai o POST
//   /acao/lembrete; fechar a página antes disso não conclui nada.
// Desde a D83, os pedidos de outra app (MCP) na faixa de cima:
// - Aprovar: o item vira "Aprovado · Desfazer" por 5 s e só então sai o POST /acao/pedido;
// - Recusar: o POST sai na hora. A página manda só o id; o código de aprovação nunca chega aqui.
// Cada POST leva a ficha deste painel (a meta viking-ficha); sem ela o servidor recusa.
"use strict";
{
  const ESTADOS = ["pronto", "ouvindo", "pensando", "falando", "erro", "desligado"];
  const canvas = document.getElementById("esfera");
  const palavra = document.getElementById("palavra");
  const hora = document.getElementById("hora");
  const data = document.getElementById("data");
  const faixa = document.getElementById("faixa");
  const reduzido = window.matchMedia("(prefers-reduced-motion: reduce)");
  let estado = ESTADOS.includes(document.body.dataset.voz) ? document.body.dataset.voz : "desligado";

  // As cores saem dos tokens (OKLCH); o canvas recebe o rgb que o navegador calcula.
  const RGB = {};
  {
    const amostra = document.createElement("canvas");
    amostra.width = amostra.height = 1;
    const c = amostra.getContext("2d", { willReadFrequently: true });
    const estilo = getComputedStyle(document.documentElement);
    for (const e of ESTADOS) {
      c.clearRect(0, 0, 1, 1);
      c.fillStyle = estilo.getPropertyValue(`--esfera-${e}`).trim() || "#888";
      c.fillRect(0, 0, 1, 1);
      const [r, g, b] = c.getImageData(0, 0, 1, 1).data;
      RGB[e] = `${r}, ${g}, ${b}`;
    }
  }

  // A esfera: 420 pontos (Fibonacci), girando; cada estado tem o seu movimento (marca.md).
  const N = 420;
  const PONTOS = Array.from({ length: N }, (_, i) => {
    const y = 1 - (i / (N - 1)) * 2, r = Math.sqrt(1 - y * y), t = i * 2.399963;
    return [Math.cos(t) * r, y, Math.sin(t) * r];
  });
  const ctx = canvas.getContext("2d");

  function medir() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const lado = Math.round(canvas.clientWidth * dpr);
    if (lado > 0 && canvas.width !== lado) canvas.width = canvas.height = lado;
  }

  // Na P1 o volume da fala é inventado; na P3 vem da ponte (o RMS do áudio, nunca o texto).
  const volume = (t) => 0.5 + 0.5 * Math.sin(t * 9) * Math.sin(t * 2.3 + 1) * Math.abs(Math.sin(t * 0.7));

  function desenhar(t) {
    const W = canvas.width, H = canvas.height, cx = W / 2, cy = H / 2, base = Math.min(W, H) * 0.3;
    ctx.clearRect(0, 0, W, H);
    const e = estado, cor = RGB[e];
    let raio = base, giro = t * 0.25, ponto = base * 0.0135, alfa = 0.85, tremor = 0;
    if (e === "pronto") raio = base * (0.98 + 0.035 * Math.sin(t * 1.2));
    if (e === "ouvindo") { raio = base * (1.1 + 0.025 * Math.sin(t * 3)); ponto *= 1.2; }
    if (e === "pensando") giro = t * 1.4;
    if (e === "falando") raio = base * (0.96 + 0.19 * volume(t));
    if (e === "erro") { raio = base * 0.93; giro = 0.3; tremor = base * 0.02; }
    if (e === "desligado") { raio = base * 0.93; giro = 0.3; alfa = 0.45; }
    if (e !== "desligado") {
      // o halo: o único brilho da tela
      const g = ctx.createRadialGradient(cx, cy, raio * 0.1, cx, cy, raio * 1.35);
      g.addColorStop(0, `rgba(${cor}, 0.25)`);
      g.addColorStop(1, `rgba(${cor}, 0)`);
      ctx.fillStyle = g;
      ctx.beginPath(); ctx.arc(cx, cy, raio * 1.35, 0, 7); ctx.fill();
    }
    const cg = Math.cos(giro), sg = Math.sin(giro), ci = Math.cos(0.35), si = Math.sin(0.35);
    ctx.fillStyle = `rgb(${cor})`;
    for (let i = 0; i < N; i++) {
      const [x, y, z] = PONTOS[i];
      const x1 = x * cg + z * sg, z1 = -x * sg + z * cg;
      const y1 = y * ci - z1 * si, z2 = y * si + z1 * ci;
      const prof = (z2 + 1) / 2;
      const desvio = tremor ? Math.sin(t * 40 + i) * tremor : 0;
      ctx.globalAlpha = alfa * (0.25 + 0.75 * prof);
      ctx.beginPath();
      ctx.arc(cx + x1 * raio + desvio, cy + y1 * raio, ponto * (0.6 + prof), 0, 7);
      ctx.fill();
    }
    ctx.globalAlpha = 1;
  }

  function quadro(ms) {
    desenhar(ms / 1000);
    if (!reduzido.matches) requestAnimationFrame(quadro);
  }

  function mostrar(novo, texto) {
    const valido = ESTADOS.includes(novo) ? novo : "desligado";
    if (palavra.textContent !== texto) palavra.textContent = texto;
    if (valido !== estado) {
      estado = valido;
      document.body.dataset.voz = valido;
    }
    canvas.setAttribute("aria-label", `Esfera da voz: ${texto}`);
    if (reduzido.matches) desenhar(0);
  }

  let semConexao = false;
  function conexao(ok) {
    if (ok === !semConexao) return;
    semConexao = !ok;
    if (ok) delete document.body.dataset.semConexao;
    else {
      document.body.dataset.semConexao = "";
      mostrar("desligado", "Sem conexão com o painel");
    }
  }

  async function perguntarAgora() {
    try {
      const r = await fetch("/agora", { cache: "no-store" });
      if (!r.ok) throw new Error(String(r.status));
      const d = await r.json();
      conexao(true);
      mostrar(d.voz, d.palavra);
      if (hora.textContent !== d.hora) hora.textContent = d.hora;
      if (data.textContent !== d.data) data.textContent = d.data;
    } catch {
      conexao(false);
    }
  }

  async function atualizarFaixa() {
    // com um clique a caminho (um lembrete, um pedido aprovado), a troca da faixa apagaria o
    // "Desfazer", e o POST sairia sem o dono poder voltar atrás: espera. O último a sair troca.
    if (pendentes.size) return;
    try {
      const r = await fetch("/faixa", { cache: "no-store" });
      if (!r.ok) throw new Error(String(r.status));
      const html = await r.text();
      conexao(true);
      if (html === faixa.dataset.ultimo) return;
      // o detalhe aberto continua aberto depois da troca
      const abertos = new Set([...faixa.querySelectorAll("details[open]")].map((d) => d.dataset.chave));
      faixa.innerHTML = html; // escapado no servidor (tela.py), e a CSP não roda script inline
      faixa.dataset.ultimo = html;
      for (const d of faixa.querySelectorAll("details")) if (abertos.has(d.dataset.chave)) d.open = true;
    } catch {
      conexao(false);
    }
  }

  // --- agir (D81) ---
  const ficha = document.querySelector('meta[name="viking-ficha"]').content;
  const aviso = document.getElementById("aviso");
  const pendentes = new Map(); // "lembrete:id" ou "pedido:id" -> o temporizador do POST
  const ESPERA_MS = 5000;
  let avisoSome = 0;

  function avisar(texto) {
    aviso.textContent = texto;
    aviso.hidden = false;
    clearTimeout(avisoSome);
    avisoSome = setTimeout(() => { aviso.hidden = true; aviso.textContent = ""; }, 7000);
  }

  async function agir(rota, corpo) {
    let ok = false;
    try {
      const r = await fetch(rota, {
        method: "POST",
        cache: "no-store",
        headers: { "Content-Type": "application/json", "X-Viking-Ficha": ficha },
        body: JSON.stringify(corpo),
      });
      const d = await r.json().catch(() => ({}));
      ok = r.ok && d.ok === true;
      if (!ok) avisar(`Não deu: ${d.motivo || "o painel recusou o pedido"}.`);
    } catch {
      avisar("Não deu: sem conexão com o painel.");
    }
    // a página mudou sozinha (um item escondido, o "Aprovado"): a próxima leitura troca a faixa
    // mesmo que o servidor devolva o mesmo HTML. Sem isto, um "Aprovado" que falhou ficava na tela.
    delete faixa.dataset.ultimo;
    await atualizarFaixa();
    return ok;
  }

  async function acionar(botao) {
    if (botao.getAttribute("aria-busy") === "true") return;
    botao.setAttribute("aria-busy", "true");
    const ligar = botao.getAttribute("aria-checked") !== "true";
    const ok = await agir("/acao/casa", { id: botao.dataset.id, ligar });
    // com outro clique a caminho a faixa não foi trocada: o interruptor mostra o que ficou
    if (ok && botao.isConnected) {
      botao.setAttribute("aria-checked", String(ligar));
      botao.dataset.estado = ligar ? "ligado" : "desligado";
      botao.textContent = ligar ? "ON" : "OFF";
    }
    // a faixa foi trocada: o foco volta ao mesmo interruptor
    const novo = [...faixa.querySelectorAll("button.switch")].find((b) => b.dataset.id === botao.dataset.id);
    botao.removeAttribute("aria-busy");
    if (novo) novo.focus();
  }

  // O clique que espera 5 s com "Desfazer": `escondidos` somem enquanto isso (o botão, ou o par
  // Aprovar/Recusar), e o POST só sai no fim.
  function comDesfazer(chave, item, escondidos, dizer, rota, corpo) {
    if (pendentes.has(chave)) return;
    item.dataset.saindo = "";
    const desfazer = document.createElement("button");
    desfazer.type = "button";
    desfazer.className = "desfazer";
    desfazer.textContent = "Desfazer";
    const dito = document.createElement("span");
    dito.className = "apoio concluido";
    dito.textContent = dizer;
    for (const e of escondidos) e.hidden = true;
    item.append(dito, desfazer);
    desfazer.focus();
    const sair = () => {
      clearTimeout(pendentes.get(chave));
      pendentes.delete(chave);
    };
    desfazer.addEventListener("click", () => {
      sair();
      delete item.dataset.saindo;
      dito.remove();
      desfazer.remove();
      for (const e of escondidos) e.hidden = false;
      const primeiro = escondidos[0];
      const alvo = primeiro.matches("button") ? primeiro : primeiro.querySelector("button");
      if (alvo) alvo.focus();
    });
    pendentes.set(chave, setTimeout(async () => {
      sair();
      await agir(rota, corpo);
    }, ESPERA_MS));
  }

  function concluir(botao) {
    const id = botao.dataset.id;
    comDesfazer(`lembrete:${id}`, botao.closest("li"), [botao], "Concluído", "/acao/lembrete", { id });
  }

  function aprovar(botao) {
    const id = botao.dataset.id;
    const par = botao.closest(".decidir");
    comDesfazer(`pedido:${id}`, botao.closest("li"), [par], "Aprovado", "/acao/pedido", { id, aprovar: true });
  }

  async function recusar(botao) {
    if (botao.getAttribute("aria-busy") === "true") return;
    botao.setAttribute("aria-busy", "true");
    const ok = await agir("/acao/pedido", { id: botao.dataset.id, aprovar: false });
    botao.removeAttribute("aria-busy");
    // com outro clique a caminho a faixa não foi trocada: o recusado some já
    const item = botao.closest("li");
    if (ok && item) item.hidden = true;
  }

  faixa.addEventListener("click", (ev) => {
    const botao = ev.target.closest("button[data-acao]");
    if (!botao || !faixa.contains(botao)) return;
    if (botao.dataset.acao === "casa") acionar(botao);
    if (botao.dataset.acao === "lembrete") concluir(botao);
    if (botao.dataset.acao === "aprovar") aprovar(botao);
    if (botao.dataset.acao === "recusar") recusar(botao);
  });

  // O detalhe aberto fecha com Esc (o foco volta ao resumo) e, na tela larga, onde ele flutua por
  // cima da esfera, com um clique fora da faixa. No celular, um toque para rolar não fecha nada.
  const larga = window.matchMedia("(min-width: 1101px)");
  const fecharTodos = () => { for (const d of faixa.querySelectorAll("details[open]")) d.open = false; };
  document.addEventListener("keydown", (ev) => {
    if (ev.key !== "Escape") return;
    const dentro = document.activeElement && document.activeElement.closest("details[open]");
    fecharTodos();
    if (dentro) dentro.querySelector("summary").focus();
  });
  // um botão que some ao ser clicado (o Desfazer) já não está na faixa quando o clique chega aqui
  document.addEventListener("click", (ev) => {
    if (larga.matches && ev.target.isConnected && !faixa.contains(ev.target)) fecharTodos();
  });

  medir();
  new ResizeObserver(() => { medir(); if (reduzido.matches) desenhar(0); }).observe(canvas);
  reduzido.addEventListener("change", () => { if (!reduzido.matches) requestAnimationFrame(quadro); else desenhar(0); });
  if (reduzido.matches) desenhar(0); else requestAnimationFrame(quadro);
  perguntarAgora();
  setInterval(perguntarAgora, 1000);
  setInterval(atualizarFaixa, 30000);
}
