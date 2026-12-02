/* Inicialização: indicadores do topo, navegação entre as abas e aba inicial (#aba na URL). */
(function () {
  "use strict";
  const { D, MOD, $, fmt } = SIGIC;
  const mapa = SIGIC.mapa;
  const ORDEM = ["rede", "rotas", "explorar", "criticos", "energia", "simular", "modelo"];

  function indicadores() {
    const consumo = D.modulos.reduce((soma, m) => soma + m.consumo_kw, 0);
    const eficiencia = D.eficiencia.otimizado, analise = D.analise.atual;
    const itens = [
      [`${consumo} kW`, "consumo"],
      [`${fmt(D.balanco.geracao_kw)} kW`, "geração solar"],
      [`${fmt(eficiencia.perda_kw, 2)} kW`, "perda nos cabos"],
      [`${fmt(eficiencia.eficiencia_global * 100, 2)} %`, "eficiência"],
      [`${D.bateria_kwh} kWh`, `bateria (de ${MOD[D.fonte].capacidade_kwh})`],
      [`${fmt(D.balanco.autonomia_h)} h`, "autonomia"],
      [`${analise.criticos.length}`, "módulos críticos", true],
      [`${analise.pontes.length}`, "cabos críticos", true]
    ];
    $("kpis").innerHTML = itens.map(([valor, rotulo, alerta]) =>
      `<div class="kpi${alerta ? " alerta" : ""}"><b>${valor}</b><small>${rotulo}</small></div>`).join("");
  }

  function abrirAba(id) {
    document.querySelectorAll("#abas button").forEach(b => b.classList.toggle("ativa", b.dataset.aba === id));
    mapa.reiniciar();
    mapa.legenda();
    SIGIC.abas[id].abrir();
    mapa.desenhar();
  }

  $("abas").innerHTML = ORDEM.map(id => `<button data-aba="${id}">${SIGIC.abas[id].titulo}</button>`).join("");
  $("abas").addEventListener("click", ev => {
    const botao = ev.target.closest("button");
    if (botao) abrirAba(botao.dataset.aba);
  });

  SIGIC.abrirAba = abrirAba;
  indicadores();
  const pedida = location.hash.slice(1);
  abrirAba(ORDEM.includes(pedida) ? pedida : "rede");
})();
