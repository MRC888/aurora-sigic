/* Aba "Rotas": caminho mínimo pelo Dijkstra nos três critérios. */
(function () {
  "use strict";
  const { D, SIGLAS, UNIDADE, CRITERIO, COR_CRITERIO, $, fmt, caminhoHTML, opcoesModulos, rota } = SIGIC;
  const mapa = SIGIC.mapa, st = mapa.estado;
  const CRITERIOS = Object.keys(CRITERIO);

  function abrir() {
    let origem = D.fonte, destino = "MEDICO", criterio = "perda";  // exemplo do enunciado
    mapa.titulo("Rotas ótimas · clique em um módulo para mudar o destino");
    mapa.legenda(CRITERIOS.map(c => `<span><i style="background:${COR_CRITERIO[c]}"></i>rota por ${CRITERIO[c].toLowerCase()}</span>`).join(""));
    st.criticos = false;
    st.aoClicarModulo = sigla => { if (sigla !== origem) { destino = sigla; montar(); } };

    function montar() {
      const rotas = {};
      CRITERIOS.forEach(c => { rotas[c] = rota(origem, destino, c); });
      const r = rotas[criterio];
      st.selecionado = destino;
      st.trilhas = CRITERIOS.map((c, i) => ({
        caminho: rotas[c].caminho, cor: COR_CRITERIO[c], desloc: (i - 1) * 7, opacidade: c === criterio ? 1 : 0.28
      }));

      const cartoes = CRITERIOS.map(c => `<div class="crit${c === criterio ? " sel" : ""}" data-c="${c}" style="color:${COR_CRITERIO[c]}">
        <small>${CRITERIO[c]}</small><b>${fmt(rotas[c].custo, c === "perda" ? 1 : 0)} ${UNIDADE[c]}</b>
        <small>${rotas[c].caminho.length - 1} conexões</small></div>`).join("");
      const distancia = rotas.distancia, perda = rotas.perda;
      const contraste = distancia.caminho.join() === perda.caminho.join() ? "" : `<div class="aviso ambar">
        A rota com menos cabo (${distancia.custo} m) perde ${fmt(distancia.custos.perda)} % da energia; a de menor perda
        tem ${perda.custos.distancia} m e perde só ${fmt(perda.custo)} %. <b>O caminho mais curto não é o que menos desperdiça.</b></div>`;

      $("painel").innerHTML = `
        <h2>Caminho mínimo · Dijkstra</h2>
        <p class="fraco">Versão O(V²) do Cap 3. O critério escolhe qual peso do cabo o algoritmo minimiza.</p>
        <div class="controles">
          <label>De <select id="origem">${opcoesModulos(origem)}</select></label>
          <label>para <select id="destino">${opcoesModulos(destino, origem)}</select></label>
          <button class="botao" id="exemplo">Exemplo do enunciado</button></div>
        <div class="criterios">${cartoes}</div>
        <h3>Rota por ${CRITERIO[criterio].toLowerCase()}</h3>
        <p class="rota">${caminhoHTML(r.caminho)}</p>
        <p class="fraco">Esta rota tem ${r.custos.distancia} m, ${fmt(r.custos.perda)} % de perda e ${r.custos.latencia} ms.</p>
        ${contraste}
        <p class="fraco">Energia segue a rota de menor <b>perda</b>; dados seguem a de menor <b>latência</b>;
        obras e manutenção olham a <b>distância</b>.</p>`;

      $("origem").addEventListener("change", e => {
        origem = e.target.value;
        if (destino === origem) destino = SIGLAS.find(s => s !== origem);
        montar();
      });
      $("destino").addEventListener("change", e => { destino = e.target.value; montar(); });
      $("exemplo").addEventListener("click", () => { origem = D.fonte; destino = "MEDICO"; criterio = "perda"; montar(); });
      $("painel").querySelectorAll(".crit").forEach(el => el.addEventListener("click", () => { criterio = el.dataset.c; montar(); }));
      mapa.desenhar();
    }
    montar();
  }

  SIGIC.abas.rotas = { titulo: "Rotas · Dijkstra", abrir };
})();
