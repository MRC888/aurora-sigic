/* Mini-gráficos em SVG para os painéis do Centro de Comando (linha, barras, matriz de pontos). */
(function () {
  "use strict";
  const { fmt } = SIGIC;

  /**
   * Gráfico de linha. pontos = [[x, y], ...] (y null é ignorado).
   * marca = { x, rotulo } desenha uma linha vertical de referência.
   */
  function linha(pontos, { cor = "#38bdf8", largura = 300, altura = 110, marca = null, rotuloX = "", rotuloY = "", casas = 1 } = {}) {
    const validos = pontos.filter(p => p[1] !== null);
    const xs = validos.map(p => p[0]), ys = validos.map(p => p[1]);
    const x0 = Math.min(...xs), x1 = Math.max(...xs), y1 = Math.max(...ys) * 1.1;
    const esq = 34, dir = 8, topo = 8, base = 22;
    const X = x => esq + (x - x0) / (x1 - x0) * (largura - esq - dir);
    const Y = y => altura - base - y / y1 * (altura - base - topo);
    let h = "";
    for (let i = 0; i <= 2; i++) {
      const v = y1 * i / 2;
      h += `<line x1="${esq}" y1="${Y(v)}" x2="${largura - dir}" y2="${Y(v)}" class="g-grade"/>`
        + `<text x="${esq - 4}" y="${Y(v) + 3}" text-anchor="end" class="g-eixo">${fmt(v, casas)}</text>`;
    }
    const d = validos.map((p, i) => `${i ? "L" : "M"}${X(p[0]).toFixed(1)},${Y(p[1]).toFixed(1)}`).join(" ");
    const area = `${d} L${X(x1)},${Y(0)} L${X(x0)},${Y(0)} Z`;
    h += `<path d="${area}" fill="${cor}" opacity="0.12"/><path d="${d}" fill="none" stroke="${cor}" stroke-width="1.8"/>`;
    if (marca) {
      h += `<line x1="${X(marca.x)}" y1="${topo}" x2="${X(marca.x)}" y2="${altura - base}" stroke="#34d399" stroke-dasharray="3 3"/>`
        + `<text x="${X(marca.x) + 4}" y="${topo + 9}" class="g-eixo" fill="#34d399">${marca.rotulo}</text>`;
    }
    h += `<text x="${esq}" y="${altura - 6}" class="g-eixo">${fmt(x0, 0)}</text>`
      + `<text x="${largura - dir}" y="${altura - 6}" text-anchor="end" class="g-eixo">${fmt(x1, 0)}</text>`
      + `<text x="${(largura + esq) / 2}" y="${altura - 6}" text-anchor="middle" class="g-eixo">${rotuloX}</text>`
      + (rotuloY ? `<text x="${esq + 4}" y="${topo + 9}" class="g-eixo">${rotuloY}</text>` : "");
    return `<svg viewBox="0 0 ${largura} ${altura}" class="g-svg">${h}</svg>`;
  }

  /** Barras horizontais. itens = [{ rotulo, valor, cor, texto }]. */
  function barras(itens, maximo) {
    return `<div class="g-barras">${itens.map(i => `<div class="g-barra">
      <span class="g-rotulo">${i.rotulo}</span>
      <span class="g-trilho"><span style="width:${(i.valor / maximo * 100).toFixed(1)}%;background:${i.cor}"></span></span>
      <span class="g-valor">${i.texto}</span></div>`).join("")}</div>`;
  }

  /** Matriz de adjacência como grade de pontos (aceso = existe cabo). */
  function matrizDePontos(matriz, siglas) {
    const n = matriz.length, passo = 22, esq = 46, topo = 10;
    let h = "";
    matriz.forEach((linhaM, i) => {
      h += `<text x="${esq - 12}" y="${topo + i * passo + 4}" text-anchor="end" class="g-eixo">${siglas[i].slice(0, 3)}</text>`;
      linhaM.forEach((v, j) => {
        h += v ? `<circle cx="${esq + j * passo}" cy="${topo + i * passo}" r="5" class="g-ponto-on"/>`
          : `<circle cx="${esq + j * passo}" cy="${topo + i * passo}" r="2" class="g-ponto-off"/>`;
      });
    });
    return `<svg viewBox="0 0 ${esq + n * passo} ${topo + n * passo}" class="g-svg g-matriz">${h}</svg>`;
  }

  SIGIC.graficos = { linha, barras, matrizDePontos };
})();
