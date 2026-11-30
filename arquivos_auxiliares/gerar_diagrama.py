"""
Gera o diagrama da rede (rede_colonia.html e rede_colonia.pdf) a partir dos
DADOS DO PRÓPRIO SIGIC: módulos, cabos, rotas e pontos críticos vêm de
codigo_fonte.py, então o desenho nunca diverge do sistema.

Para rodar (na pasta do projeto):  python3 arquivos_auxiliares/gerar_diagrama.py
O PDF é impresso pelo Google Chrome em modo headless (sem janela), se existir.
"""
import os
import subprocess
import sys

PASTA = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(PASTA)
sys.path.insert(0, RAIZ)
import codigo_fonte as sigic  # noqa: E402

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

# Posição de cada módulo no desenho (x, y). Escolhidas para nenhum cabo cruzar.
POSICOES = {
    "LABORATORIO": (380, 70),
    "COMUNICACAO": (880, 80),
    "CONTROLE": (650, 200),
    "PROCESSAMENTO": (100, 270),
    "USINA": (300, 385),
    "ENERGIA": (480, 360),
    "HABITACAO": (730, 470),
    "MEDICO": (900, 560),
    "OXIGENIO": (450, 575),
    "AGRICULTURA": (190, 575),
}

# Onde fica o rótulo ao longo do cabo (0 = no 1º módulo, 1 = no 2º). Padrão: meio.
POSICAO_ROTULO = {("USINA", "PROCESSAMENTO"): 0.45}

CORES_TIPO = {
    "geração": "#d97706",
    "armazenamento": "#059669",
    "operação": "#2563eb",
    "suporte à vida": "#9333ea",
    "produção": "#65a30d",
    "pesquisa": "#0891b2",
    "comunicação": "#4f46e5",
}
VERMELHO = "#dc2626"
AZUL_ROTA = "#2563eb"
VERDE_ROTA = "#059669"
CINZA = "#94a3b8"


def br(numero):
    """Número com vírgula decimal (padrão brasileiro)."""
    return str(numero).replace(".", ",")


def quebrar_nome(nome):
    """Nomes longos viram duas linhas, quebrando no espaço mais perto do meio."""
    if len(nome) <= 14:
        return [nome]
    meio = len(nome) // 2
    espacos = [i for i, letra in enumerate(nome) if letra == " "]
    corte = min(espacos, key=lambda i: abs(i - meio))
    return [nome[:corte], nome[corte + 1:]]


def tipo_de(sigla):
    return sigic.MODULOS_FIXOS[sigic.criar_indice()[sigla]][2]


def svg_rede(colonia, escala=1.0, destaques=None, propostas=(), rotulos=True,
             marcar_criticos=True, largura=980, altura=680):
    """Monta o SVG da rede. destaques = lista de (caminho, cor, deslocamento)."""
    destaques = destaques or []
    criticos = [c[0] for c in sigic.modulos_criticos(colonia)] if marcar_criticos else []
    pontes = sigic.conexoes_criticas(colonia) if marcar_criticos else []
    partes = [f'<svg viewBox="0 0 {largura} {altura}" xmlns="http://www.w3.org/2000/svg" '
              f'font-family="Helvetica, Arial, sans-serif">']

    def ponto(sigla):
        x, y = POSICOES[sigla]
        return x * escala, y * escala

    # 1) Cabos existentes
    for a, b, dist, perda, lat in colonia["conexoes"]:
        (x1, y1), (x2, y2) = ponto(a), ponto(b)
        critica = (a, b) in pontes or (b, a) in pontes
        cor = VERMELHO if critica else "#475569"
        traco = ' stroke-dasharray="10 6"' if critica else ""
        partes.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{cor}" '
                      f'stroke-width="{3 if critica else 2.2}"{traco}/>')

    # 2) Cabos propostos (expansão)
    for a, b, dist, perda, lat in propostas:
        (x1, y1), (x2, y2) = ponto(a), ponto(b)
        partes.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{VERDE_ROTA}" '
                      f'stroke-width="3" stroke-dasharray="3 6" stroke-linecap="round"/>')

    # 3) Rotas em destaque (deslocadas para não sobrepor)
    for caminho, cor, desloc in destaques:
        for i in range(len(caminho) - 1):
            (x1, y1), (x2, y2) = ponto(caminho[i]), ponto(caminho[i + 1])
            dx, dy = x2 - x1, y2 - y1
            tamanho = (dx * dx + dy * dy) ** 0.5
            nx, ny = -dy / tamanho * desloc, dx / tamanho * desloc
            partes.append(f'<line x1="{x1 + nx}" y1="{y1 + ny}" x2="{x2 + nx}" y2="{y2 + ny}" '
                          f'stroke="{cor}" stroke-width="6" stroke-linecap="round" opacity="0.85"/>')

    # 4) Rótulos dos pesos
    if rotulos:
        todas = [(c, False) for c in colonia["conexoes"]] + [(c, True) for c in propostas]
        for (a, b, dist, perda, lat), proposta in todas:
            (x1, y1), (x2, y2) = ponto(a), ponto(b)
            t = POSICAO_ROTULO.get((a, b), 0.5)
            mx, my = x1 + (x2 - x1) * t, y1 + (y2 - y1) * t
            texto = f"{dist} m · {br(perda)} % · {lat} ms"
            cor = VERDE_ROTA if proposta else "#334155"
            partes.append(f'<rect x="{mx - 56}" y="{my - 9.5}" width="112" height="18" rx="9" '
                          f'fill="white" stroke="{cor}" stroke-width="0.8"/>')
            partes.append(f'<text x="{mx}" y="{my + 3.5}" font-size="10.5" text-anchor="middle" '
                          f'fill="{cor}">{texto}</text>')

    # 5) Módulos
    for sigla in sigic.lista_de_siglas():
        x, y = ponto(sigla)
        dados = colonia["modulos"][sigla]
        cor = CORES_TIPO[tipo_de(sigla)]
        if sigla in criticos:
            partes.append(f'<circle cx="{x}" cy="{y}" r="{40 * escala + 7}" fill="none" '
                          f'stroke="{VERMELHO}" stroke-width="3" stroke-dasharray="6 4"/>')
        partes.append(f'<circle cx="{x}" cy="{y}" r="{40 * escala}" fill="{cor}" stroke="white" stroke-width="3"/>')
        partes.append(f'<text x="{x}" y="{y - 2}" font-size="{15 * escala}" font-weight="700" '
                      f'text-anchor="middle" fill="white">{dados["consumo_kw"]} kW</text>')
        partes.append(f'<text x="{x}" y="{y + 15 * escala}" font-size="{11 * escala}" '
                      f'text-anchor="middle" fill="white">P{dados["prioridade"]}</text>')
        for numero, trecho in enumerate(quebrar_nome(sigic.nome_do_modulo(sigla))):
            partes.append(f'<text x="{x}" y="{y + 40 * escala + 17 + numero * 15}" font-size="13" '
                          f'font-weight="700" text-anchor="middle" fill="#0f172a" paint-order="stroke" '
                          f'stroke="white" stroke-width="4">{trecho}</text>')
    partes.append("</svg>")
    return "\n".join(partes)


def legenda_tipos():
    itens = []
    for tipo, cor in CORES_TIPO.items():
        itens.append(f'<span class="item"><i style="background:{cor}"></i>{tipo}</span>')
    return "".join(itens)


def montar_html():
    colonia = sigic.criar_colonia()
    total_consumo = sum(m["consumo_kw"] for m in colonia["modulos"].values())
    balanco = sigic.balanco_energetico(colonia)
    eficiencia = sigic.relatorio_eficiencia(colonia)
    criticos = sigic.modulos_criticos(colonia)
    pontes = sigic.conexoes_criticas(colonia)
    rota_dist = sigic.rota_otima(colonia, "ENERGIA", "MEDICO", "distancia")
    rota_perda = sigic.rota_otima(colonia, "ENERGIA", "MEDICO", "perda")
    expansao = sigic.simular_expansao(colonia)
    medico = sigic.otimizar_divisao(expansao["colonia_expandida"], "ENERGIA", "MEDICO",
                                    colonia["modulos"]["MEDICO"]["consumo_kw"])
    habitacao = sigic.otimizar_divisao(colonia, "ENERGIA", "HABITACAO", 25)

    linhas_tabela = ""
    for sigla in sigic.lista_de_siglas():
        d = colonia["modulos"][sigla]
        linhas_tabela += (f"<tr><td><i style='background:{CORES_TIPO[tipo_de(sigla)]}'></i>"
                          f"{sigic.nome_do_modulo(sigla)}</td><td>{d['consumo_kw']}</td>"
                          f"<td>{d['prioridade']}</td><td>{d['capacidade_kwh']}</td>"
                          f"<td>{d['comunicacao']}</td><td>{d['status']}</td></tr>")

    texto_criticos = "; ".join(
        f"{sigic.nome_do_modulo(m)} (isola {', '.join(sigic.nome_do_modulo(s) for s in g[0])})"
        for m, g in criticos)
    texto_pontes = "; ".join(f"{sigic.nome_do_modulo(a)}–{sigic.nome_do_modulo(b)}" for a, b in pontes)

    def caminho_txt(c):
        return " → ".join(sigic.nome_do_modulo(s) for s in c)

    css = """
    @page { size: A4 landscape; margin: 0; }
    * { box-sizing: border-box; }
    body { margin: 0; font-family: Helvetica, Arial, sans-serif; color: #0f172a; }
    .pagina { width: 297mm; height: 210mm; padding: 9mm 11mm; page-break-after: always;
              display: flex; flex-direction: column; overflow: hidden; }
    .pagina:last-child { page-break-after: auto; }
    header { display: flex; justify-content: space-between; align-items: baseline;
             border-bottom: 2px solid #0f172a; padding-bottom: 2mm; margin-bottom: 3mm; }
    h1 { font-size: 19pt; margin: 0; } h2 { font-size: 12pt; margin: 0 0 2mm; }
    .sub { font-size: 9pt; color: #475569; }
    .corpo { display: flex; gap: 6mm; flex: 1; min-height: 0; }
    .mapa { flex: 1; min-width: 0; } .mapa svg { width: 100%; height: 100%; }
    .lado { width: 78mm; font-size: 8.6pt; display: flex; flex-direction: column; gap: 3mm; }
    .caixa { border: 1px solid #cbd5e1; border-radius: 3mm; padding: 2.5mm 3mm; }
    .caixa.alerta { border-color: #dc2626; background: #fef2f2; }
    .caixa.ok { border-color: #059669; background: #ecfdf5; }
    table { border-collapse: collapse; width: 100%; font-size: 7.6pt; }
    th, td { text-align: left; padding: 0.7mm 1mm; border-bottom: 1px solid #e2e8f0; }
    th { font-size: 7pt; color: #475569; }
    i { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 4px; }
    .item { margin-right: 3mm; white-space: nowrap; font-size: 8pt; }
    .linha-leg { display: inline-block; width: 22px; height: 0; vertical-align: middle; margin-right: 4px; }
    .duas { display: flex; gap: 6mm; flex: 1; min-height: 0; }
    .duas > div { flex: 1; display: flex; flex-direction: column; min-width: 0; }
    .duas svg { width: 100%; height: 92mm; }
    .duas .caixa { font-size: 8.6pt; margin-top: 2mm; }
    .duas h2 { margin-bottom: 0; }
    p { margin: 1mm 0; }
    """

    pagina1 = f"""
    <section class="pagina">
      <header><h1>Rede da Colônia Aurora Siger</h1>
        <span class="sub">SIGIC · FIAP Fase 4 · grafo não direcionado e ponderado ·
        {len(colonia['modulos'])} módulos (vértices) · {len(colonia['conexoes'])} cabos (arestas)</span></header>
      <div class="corpo">
        <div class="mapa">{svg_rede(colonia)}</div>
        <div class="lado">
          <div class="caixa"><h2>Como ler</h2>
            <p>Círculo = módulo; dentro: consumo (kW) e prioridade (P5 = vital, P1 = adiável).</p>
            <p>Linha = cabo. Pesos: <b>distância · perda de energia · latência</b>.</p>
            <p><span class="linha-leg" style="border-top:3px dashed {VERMELHO}"></span>cabo crítico
               &nbsp; <svg width="16" height="16" style="vertical-align:middle"><circle cx="8" cy="8" r="6" fill="none" stroke="{VERMELHO}" stroke-width="2" stroke-dasharray="3 2"/></svg> módulo crítico</p>
            <div>{legenda_tipos()}</div></div>
          <div class="caixa"><h2>Módulos</h2>
            <table><tr><th>Módulo</th><th>kW</th><th>Prio</th><th>kWh</th><th>Com/h</th><th>Status</th></tr>
            {linhas_tabela}</table></div>
          <div class="caixa"><h2>Por que esta estrutura</h2>
            <p>O núcleo (Armazenamento, Controle, Habitação e Oxigênio) forma triângulos: se um cabo falha,
               há outro caminho. A Usina alimenta o Armazenamento, que distribui para a base.
               Médico e Comunicação têm um único cabo: são os pontos frágeis que o SIGIC detecta.</p></div>
          <div class="caixa"><h2>Energia</h2>
            <p>Consumo {total_consumo} kW · geração {br(round(balanco['geracao_kw'], 1))} kW ·
               perda nos cabos {br(round(eficiencia['perda_kw'], 2))} kW
               (eficiência {br(round(eficiencia['eficiencia_global'] * 100, 2))} %).
               Bateria de {colonia['bateria_kwh']} kWh: autonomia de {br(round(balanco['autonomia_h'], 1))} h.</p></div>
        </div>
      </div>
    </section>"""

    pagina2 = f"""
    <section class="pagina">
      <header><h1>Rotas, pontos críticos e expansão</h1>
        <span class="sub">Resultados calculados pelo SIGIC (Dijkstra, BFS e modelo de perda)</span></header>
      <div class="duas">
        <div>
          <h2>Energia até o Suporte Médico (Dijkstra)</h2>
          {svg_rede(colonia, rotulos=False, destaques=[(rota_dist['caminho'], AZUL_ROTA, -6),
                                                      (rota_perda['caminho'], VERDE_ROTA, 6)])}
          <div class="caixa">
            <p><b style="color:{AZUL_ROTA}">Menor distância:</b> {caminho_txt(rota_dist['caminho'])} =
               {rota_dist['custos_da_rota']['distancia']} m, {br(rota_dist['custos_da_rota']['perda'])} % de perda.</p>
            <p><b style="color:{VERDE_ROTA}">Menor perda:</b> {caminho_txt(rota_perda['caminho'])} =
               {rota_perda['custos_da_rota']['distancia']} m, {br(rota_perda['custos_da_rota']['perda'])} % de perda.
               O caminho mais curto não é o que menos desperdiça.</p>
          </div>
          <div class="caixa alerta">
            <p><b>Módulos críticos (BFS):</b> {texto_criticos}.</p>
            <p><b>Cabos críticos:</b> {texto_pontes}.</p>
          </div>
        </div>
        <div>
          <h2>Expansão proposta: cabos redundantes (ESG)</h2>
          {svg_rede(expansao['colonia_expandida'], rotulos=False, marcar_criticos=False,
                    propostas=expansao['novas_conexoes'])}
          <div class="caixa ok">
            <p><b>+ {expansao['metros_de_cabo']} m de cabo</b>
               ({'; '.join(sigic.nome_do_modulo(a) + '–' + sigic.nome_do_modulo(b) for a, b, *_ in expansao['novas_conexoes'])}).</p>
            <p>Módulos críticos: {len(expansao['criticos_antes'])} → {len(expansao['criticos_depois'])} ·
               cabos críticos: {len(expansao['pontes_antes'])} → {len(expansao['pontes_depois'])}.</p>
            <p>Com duas rotas, o Médico divide a energia e a perda cai
               {br(round(medico['economia_percentual'], 1))} %.</p>
          </div>
          <div class="caixa">
            <p><b>Modelo de perda (efeito Joule):</b> L(x) = k₁(xP)² + k₂((1−x)P)².
               Mínimo em x* = k₂/(k₁+k₂). Habitação a 25 kW: x* = {br(round(habitacao['x_analitico'] * 100, 1))} %
               pelo cabo direto; perda {br(round(habitacao['perda_so_rota1_kw'], 3))} →
               {br(round(habitacao['perda_otima_kw'], 3))} kW
               (−{br(round(habitacao['economia_percentual'], 1))} %).</p>
          </div>
        </div>
      </div>
    </section>"""

    return f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">
    <title>Rede da Colônia Aurora Siger</title><style>{css}</style></head>
    <body>{pagina1}{pagina2}</body></html>"""


if __name__ == "__main__":
    caminho_html = os.path.join(PASTA, "rede_colonia.html")
    caminho_pdf = os.path.join(RAIZ, "rede_colonia.pdf")
    with open(caminho_html, "w", encoding="utf-8") as arquivo:
        arquivo.write(montar_html())
    print(f"HTML: {caminho_html}")
    if os.path.exists(CHROME):
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={caminho_pdf}", "file://" + caminho_html],
                       check=True, capture_output=True)
        print(f"PDF:  {caminho_pdf}")
    else:
        print("Chrome não encontrado: abra o HTML no navegador e use Imprimir > Salvar como PDF.")
