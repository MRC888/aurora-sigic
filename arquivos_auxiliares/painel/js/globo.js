/*
 * Globo de Marte em wireframe (canvas 2D, projeção ortográfica), girando.
 * É uma ILUSTRAÇÃO: a textura de pontos é estilizada (não é um mapa real de
 * Marte) e o marcador mostra onde fica a colônia na narrativa do trabalho.
 */
(function () {
  "use strict";

  const GRAU = Math.PI / 180;
  const INCLINACAO = 22 * GRAU;           // eixo inclinado para o globo não ficar "chapado"
  const VELOCIDADE = 6 * GRAU;            // graus por segundo
  const COLONIA = { lat: 18 * GRAU, lon: -42 * GRAU };
  const COR = { linha: "rgba(249,115,22,", ponto: "rgba(253,186,116,", colonia: "#38bdf8" };

  let quadro = null;

  /** Projeção ortográfica: devolve {x, y, frente} no círculo de raio 1. */
  function projetar(lat, lon, giro) {
    const l = lon + giro;
    const cosLat = Math.cos(lat);
    return {
      x: cosLat * Math.sin(l),
      y: -(Math.cos(INCLINACAO) * Math.sin(lat) - Math.sin(INCLINACAO) * cosLat * Math.cos(l)),
      frente: Math.sin(INCLINACAO) * Math.sin(lat) + Math.cos(INCLINACAO) * cosLat * Math.cos(l) > 0
    };
  }

  /** "Relevo" estilizado: soma de senos, só para variar a densidade dos pontos. */
  const relevo = (lat, lon) => Math.sin(lon * 3 + lat * 2) + Math.sin(lon * 5 - lat * 4) * 0.6 + Math.cos(lat * 6) * 0.4;

  function desenharLinha(ctx, pontos, r, cx, cy, alfaFrente, alfaFundo) {
    for (const lado of [false, true]) {
      ctx.beginPath();
      let aberto = false;
      for (const p of pontos) {
        if (p.frente !== lado) { aberto = false; continue; }
        const x = cx + p.x * r, y = cy + p.y * r;
        if (aberto) ctx.lineTo(x, y); else { ctx.moveTo(x, y); aberto = true; }
      }
      ctx.strokeStyle = COR.linha + (lado ? alfaFrente : alfaFundo) + ")";
      ctx.stroke();
    }
  }

  function desenhar(ctx, tamanho, giro, tempo) {
    const cx = tamanho / 2, cy = tamanho / 2, r = tamanho * 0.36;
    ctx.clearRect(0, 0, tamanho, tamanho);

    // brilho atmosférico e corpo do planeta
    const halo = ctx.createRadialGradient(cx, cy, r * 0.9, cx, cy, r * 1.35);
    halo.addColorStop(0, "rgba(249,115,22,0.25)");
    halo.addColorStop(1, "rgba(249,115,22,0)");
    ctx.fillStyle = halo;
    ctx.fillRect(0, 0, tamanho, tamanho);
    const corpo = ctx.createRadialGradient(cx - r * 0.35, cy - r * 0.35, r * 0.1, cx, cy, r);
    corpo.addColorStop(0, "rgba(124,45,18,0.55)");
    corpo.addColorStop(1, "rgba(10,8,12,0.92)");
    ctx.beginPath(); ctx.arc(cx, cy, r, 0, 2 * Math.PI); ctx.fillStyle = corpo; ctx.fill();

    // grade: paralelos e meridianos a cada 15°
    ctx.lineWidth = 1;
    for (let lat = -75; lat <= 75; lat += 15) {
      const pts = [];
      for (let lon = -180; lon <= 180; lon += 4) pts.push(projetar(lat * GRAU, lon * GRAU, giro));
      desenharLinha(ctx, pts, r, cx, cy, lat === 0 ? 0.7 : 0.35, 0.07);
    }
    for (let lon = -180; lon < 180; lon += 15) {
      const pts = [];
      for (let lat = -90; lat <= 90; lat += 4) pts.push(projetar(lat * GRAU, lon * GRAU, giro));
      desenharLinha(ctx, pts, r, cx, cy, 0.3, 0.06);
    }

    // textura de pontos (só a face visível)
    for (let lat = -84; lat <= 84; lat += 4) {
      for (let lon = -180; lon < 180; lon += 4) {
        const v = relevo(lat * GRAU, lon * GRAU);
        if (v < 0.3) continue;
        const p = projetar(lat * GRAU, lon * GRAU, giro);
        if (!p.frente) continue;
        ctx.fillStyle = COR.ponto + Math.min(0.85, 0.2 + (v - 0.3) * 0.45) + ")";
        ctx.fillRect(cx + p.x * r - 1, cy + p.y * r - 1, 2, 2);
      }
    }

    // contorno do disco
    ctx.beginPath(); ctx.arc(cx, cy, r, 0, 2 * Math.PI);
    ctx.strokeStyle = "rgba(249,115,22,0.8)"; ctx.lineWidth = 1.5; ctx.stroke();

    // colônia Aurora Siger: anel pulsando, feixe de comunicação e rótulo
    const c = projetar(COLONIA.lat, COLONIA.lon, giro);
    if (c.frente) {
      const x = cx + c.x * r, y = cy + c.y * r, pulso = (tempo / 1400) % 1;
      ctx.beginPath(); ctx.arc(x, y, 4 + pulso * 18, 0, 2 * Math.PI);
      ctx.strokeStyle = `rgba(56,189,248,${1 - pulso})`; ctx.lineWidth = 2; ctx.stroke();
      ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + r * 0.55, y - r * 0.75);
      ctx.strokeStyle = "rgba(56,189,248,0.55)"; ctx.lineWidth = 1; ctx.stroke();
      ctx.beginPath(); ctx.arc(x, y, 4, 0, 2 * Math.PI); ctx.fillStyle = COR.colonia; ctx.fill();
      ctx.font = `600 ${Math.round(tamanho * 0.026)}px ui-monospace, Menlo, monospace`;
      ctx.fillStyle = COR.colonia;
      ctx.fillText("AURORA SIGER", x + r * 0.57, y - r * 0.77);
    }

    // órbita do link com a Terra (elipse inclinada)
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(-0.35);
    ctx.beginPath(); ctx.ellipse(0, 0, r * 1.28, r * 0.32, 0, 0, 2 * Math.PI);
    ctx.setLineDash([3, 6]); ctx.strokeStyle = "rgba(148,163,184,0.35)"; ctx.lineWidth = 1; ctx.stroke();
    const a = tempo / 5000 * 2 * Math.PI;
    ctx.setLineDash([]); ctx.beginPath(); ctx.arc(Math.cos(a) * r * 1.28, Math.sin(a) * r * 0.32, 3, 0, 2 * Math.PI);
    ctx.fillStyle = "#e2e8f0"; ctx.fill();
    ctx.restore();
  }

  /** Começa a desenhar no canvas (substitui qualquer animação anterior). */
  function iniciar(canvas) {
    parar();
    const ctx = canvas.getContext("2d");
    const parado = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const inicio = performance.now();
    const passo = agora => {
      const escala = window.devicePixelRatio || 1;
      const tamanho = Math.round(canvas.clientWidth * escala);
      if (tamanho > 0 && canvas.width !== tamanho) { canvas.width = tamanho; canvas.height = tamanho; }
      const tempo = agora - inicio;
      desenhar(ctx, canvas.width, parado ? 0 : tempo / 1000 * VELOCIDADE, tempo);
      if (!parado) quadro = requestAnimationFrame(passo);
    };
    quadro = requestAnimationFrame(passo);
  }

  function parar() {
    if (quadro) cancelAnimationFrame(quadro);
    quadro = null;
  }

  SIGIC.globo = { iniciar, parar };
})();
