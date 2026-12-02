/* Aba "Energia": fluxo a partir do Armazenamento, eficiência por módulo e balanço. */
(function () {
  "use strict";
  const { D, COR, nome, $, fmt, esc, rota } = SIGIC;
  const mapa = SIGIC.mapa, st = mapa.estado;

  function abrir() {
    const otimizado = D.eficiencia.otimizado, porDistancia = D.eficiencia.distancia, balanco = D.balanco;
    mapa.titulo("Fluxo de energia a partir do Armazenamento");
    mapa.legenda(`<span><i style="background:var(--ciano)"></i>rota de menor perda</span>`);
    st.criticos = false;

    const trilha = sigla => ({ caminho: rota(D.fonte, sigla, "perda").caminho, cor: COR.ciano });
    const todas = () => otimizado.linhas.map(l => ({ ...trilha(l.sigla), opacidade: 0.75 }));
    const mostrar = sigla => { st.selecionado = sigla; st.trilhas = sigla ? [trilha(sigla)] : todas(); mapa.desenhar(); };
    st.trilhas = todas();
    st.aoClicarModulo = sigla => mostrar(sigla === D.fonte ? null : sigla);

    const perdaPorDistancia = Object.fromEntries(porDistancia.linhas.map(l => [l.sigla, l.perda]));
    const linhas = otimizado.linhas.map(l => `<tr class="clicavel" data-mod="${l.sigla}"><td>${esc(nome(l.sigla))}</td>
      <td class="n">${l.consumo}</td><td class="n">${fmt(l.eficiencia * 100, 2)} %</td>
      <td class="n">${fmt(l.perda, 3)}</td><td class="n">${fmt(perdaPorDistancia[l.sigla], 3)}</td></tr>`).join("");
    const economiaDia = (porDistancia.perda_kw - otimizado.perda_kw) * 24;

    $("painel").innerHTML = `
      <h2>Eficiência da distribuição</h2>
      <p>Para entregar o consumo de um módulo, o Armazenamento envia <span class="mono">consumo ÷ eficiência da rota</span>.
      A eficiência multiplica o que sobra em cada cabo: <span class="mono">(1 − p₁)(1 − p₂)…</span></p>
      <div class="numeros">
        <div><b>${fmt(otimizado.perda_kw, 2)} kW</b><small>perda pela rota de menor perda</small></div>
        <div><b>${fmt(porDistancia.perda_kw, 3)} kW</b><small>perda pela rota de menor cabo</small></div>
        <div><b>${fmt(economiaDia, 2)} kWh</b><small>economia por dia</small></div>
        <div><b>${fmt(otimizado.eficiencia_global * 100, 2)} %</b><small>eficiência global</small></div></div>
      <table><thead><tr><th>Módulo</th><th class="n">kW</th><th class="n">Eficiência</th><th class="n">Perda kW</th>
        <th class="n">Menor cabo</th></tr></thead><tbody>${linhas}</tbody></table>
      <p class="fraco">Clique em uma linha (ou módulo) para ver a rota; clique no Armazenamento para ver todas.</p>
      <h3>Balanço de energia</h3>
      <div class="numeros">
        <div><b>${fmt(balanco.geracao_kw)} kW</b><small>geração</small></div>
        <div><b>${fmt(balanco.demanda_kw)} kW</b><small>demanda (consumo + perdas)</small></div>
        <div><b>${fmt(balanco.saldo_kw)} kW</b><small>saldo</small></div>
        <div><b>${fmt(balanco.autonomia_h)} h</b><small>bateria de ${D.bateria_kwh} kWh cobre</small></div></div>
      <p class="fraco">O déficit é coberto pela bateria do Armazenamento. Em tempestade de poeira, a geração cai: veja Simulações.</p>`;
    $("painel").querySelectorAll("tr[data-mod]").forEach(tr => tr.addEventListener("click", () => mostrar(tr.dataset.mod)));
  }

  SIGIC.abas.energia = { titulo: "Energia", abrir };
})();
