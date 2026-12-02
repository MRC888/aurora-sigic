/* Aba "Simulações": tempestade de poeira (racionamento) e manutenção de módulo. */
(function () {
  "use strict";
  const { D, COR, nome, vital, $, fmt, esc, caminhoHTML, listaNomes, opcoesModulos } = SIGIC;
  const mapa = SIGIC.mapa, st = mapa.estado;

  const horas = h => h === null ? "" : " h";  // autonomia null = ilimitada (sem unidade)

  function textoManutencao(modulo) {
    const r = D.manutencao[modulo];
    st.removidoModulo = modulo; st.alertas = r.sem_energia;
    st.trilhas = r.rotas_alteradas.map(([, , depois]) => ({ caminho: depois, cor: COR.ambar }));
    const vitais = r.sem_energia.filter(vital);
    const desvios = r.rotas_alteradas.map(([destino, antes, depois]) => `<p><b>Rota desviada para ${esc(nome(destino))}</b><br>
      <span class="rota fraco">antes: ${caminhoHTML(antes)}</span><br><span class="rota">depois: ${caminhoHTML(depois)}</span></p>`).join("");
    return `<div class="controles"><label>Módulo em manutenção <select id="modulo">${opcoesModulos(modulo)}</select></label></div>
      ${r.sem_energia.length ? `<div class="aviso vermelho"><b>Ficam sem energia:</b> ${esc(listaNomes(r.sem_energia))}.</div>`
        : `<div class="aviso verde">Nenhum módulo fica sem energia: a rede tem caminho alternativo.</div>`}
      ${vitais.length ? `<div class="aviso vermelho"><b>Bloqueio de governança:</b> ${esc(listaNomes(vitais))} é vital.
        Antes desta manutenção, instalar cabo provisório (regra: nenhuma manutenção deixa módulo vital sem energia).</div>` : ""}
      ${desvios}
      <div class="numeros"><div><b>${fmt(r.perda_antes_kw, 3)} kW</b><small>perda antes</small></div>
        <div><b>${fmt(r.perda_depois_kw, 3)} kW</b><small>perda durante a manutenção</small></div></div>`;
  }

  function textoTempestade(percentual, duracao) {
    const t = D.tempestade[`${percentual}|${duracao}`];
    st.apagados = t.desligados;
    const semAcao = t.sem_acao, final = t.final;
    const decisoes = t.decisoes.map(([decisao, regra]) => `<p>→ <b>${esc(decisao)}</b><br><span class="fraco">${esc(regra)}</span></p>`).join("");
    return `<p>A poeira reduz a geração solar. O SIGIC monta um <b>plano de racionamento</b> com regras explicáveis:</p>
      <ol class="fraco"><li>módulo vital (P5) nunca é desligado pelo sistema;</li>
        <li>desliga primeiro a menor prioridade; empate → o que consome mais;</li>
        <li>para assim que a bateria cobre o período;</li><li>se só restarem vitais, ALERTA CRÍTICO para decisão humana.</li></ol>
      <div class="controles">
        <label>Geração <input type="range" id="pct" min="0" max="100" step="10" value="${percentual}"> <b class="mono">${percentual} %</b></label>
        <label>por <select id="horas">${D.duracoes.map(h => `<option${h === duracao ? " selected" : ""}>${h}</option>`).join("")}</select> h</label></div>
      <div class="numeros"><div><b>${fmt(semAcao.geracao_kw)} kW</b><small>geração</small></div>
        <div><b>${fmt(semAcao.autonomia_h)}${horas(semAcao.autonomia_h)}</b><small>autonomia sem ação</small></div>
        <div><b>${fmt(final.autonomia_h)}${horas(final.autonomia_h)}</b><small>autonomia com o plano</small></div></div>
      ${t.desligados.length ? "" : `<div class="aviso verde">Nenhum desligamento necessário: a bateria cobre o período.</div>`}
      ${decisoes ? `<h3>Decisões (log de governança)</h3>${decisoes}` : ""}
      ${t.critico ? `<div class="aviso vermelho"><b>Situação crítica:</b> só restam módulos vitais e a bateria não cobre ${duracao} h.
        Decisão humana necessária (reduzir consumo dentro dos módulos vitais ou acionar reserva de emergência).</div>` : ""}
      <p class="fraco">No terminal (opção 9), o plano só é aplicado com a confirmação do operador: humano no controle.</p>`;
  }

  function abrir() {
    let modo = "tempestade", modulo = "HABITACAO", percentual = 30, duracao = 24;
    st.criticos = false;
    st.aoClicarModulo = sigla => { modo = "manutencao"; modulo = sigla; montar(); };

    function montar() {
      Object.assign(st, { apagados: [], alertas: [], trilhas: [], removidoModulo: null, selecionado: null });
      let corpo;
      if (modo === "manutencao") {
        mapa.titulo("Manutenção · clique em um módulo");
        mapa.legenda(`<span><i style="background:var(--ambar)"></i>rota desviada</span>`);
        corpo = textoManutencao(modulo);
      } else {
        mapa.titulo("Tempestade de poeira · módulos desligados ficam apagados");
        mapa.legenda();
        corpo = textoTempestade(percentual, duracao);
      }
      $("painel").innerHTML = `<h2>Simulações operacionais</h2>
        <div class="controles">
          <button class="botao${modo === "tempestade" ? " ativo" : ""}" data-m="tempestade">Tempestade de poeira</button>
          <button class="botao${modo === "manutencao" ? " ativo" : ""}" data-m="manutencao">Manutenção de módulo</button></div>
        ${corpo}`;
      $("painel").querySelectorAll("[data-m]").forEach(b => b.addEventListener("click", () => { modo = b.dataset.m; montar(); }));
      if (modo === "manutencao") {
        $("modulo").addEventListener("change", e => { modulo = e.target.value; montar(); });
      } else {
        // Enquanto arrasta, só atualiza o número; recalcula ao soltar.
        $("pct").addEventListener("input", e => { e.target.nextElementSibling.textContent = e.target.value + " %"; });
        $("pct").addEventListener("change", e => { percentual = Number(e.target.value); montar(); $("pct").focus(); });
        $("horas").addEventListener("change", e => { duracao = Number(e.target.value); montar(); });
      }
      mapa.desenhar();
    }
    montar();
  }

  SIGIC.abas.simular = { titulo: "Simulações", abrir };
})();
