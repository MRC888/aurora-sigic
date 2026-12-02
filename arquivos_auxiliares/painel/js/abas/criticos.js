/* Aba "Pontos críticos": simula a falha de um módulo ou cabo e mostra a expansão (ESG). */
(function () {
  "use strict";
  const { D, nome, vital, $, esc, listaNomes } = SIGIC;
  const mapa = SIGIC.mapa, st = mapa.estado;

  /** Resultado da falha (pré-calculado em Python com BFS/DFS). */
  function falha(rede, removido) {
    const analise = D.analise[rede];
    if (removido.tipo === "modulo") {
      const grupos = analise.remocao_modulo[removido.id];
      const semFonte = removido.id === D.fonte;  // sem o Armazenamento, ninguém recebe energia
      return { rotulo: nome(removido.id), semFonte,
               isolados: semFonte ? grupos.flat() : grupos.filter(g => !g.includes(D.fonte)).flat() };
    }
    const [a, b] = removido.id.split("|");
    const grupos = analise.remocao_cabo[removido.id];
    return { rotulo: `cabo ${nome(a)}–${nome(b)}`, semFonte: false,
             isolados: grupos.filter(g => !g.includes(D.fonte)).flat() };
  }

  function textoFalha(r) {
    if (r.isolados.length === 0) {
      return `<div class="aviso verde"><b>Sem ${esc(r.rotulo)}</b>, a rede continua inteira: a energia encontra outro caminho.</div>`;
    }
    const vitais = r.isolados.filter(vital);
    return `<div class="aviso vermelho"><b>Sem ${esc(r.rotulo)}</b>,
      ${r.semFonte ? "não há de onde distribuir energia: " : "fica isolado do Armazenamento: "}${esc(listaNomes(r.isolados))}.
      ${vitais.length ? `<b>Inclui módulo vital (${esc(listaNomes(vitais))}).</b>` : ""}</div>`;
  }

  function textoExpansao() {
    const antes = D.analise.atual, depois = D.analise.expandida;
    const cabos = D.propostas.map(p => `${esc(nome(p[0]))}–${esc(nome(p[1]))}, ${p[2]} m`).join("; ");
    return `<div class="aviso verde"><b>Expansão proposta: +${D.expansao.metros} m de cabo</b> (${cabos}).<br>
      Módulos críticos: ${antes.criticos.length} → ${depois.criticos.length} · cabos críticos: ${antes.pontes.length} → ${depois.pontes.length}.
      Em vez de aumentar a geração, pouco material novo elimina os pontos únicos de falha (ecoeficiência).</div>`;
  }

  function abrir() {
    let rede = "atual", removido = null;  // removido = { tipo: "modulo" | "cabo", id }
    mapa.titulo("Simular falha · clique em um módulo ou cabo");
    mapa.legenda(`<span><i style="background:var(--verde)"></i>cabo proposto (expansão)</span>`);
    st.aoClicarModulo = sigla => { removido = { tipo: "modulo", id: sigla }; montar(); };
    st.aoClicarCabo = id => { removido = { tipo: "cabo", id }; montar(); };

    function montar() {
      const analise = D.analise[rede];
      Object.assign(st, { rede, removidoModulo: null, removidoCabo: null, apagados: [], alertas: [] });

      let blocoFalha = `<p class="fraco">Clique em um módulo ou em um cabo no mapa para simular a falha dele. O SIGIC tira
        o elemento da rede e roda uma <b>BFS</b>: se ela não alcança mais todos os módulos, o elemento é crítico.</p>`;
      if (removido) {
        const r = falha(rede, removido);
        if (removido.tipo === "modulo") st.removidoModulo = removido.id; else st.removidoCabo = removido.id;
        st.alertas = r.isolados; st.apagados = r.isolados;
        blocoFalha = textoFalha(r) + `<button class="botao" id="restaurar">Restaurar a rede</button>`;
      }
      const modulos = analise.criticos.length
        ? analise.criticos.map(c => `<li><b>${esc(nome(c.modulo))}</b>: isola ${esc(listaNomes(c.isolados.flat()))}</li>`).join("")
        : "<li>Nenhum módulo crítico.</li>";
      const pontes = analise.pontes.length
        ? analise.pontes.map(([a, b]) => `<li>${esc(nome(a))} – ${esc(nome(b))}</li>`).join("")
        : "<li>Nenhum cabo crítico.</li>";

      $("painel").innerHTML = `
        <h2>Conexões críticas</h2>
        <div class="controles">
          <button class="botao${rede === "atual" ? " ativo" : ""}" data-r="atual">Rede atual</button>
          <button class="botao${rede === "expandida" ? " ativo" : ""}" data-r="expandida">Com a expansão (ESG)</button></div>
        ${blocoFalha}
        <h3>Módulos críticos</h3><ul>${modulos}</ul>
        <h3>Cabos críticos (pontes)</h3><ul>${pontes}</ul>
        ${rede === "expandida" ? textoExpansao() : `<p class="fraco">O Suporte Médico e a Comunicação têm um único cabo cada:
          são os pontos frágeis que o SIGIC detecta. Veja a correção em "Com a expansão".</p>`}`;
      $("painel").querySelectorAll("[data-r]").forEach(b => b.addEventListener("click", () => { rede = b.dataset.r; removido = null; montar(); }));
      if (removido) $("restaurar").addEventListener("click", () => { removido = null; montar(); });
      mapa.desenhar();
    }
    montar();
  }

  SIGIC.abas.criticos = { titulo: "Pontos críticos", abrir };
})();
