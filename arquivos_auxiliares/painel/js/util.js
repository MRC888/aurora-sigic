/*
 * Constantes e utilidades compartilhadas pelo painel.
 * Cria o objeto global SIGIC, onde os outros scripts se registram
 * (mapa, abas). Os dados vêm de js/dados.js (window.SIGIC_DADOS).
 */
(function () {
  "use strict";

  const D = window.SIGIC_DADOS;
  if (!D) throw new Error("js/dados.js não carregou: rode arquivos_auxiliares/scripts/gerar_painel.py");

  const MOD = {};
  D.modulos.forEach(m => { MOD[m.sigla] = m; });
  const SIGLAS = D.modulos.map(m => m.sigla);

  const CORES = {
    "geração": "#f59e0b", "armazenamento": "#34d399", "operação": "#60a5fa", "suporte à vida": "#c084fc",
    "produção": "#a3e635", "pesquisa": "#22d3ee", "comunicação": "#818cf8"
  };
  const COR_STATUS = { ativo: "#34d399", alerta: "#fbbf24", manutencao: "#94a3b8" };
  const UNIDADE = { distancia: "m", perda: "%", latencia: "ms" };
  const CRITERIO = { distancia: "Distância", perda: "Perda de energia", latencia: "Latência" };
  const COR_CRITERIO = { distancia: "#fbbf24", perda: "#38bdf8", latencia: "#c084fc" };
  const COR = { ciano: "#38bdf8", ambar: "#fbbf24" };

  const nome = s => MOD[s].nome;
  const vital = s => MOD[s].prioridade === 5;
  const $ = id => document.getElementById(id);

  /** Número no padrão brasileiro; null (sem limite) vira "ilimitada". */
  const fmt = (v, casas = 1) => v === null || v === undefined ? "ilimitada"
    : Number(v).toLocaleString("pt-BR", { minimumFractionDigits: casas, maximumFractionDigits: casas });

  const esc = t => String(t).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const caminhoHTML = c => c.map(s => esc(nome(s))).join(' <span class="seta">→</span> ');
  const listaNomes = lista => lista.map(nome).join(", ");
  const opcoesModulos = (selecionado, exceto) => SIGLAS.filter(s => s !== exceto)
    .map(s => `<option value="${s}"${s === selecionado ? " selected" : ""}>${esc(nome(s))}</option>`).join("");
  const rota = (origem, destino, criterio) => D.rotas[`${origem}|${destino}|${criterio}`];

  window.SIGIC = {
    D, MOD, SIGLAS, CORES, COR_STATUS, UNIDADE, CRITERIO, COR_CRITERIO, COR,
    nome, vital, $, fmt, esc, caminhoHTML, listaNomes, opcoesModulos, rota,
    abas: {}  // cada js/abas/*.js registra aqui: { titulo, abrir() }
  };
})();
