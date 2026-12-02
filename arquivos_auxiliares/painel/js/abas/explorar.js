/* Aba "Explorar": BFS (camadas e árvore) e DFS (ordem recursiva), animadas. */
(function () {
  "use strict";
  const { D, SIGLAS, COR, $, esc, nome, caminhoHTML, listaNomes, opcoesModulos } = SIGIC;
  const mapa = SIGIC.mapa, st = mapa.estado;
  const PASSO_MS = 550;

  function textoBfs(origem, busca) {
    const camadas = {};
    busca.bfs_ordem.forEach(s => { (camadas[busca.saltos[s]] = camadas[busca.saltos[s]] || []).push(s); });
    const linhas = Object.keys(camadas).map(k => `<div class="camada"><span class="n">${k} salto${k === "1" ? "" : "s"}</span>
      <span>${esc(listaNomes(camadas[k]))}</span></div>`).join("");
    return `<p>A BFS usa uma <b>fila</b>: visita primeiro os vizinhos diretos, depois os vizinhos dos vizinhos.
      Por isso ela dá o caminho com <b>menos conexões</b> (cada conexão é um repasse de mensagem).</p>
      <h3>Camadas a partir de ${esc(nome(origem))}</h3>${linhas}
      <p class="fraco">Linhas azuis no mapa: a árvore da BFS (de onde cada módulo foi descoberto).</p>`;
  }

  function textoDfs(busca) {
    return `<p>A DFS é <b>recursiva</b>: segue um caminho até o fim antes de voltar. A lista de visitados
      impede que os ciclos da rede façam a recursão girar para sempre.</p>
      <h3>Ordem de visita</h3><p class="rota">${caminhoHTML(busca.dfs_ordem)}</p>
      <p>Repetindo a DFS em cada módulo ainda não visitado, o sistema conta as <b>componentes conexas</b>:
      hoje há <b>${D.componentes.length}</b>, ou seja, todos os módulos se alcançam.</p>`;
  }

  function abrir() {
    let origem = "CONTROLE", tipo = "bfs";
    mapa.titulo("Exploração da rede · clique em um módulo para começar por ele");
    mapa.legenda(`<span><i style="background:var(--ciano)"></i>ordem de visita</span>`);
    st.criticos = false;
    st.aoClicarModulo = sigla => { origem = sigla; montar(); };

    function montar() {
      const busca = D.exploracao[origem];
      const ordem = tipo === "bfs" ? busca.bfs_ordem : busca.dfs_ordem;
      $("painel").innerHTML = `
        <h2>Explorar a rede</h2>
        <div class="controles">
          <label>Começar por <select id="origem">${opcoesModulos(origem)}</select></label>
          <button class="botao${tipo === "bfs" ? " ativo" : ""}" data-t="bfs">BFS · largura</button>
          <button class="botao${tipo === "dfs" ? " ativo" : ""}" data-t="dfs">DFS · profundidade</button>
          <button class="botao" id="repetir">▶ repetir</button></div>
        ${tipo === "bfs" ? textoBfs(origem, busca) : textoDfs(busca)}`;
      $("origem").addEventListener("change", e => { origem = e.target.value; montar(); });
      $("repetir").addEventListener("click", montar);
      $("painel").querySelectorAll("[data-t]").forEach(b => b.addEventListener("click", () => { tipo = b.dataset.t; montar(); }));

      // Animação: acende um módulo por passo, na ordem de visita.
      st.selecionado = origem; st.selos = {}; st.trilhas = []; st.apagados = SIGLAS.slice();
      let passo = 0;
      const avancar = () => {
        if (passo >= ordem.length) return false;
        const s = ordem[passo];
        st.selos[s] = passo + 1;
        st.apagados = st.apagados.filter(x => x !== s);
        if (tipo === "bfs" && busca.pai[s]) st.trilhas.push({ caminho: [busca.pai[s], s], cor: COR.ciano });
        passo++;
        mapa.desenhar();
        return true;
      };
      avancar();
      mapa.animar(avancar, PASSO_MS);
    }
    montar();
  }

  SIGIC.abas.explorar = { titulo: "Explorar · BFS/DFS", abrir };
})();
