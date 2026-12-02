/* Aba "Modelo matemático": perda Joule ao dividir a energia entre duas rotas. */
(function () {
  "use strict";
  const { D, COR, nome, $, fmt, esc, caminhoHTML, opcoesModulos } = SIGIC;
  const mapa = SIGIC.mapa, st = mapa.estado;
  const PASSO_MS = 70;

  /** Gráfico de L(x) com o mínimo x* e os passos do gradiente até a iteração "ate". */
  function grafico(m, ate) {
    const W = 520, H = 260, esq = 48, dir = 14, topo = 16, base = 36;
    const maxY = Math.max(...m.curva.map(p => p[1])) * 1.08;
    const X = x => esq + x * (W - esq - dir);
    const Y = y => H - base - y / maxY * (H - base - topo);
    const eixo = `fill="#8b9ab3" font-size="10" font-family="monospace"`;
    let h = `<rect x="${esq}" y="${topo}" width="${W - esq - dir}" height="${H - base - topo}" fill="rgba(255,255,255,0.02)" stroke="rgba(120,150,200,0.18)"/>`;
    for (let i = 0; i <= 4; i++) {
      const v = maxY * i / 4;
      h += `<text x="${esq - 6}" y="${Y(v) + 4}" text-anchor="end" ${eixo}>${fmt(v, 2)}</text>`;
      h += `<text x="${X(i / 4)}" y="${H - base + 16}" text-anchor="middle" ${eixo}>${i * 25}%</text>`;
    }
    const meioY = (H - base + topo) / 2;
    h += `<text x="${(W + esq) / 2}" y="${H - 4}" text-anchor="middle" fill="#8b9ab3" font-size="11">x = fração pela rota 1</text>`;
    h += `<text x="12" y="${meioY}" fill="#8b9ab3" font-size="11" transform="rotate(-90 12 ${meioY})" text-anchor="middle">L(x) kW</text>`;
    const linha = m.curva.map((p, i) => `${i ? "L" : "M"}${X(p[0]).toFixed(1)},${Y(p[1]).toFixed(1)}`).join(" ");
    h += `<path d="${linha}" fill="none" stroke="#f97316" stroke-width="2.5"/>`;
    const xOtimo = X(m.x_analitico);
    h += `<line x1="${xOtimo}" y1="${topo}" x2="${xOtimo}" y2="${H - base}" stroke="#34d399" stroke-dasharray="4 4"/>`;
    h += `<text x="${xOtimo + 6}" y="${topo + 14}" fill="#34d399" font-size="11">x* = ${fmt(m.x_analitico * 100)} %</text>`;
    for (let i = 0; i <= ate; i++) {
      const [, x, y] = m.iteracoes[i];
      h += `<circle cx="${X(x)}" cy="${Y(y)}" r="${i === ate ? 5.5 : 3}" fill="${COR.ciano}" opacity="${i === ate ? 1 : 0.45}"/>`;
    }
    $("grafico").innerHTML = h;
  }

  function textoResultado(m) {
    return `<svg id="grafico" viewBox="0 0 520 260"></svg>
      <div class="numeros">
        <div><b>${fmt(m.potencia_kw, 0)} kW</b><small>potência P</small></div>
        <div><b>${fmt(m.x_analitico * 100)} %</b><small>x* pela fórmula (rota 1)</small></div>
        <div><b id="xg">${fmt(m.x_gradiente * 100)} %</b><small>x pelo gradiente (η = ${fmt(D.taxa)})</small></div>
        <div><b id="it">${m.iteracoes.length - 1}</b><small>iterações</small></div>
        <div><b>${fmt(m.perda_so_rota1_kw, 3)} kW</b><small>tudo pela rota 1</small></div>
        <div><b>${fmt(m.perda_otima_kw, 3)} kW</b><small>divisão ótima</small></div>
        <div><b style="color:var(--verde)">−${fmt(m.economia_percentual)} %</b><small>perda</small></div>
        <div><b>${fmt(m.segunda_derivada, 2)}</b><small>L'' (&gt; 0: mínimo)</small></div></div>
      <p class="rota"><span style="color:var(--ciano)">rota 1 (k₁ = ${m.k1.toFixed(6)}):</span> ${caminhoHTML(m.rota1)}<br>
        <span style="color:var(--ambar)">rota 2 (k₂ = ${m.k2.toFixed(6)}):</span> ${caminhoHTML(m.rota2)}</p>
      <h3>Leitura</h3>
      <p>L(x) é uma parábola com concavidade para cima: um único mínimo. <b>x* não depende de P</b> (só da qualidade relativa
      dos cabos), mas a perda mínima cresce com P²: a perda marginal aqui é ${fmt(m.perda_marginal, 4)} kW por kW a mais.
      Por isso a expansão da colônia precisa de <b>novas rotas</b>, não só de mais geração (smart grid, Cap 7).</p>`;
  }

  function abrir() {
    let destino = "HABITACAO", rede = "atual";
    mapa.titulo("Divisão da energia entre duas rotas independentes");
    mapa.legenda(`<span><i style="background:var(--ciano)"></i>rota 1 (menor perda)</span>`
      + `<span><i style="background:var(--ambar)"></i>rota 2 (sem cabo em comum)</span>`);
    st.criticos = false;
    st.aoClicarModulo = sigla => { if (sigla !== D.fonte) { destino = sigla; montar(); } };

    function montar() {
      mapa.parar();
      const m = D.modelo[rede][destino];
      st.rede = rede; st.selecionado = destino;
      st.trilhas = m.possivel
        ? [{ caminho: m.rota1, cor: COR.ciano, desloc: -5 }, { caminho: m.rota2, cor: COR.ambar, desloc: 5 }]
        : [{ caminho: m.rota1, cor: COR.ciano }];
      st.alertas = m.possivel ? [] : [destino];

      const topo = `<h2>Modelo: perda de energia nos cabos</h2>
        <div class="formula">P<sub>perda</sub> = R·I² e I = P/V ⟹ P<sub>perda</sub> = k·P²<br>
        L(x) = k₁·(x·P)² + k₂·((1 − x)·P)², 0 ≤ x ≤ 1<br>
        L'(x) = 0 ⟹ x* = k₂ / (k₁ + k₂) · L''(x) = 2P²(k₁ + k₂) &gt; 0 ⟹ mínimo</div>
        <p class="fraco">x = fração da potência enviada pela rota 1; o resto vai pela rota 2. k = coeficiente de perda da rota (1/kW).</p>
        <div class="controles"><label>Destino <select id="destino">${opcoesModulos(destino, D.fonte)}</select></label>
          <button class="botao${rede === "atual" ? " ativo" : ""}" data-r="atual">Rede atual</button>
          <button class="botao${rede === "expandida" ? " ativo" : ""}" data-r="expandida">Com a expansão</button>
          ${m.possivel ? `<button class="botao" id="descer">▶ gradiente descendente</button>` : ""}</div>`;
      const corpo = m.possivel ? textoResultado(m) : `<div class="aviso vermelho">Não existe segunda rota independente até
        ${esc(nome(destino))}: ele depende de um único caminho (${caminhoHTML(m.rota1)}). Não há divisão possível, e a
        matemática aponta o mesmo ponto frágil que a BFS. Veja "Com a expansão".</div>`;
      $("painel").innerHTML = topo + corpo;

      if (m.possivel) {
        grafico(m, m.iteracoes.length - 1);
        $("descer").addEventListener("click", () => {
          let t = 0;
          mapa.animar(() => {
            grafico(m, t);
            $("xg").textContent = fmt(m.iteracoes[t][1] * 100) + " %";
            $("it").textContent = t;
            return ++t < m.iteracoes.length;
          }, PASSO_MS);
        });
      }
      $("destino").addEventListener("change", e => { destino = e.target.value; montar(); });
      $("painel").querySelectorAll("[data-r]").forEach(b => b.addEventListener("click", () => { rede = b.dataset.r; montar(); }));
      mapa.desenhar();
    }
    montar();
  }

  SIGIC.abas.modelo = { titulo: "Modelo matemático", abrir };
})();
