/* Aba "Rede e módulos": o grafo, a tabela de módulos e a matriz de adjacência. */
(function () {
  "use strict";
  const { D, MOD, SIGLAS, CORES, COR_STATUS, COR, nome, $, fmt, esc, caminhoHTML, listaNomes, rota } = SIGIC;
  const mapa = SIGIC.mapa, st = mapa.estado;

  function abrir() {
    mapa.titulo("Mapa da rede · clique em um módulo");
    st.aoClicarModulo = sigla => { st.selecionado = sigla; mostrarModulo(sigla); mapa.desenhar(); };
    mostrarVisaoGeral();
  }

  function mostrarVisaoGeral() {
    const linhas = D.modulos.map(m => `<tr class="clicavel" data-mod="${m.sigla}">
      <td><span class="bolinha" style="background:${CORES[m.tipo]}"></span>${esc(m.nome)}</td>
      <td class="n">${m.consumo_kw}</td><td class="n">${m.prioridade}</td><td class="n">${m.capacidade_kwh}</td>
      <td class="n">${m.comunicacao}</td><td style="color:${COR_STATUS[m.status]}">${m.status}</td></tr>`).join("");
    const cabecalho = SIGLAS.map(s => `<th title="${esc(nome(s))}">${s.slice(0, 3)}</th>`).join("");
    const matriz = D.matriz.map((linha, i) => `<tr><th>${SIGLAS[i].slice(0, 3)}</th>`
      + linha.map(v => `<td class="${v ? "um" : ""}">${v}</td>`).join("") + "</tr>").join("");

    $("painel").innerHTML = `
      <h2>A colônia como grafo</h2>
      <p>Cada <b>módulo</b> é um vértice e cada <b>cabo</b> de energia e dados é uma aresta. O grafo é
      <b>não direcionado</b> (o cabo funciona nos dois sentidos) e <b>ponderado</b>: cada cabo tem
      distância (m), perda de energia (%) e latência (ms).</p>
      <div class="numeros"><div><b>${D.modulos.length}</b><small>módulos (vértices)</small></div>
        <div><b>${D.cabos.length}</b><small>cabos (arestas)</small></div>
        <div><b>${D.componentes.length}</b><small>componente conexa</small></div></div>
      <h3>Módulos · clique para consultar</h3>
      <table><thead><tr><th>Módulo</th><th class="n">kW</th><th class="n">Prio</th><th class="n">kWh</th>
        <th class="n">Com/h</th><th>Status</th></tr></thead><tbody>${linhas}</tbody></table>
      <details><summary>Matriz de adjacência (1 = existe cabo)</summary>
        <table class="matriz"><tr><th></th>${cabecalho}</tr>${matriz}</table>
        <p class="fraco">A matriz é simétrica porque o grafo não é direcionado. O Dijkstra usa a matriz de pesos;
        BFS e DFS usam a lista de adjacência.</p></details>`;
    $("painel").querySelectorAll("tr[data-mod]").forEach(tr =>
      tr.addEventListener("click", () => st.aoClicarModulo(tr.dataset.mod)));
  }

  function mostrarModulo(sigla) {
    const m = MOD[sigla];
    const vizinhos = D.cabos.filter(c => c[0] === sigla || c[1] === sigla)
      .map(c => `<tr><td>${esc(nome(c[0] === sigla ? c[1] : c[0]))}</td><td class="n">${c[2]} m</td>
        <td class="n">${fmt(c[3])} %</td><td class="n">${c[4]} ms</td></tr>`).join("");
    const critico = D.analise.atual.criticos.find(c => c.modulo === sigla);

    let blocoRota;
    if (sigla === D.fonte) {
      st.trilhas = [];
      blocoRota = `<p class="fraco">Este é o ponto de distribuição: a energia da base sai daqui.</p>`;
    } else {
      const r = rota(D.fonte, sigla, "perda");
      st.trilhas = [{ caminho: r.caminho, cor: COR.ciano }];
      blocoRota = `<h3>Rota de energia (Dijkstra, menor perda)</h3><p class="rota">${caminhoHTML(r.caminho)}</p>
        <p class="fraco">${r.custos.distancia} m · ${fmt(r.custos.perda)} % de perda · ${r.custos.latencia} ms</p>`;
    }

    $("painel").innerHTML = `
      <button class="botao" id="voltar">← todos os módulos</button>
      <h2 style="margin-top:12px"><span class="bolinha" style="background:${CORES[m.tipo]}"></span>${esc(m.nome)}</h2>
      <p class="fraco">${m.tipo} · status <b style="color:${COR_STATUS[m.status]}">${m.status}</b></p>
      <div class="numeros">
        <div><b>${m.consumo_kw} kW</b><small>consumo</small></div>
        ${m.geracao_kw ? `<div><b>${m.geracao_kw} kW</b><small>geração</small></div>` : ""}
        <div><b>P${m.prioridade}</b><small>${m.prioridade === 5 ? "vital" : "prioridade"}</small></div>
        <div><b>${m.capacidade_kwh} kWh</b><small>armazenamento</small></div>
        <div><b>${m.comunicacao}/h</b><small>trocas de dados</small></div>
        <div><b>${m.grau}</b><small>conexões (grau)</small></div></div>
      ${critico ? `<div class="aviso vermelho"><b>Módulo crítico.</b> Se ele falhar,
        ${esc(listaNomes(critico.isolados.flat()))} fica isolado do resto da colônia.</div>` : ""}
      <h3>Conexões</h3>
      <table><thead><tr><th>Vizinho</th><th class="n">Dist.</th><th class="n">Perda</th><th class="n">Lat.</th></tr></thead>
      <tbody>${vizinhos}</tbody></table>
      ${blocoRota}`;
    $("voltar").addEventListener("click", () => SIGIC.abrirAba("rede"));
  }

  SIGIC.abas.rede = { titulo: "Rede e módulos", abrir };
})();
