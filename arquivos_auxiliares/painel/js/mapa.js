/*
 * Mapa da colônia (SVG). Cada aba ajusta SIGIC.mapa.estado e chama desenhar().
 * O estado é reiniciado a cada troca de aba (reiniciar), sempre no MESMO
 * objeto, para as abas poderem guardar a referência.
 */
(function () {
  "use strict";
  const { D, MOD, CORES, COR_STATUS, $, fmt, esc } = SIGIC;

  const estado = {};
  let temporizador = null;

  function reiniciar() {
    parar();
    Object.assign(estado, {
      rede: "atual",          // "atual" ou "expandida" (com os cabos propostos)
      trilhas: [],            // rotas acesas: { caminho, cor, desloc, opacidade }
      removidoModulo: null,   // módulo retirado (falha/manutenção)
      removidoCabo: null,     // cabo retirado, "A|B"
      apagados: [],           // módulos sem energia ou desligados
      alertas: [],            // módulos com anel vermelho pulsando
      selecionado: null,
      selos: {},              // sigla -> número (ordem de visita da BFS/DFS)
      criticos: true,         // marcar módulos e cabos críticos
      aoClicarModulo: null,
      aoClicarCabo: null
    });
  }

  /** Repete fn a cada ms milissegundos (uma animação por vez). */
  function animar(fn, ms) {
    parar();
    temporizador = setInterval(() => { if (fn() === false) parar(); }, ms);
  }
  function parar() {
    if (temporizador) clearInterval(temporizador);
    temporizador = null;
  }

  const cabosDa = rede => rede === "expandida" ? D.cabos.concat(D.propostas) : D.cabos;
  const ehProposta = (a, b) => D.propostas.some(p => p[0] === a && p[1] === b);
  // Onde fica o rótulo do peso ao longo do cabo (0 = 1º módulo, 1 = 2º); padrão no meio.
  const POSICAO_ROTULO = { "USINA|PROCESSAMENTO": 0.45, "HABITACAO|MEDICO": 0.6 };

  /** Nomes longos viram duas linhas, quebrando no espaço mais perto do meio. */
  function quebrar(texto) {
    if (texto.length <= 14) return [texto];
    const meio = texto.length / 2;
    let corte = -1;
    for (let i = 0; i < texto.length; i++) {
      if (texto[i] === " " && (corte < 0 || Math.abs(i - meio) < Math.abs(corte - meio))) corte = i;
    }
    return [texto.slice(0, corte), texto.slice(corte + 1)];
  }

  function svgCabos(pontes) {
    let linhas = "", rotulos = "";
    const comPesos = $("chave-pesos").checked;
    for (const [a, b, dist, perda, lat] of cabosDa(estado.rede)) {
      const id = `${a}|${b}`, p1 = MOD[a], p2 = MOD[b];
      const proposta = ehProposta(a, b) ? " proposta" : "";
      const removido = estado.removidoCabo === id || estado.removidoModulo === a || estado.removidoModulo === b;
      const classe = "cabo" + (pontes.has(id) ? " ponte" : "") + proposta + (removido ? " removido" : "");
      linhas += `<g class="${classe}" data-cabo="${id}">`
        + `<line class="hit" x1="${p1.x}" y1="${p1.y}" x2="${p2.x}" y2="${p2.y}"/>`
        + `<line class="fio" x1="${p1.x}" y1="${p1.y}" x2="${p2.x}" y2="${p2.y}"/></g>`;
      if (comPesos) {
        const t = POSICAO_ROTULO[id] || 0.5;
        const mx = p1.x + (p2.x - p1.x) * t, my = p1.y + (p2.y - p1.y) * t;
        rotulos += `<g class="cabo${proposta}"><g class="peso">`
          + `<rect x="${mx - 53}" y="${my - 9.5}" width="106" height="19" rx="9.5"/>`
          + `<text x="${mx}" y="${my + 3.8}" text-anchor="middle">${dist} m · ${fmt(perda)} % · ${lat} ms</text></g></g>`;
      }
    }
    return { linhas, rotulos };
  }

  /** Rotas acesas, deslocadas na perpendicular para não se sobreporem. */
  function svgTrilhas() {
    let h = "";
    for (const tr of estado.trilhas) {
      const c = tr.caminho, d = tr.desloc || 0;
      for (let i = 0; i < c.length - 1; i++) {
        const p1 = MOD[c[i]], p2 = MOD[c[i + 1]];
        const dx = p2.x - p1.x, dy = p2.y - p1.y, L = Math.hypot(dx, dy);
        const nx = -dy / L * d, ny = dx / L * d;
        h += `<line class="trilha" x1="${p1.x + nx}" y1="${p1.y + ny}" x2="${p2.x + nx}" y2="${p2.y + ny}" `
          + `stroke="${tr.cor}" opacity="${tr.opacidade || 0.95}" filter="url(#brilho)"/>`;
      }
    }
    return h;
  }

  function svgModulos(criticos) {
    let h = "";
    for (const m of D.modulos) {
      const s = m.sigla, cor = CORES[m.tipo];
      const classe = "no" + (estado.removidoModulo === s ? " removido" : estado.apagados.includes(s) ? " apagado" : "");
      h += `<g class="${classe}" data-mod="${s}" transform="translate(${m.x},${m.y})">`;
      if (criticos.has(s)) h += `<circle class="anel-critico" r="44"/>`;
      if (estado.alertas.includes(s)) h += `<circle class="anel-alerta" r="50"/>`;
      if (estado.selecionado === s) h += `<circle class="anel-sel" r="40"/>`;
      h += `<circle class="corpo" r="33" fill="#0b1222" stroke="${cor}" filter="url(#brilho)"/>`
        + `<circle r="26" fill="${cor}" opacity="0.16"/>`
        + `<text y="-1" text-anchor="middle" fill="#fff" font-size="15" font-weight="800">${m.consumo_kw} kW</text>`
        + `<text y="15" text-anchor="middle" fill="${cor}" font-size="11" font-weight="700">P${m.prioridade}</text>`
        + `<circle cx="24" cy="-24" r="5" fill="${COR_STATUS[m.status]}"><title>${m.status}</title></circle>`;
      quebrar(m.nome).forEach((linha, i) => {
        h += `<text class="nome" y="${52 + i * 15}" text-anchor="middle">${esc(linha)}</text>`;
      });
      if (estado.selos[s] !== undefined) {
        h += `<g class="selo" transform="translate(-27,-27)"><circle r="12"/><text y="4" text-anchor="middle">${estado.selos[s]}</text></g>`;
      }
      h += `<title>${esc(m.nome)} · ${m.tipo}</title></g>`;
    }
    return h;
  }

  function desenhar() {
    const analise = D.analise[estado.rede];
    const criticos = new Set(estado.criticos ? analise.criticos.map(c => c.modulo) : []);
    const pontes = new Set(estado.criticos ? analise.pontes.map(p => p.join("|")) : []);
    const cabos = svgCabos(pontes);
    const svg = $("mapa");
    svg.innerHTML = `<defs><filter id="brilho" x="-50%" y="-50%" width="200%" height="200%">`
      + `<feGaussianBlur stdDeviation="6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>`
      + cabos.linhas + svgTrilhas() + cabos.rotulos + svgModulos(criticos);
    svg.classList.toggle("clicavel-cabo", !!estado.aoClicarCabo);
  }

  function legenda(extra = "") {
    $("legenda").innerHTML = Object.entries(CORES).map(([tipo, cor]) => `<span><i style="background:${cor}"></i>${tipo}</span>`).join("")
      + `<span><i style="background:transparent;border:2px dashed var(--vermelho)"></i>módulo/cabo crítico</span>`
      + `<span>● status: <b style="color:#34d399">ativo</b> / <b style="color:#fbbf24">alerta</b> / <b style="color:#94a3b8">manutenção</b></span>`
      + extra;
  }

  function titulo(texto) { $("mapa-titulo").textContent = texto; }

  // Cliques no mapa: delega para a aba aberta.
  $("mapa").addEventListener("click", ev => {
    const no = ev.target.closest("[data-mod]");
    if (no && estado.aoClicarModulo) { estado.aoClicarModulo(no.dataset.mod); return; }
    const cabo = ev.target.closest("[data-cabo]");
    if (cabo && estado.aoClicarCabo) estado.aoClicarCabo(cabo.dataset.cabo);
  });
  $("chave-pesos").addEventListener("change", desenhar);

  reiniciar();
  SIGIC.mapa = { estado, reiniciar, desenhar, legenda, titulo, animar, parar };
})();
