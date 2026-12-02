/*
 * Aba "Centro de Comando": visão geral da colônia em tela cheia, no estilo HUD.
 * Globo de Marte no centro (ilustração) e painéis com os números do SIGIC.
 * Cada painel leva à aba que detalha aquele assunto.
 */
(function () {
  "use strict";
  const { D, MOD, CORES, COR_STATUS, nome, $, fmt, esc, listaNomes } = SIGIC;
  const G = SIGIC.graficos;

  /** Moldura de um painel HUD: número, título e a aba de destino. */
  const painel = (numero, titulo, destino, corpo) => `<article class="hud" data-ir="${destino}" tabindex="0">
      <header><span class="hud-n">${numero}</span><h3>${titulo}</h3><span class="hud-ir">abrir ▸</span></header>
      ${corpo}</article>`;

  function painelEnergia() {
    const ef = D.eficiencia.otimizado, b = D.balanco;
    const consumo = D.modulos.reduce((s, m) => s + m.consumo_kw, 0);
    return painel("01", "Energia", "energia", `<div class="hud-num">
        <div><b>${consumo}</b><small>kW consumo</small></div><div><b>${fmt(b.geracao_kw, 0)}</b><small>kW geração</small></div>
        <div><b>${fmt(ef.perda_kw, 2)}</b><small>kW perda</small></div><div><b>${fmt(ef.eficiencia_global * 100, 2)}</b><small>% eficiência</small></div></div>
      ${G.barras(D.modulos.filter(m => m.sigla !== D.fonte).sort((a, c) => c.consumo_kw - a.consumo_kw)
        .map(m => ({ rotulo: m.sigla.slice(0, 4), valor: m.consumo_kw, cor: CORES[m.tipo], texto: `${m.consumo_kw} kW` })), 30)}`);
  }

  function painelBateria() {
    const pontos = D.percentuais.map(p => [p, D.tempestade[`${p}|24`].sem_acao.autonomia_h]);
    return painel("02", "Bateria × geração solar", "simular", `
      <p class="hud-txt"><b>${D.bateria_kwh} kWh</b> guardados · autonomia hoje <b>${fmt(D.balanco.autonomia_h)} h</b></p>
      ${G.linha(pontos, { cor: "#fbbf24", rotuloX: "% da geração (poeira)", rotuloY: "autonomia (h)", casas: 0 })}`);
  }

  function painelModulos() {
    const linhas = D.modulos.map(m => `<tr><td><span class="bolinha" style="background:${CORES[m.tipo]}"></span>${esc(m.nome)}</td>
      <td class="n">${m.consumo_kw}</td><td class="n">P${m.prioridade}</td>
      <td><span class="bolinha" style="background:${COR_STATUS[m.status]}" title="${m.status}"></span></td></tr>`).join("");
    return painel("03", "Módulos", "rede", `<table class="hud-tabela"><tbody>${linhas}</tbody></table>`);
  }

  function painelCriticos() {
    const atual = D.analise.atual, depois = D.analise.expandida;
    const itens = atual.criticos.map(c => `<li><span class="alerta-txt">▲ ${esc(nome(c.modulo))}</span> isola ${esc(listaNomes(c.isolados.flat()))}</li>`).join("")
      + atual.pontes.map(([a, b]) => `<li><span class="alerta-txt">━ cabo</span> ${esc(nome(a))}–${esc(nome(b))}</li>`).join("");
    return painel("04", "Pontos críticos", "criticos", `<ul class="hud-lista">${itens}</ul>
      <p class="hud-txt ok-txt">Expansão +${D.expansao.metros} m de cabo: ${atual.criticos.length + atual.pontes.length} → ${depois.criticos.length + depois.pontes.length} pontos críticos</p>`);
  }

  function painelModelo() {
    const m = D.modelo.atual.HABITACAO;
    return painel("05", "Modelo · perda L(x)", "modelo", `
      <p class="hud-txt">Habitação ${fmt(m.potencia_kw, 0)} kW: <b>x* = ${fmt(m.x_analitico * 100)} %</b> pelo cabo direto,
        perda <b>−${fmt(m.economia_percentual)} %</b></p>
      ${G.linha(m.curva.map(([x, y]) => [x * 100, y]), { cor: "#f97316", marca: { x: m.x_analitico * 100, rotulo: "x*" },
        rotuloX: "% pela rota 1", rotuloY: "L(x) kW", casas: 2 })}`);
  }

  function painelMatriz() {
    return painel("06", "Matriz de adjacência", "rede", G.matrizDePontos(D.matriz, D.modulos.map(m => m.sigla)));
  }

  function faixaRota() {
    const r = D.rotas[`${D.fonte}|MEDICO|perda`], dist = D.rotas[`${D.fonte}|MEDICO|distancia`];
    return painel("07", "Rota de energia · Armazenamento → Suporte Médico (Dijkstra)", "rotas", `
      <p class="hud-rota">${r.caminho.map(s => `<span>${esc(MOD[s].nome)}</span>`).join("<i>▸</i>")}</p>
      <p class="hud-txt">Menor perda: <b>${fmt(r.custo)} %</b> em ${r.custos.distancia} m · o caminho mais curto
        (${dist.custo} m) perde ${fmt(dist.custos.perda)} %.</p>`);
  }

  function faixaGovernanca() {
    const t = D.tempestade["30|24"];
    return painel("08", "Log de governança · tempestade a 30 % por 24 h", "simular", `<ol class="hud-log">
      ${t.decisoes.map(([decisao, regra]) => `<li><b>${esc(decisao)}</b><span>${esc(regra)}</span></li>`).join("")}</ol>`);
  }

  function abrir() {
    $("comando").innerHTML = `
      <div class="coluna">${painelEnergia()}${painelBateria()}${painelModulos()}</div>
      <div class="coluna centro">
        <div class="globo-moldura">
          <span class="canto c1"></span><span class="canto c2"></span><span class="canto c3"></span><span class="canto c4"></span>
          <div class="globo-topo"><span>MARTE · COLÔNIA AURORA SIGER</span><span>${D.modulos.length} MÓDULOS · ${D.cabos.length} CABOS</span></div>
          <canvas id="globo" aria-label="Ilustração de Marte girando, com a colônia marcada"></canvas>
          <div class="globo-base"><span>ilustração estilizada</span><span>status: ${D.modulos.filter(m => m.status === "ativo").length}/${D.modulos.length} ativos</span></div>
        </div>
        ${faixaRota()}${faixaGovernanca()}
      </div>
      <div class="coluna">${painelCriticos()}${painelModelo()}${painelMatriz()}</div>`;
    $("comando").querySelectorAll("[data-ir]").forEach(el => {
      const ir = () => SIGIC.abrirAba(el.dataset.ir);
      el.addEventListener("click", ir);
      el.addEventListener("keydown", ev => { if (ev.key === "Enter") ir(); });
    });
    SIGIC.globo.iniciar($("globo"));
  }

  SIGIC.abas.comando = { titulo: "Centro de Comando", abrir, telaCheia: true };
})();
