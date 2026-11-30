"""
Gera documentacao_complementar.pdf (e o .html de origem) com TODOS os números
calculados pelo próprio SIGIC (codigo_fonte.py). Se um dado mudar, basta rodar
de novo e o documento acompanha.

Para rodar (na pasta do projeto):  python3 arquivos_auxiliares/gerar_documentacao.py
"""
import os
import subprocess
import sys

PASTA = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(PASTA)
sys.path.insert(0, RAIZ)
sys.path.insert(0, PASTA)
import codigo_fonte as sigic  # noqa: E402
from gerar_diagrama import (CHROME, CORES_TIPO, AZUL_ROTA, VERDE_ROTA, br,  # noqa: E402
                            svg_rede, tipo_de, legenda_tipos)

REPOSITORIO = "https://github.com/MRC888/aurora-sigic"
EQUIPE = (("Alice Brenda", "574916"), ("Douglas Goltz", "574439"), ("Marcelo Santos", "576131"))


def nome(sigla):
    return sigic.nome_do_modulo(sigla)


def caminho(c):
    return " → ".join(nome(s) for s in c)


def n(valor, casas=2):
    return br(round(valor, casas))


def montar():
    colonia = sigic.criar_colonia()
    testes = contar_testes()
    total_consumo = sum(m["consumo_kw"] for m in colonia["modulos"].values())
    balanco = sigic.balanco_energetico(colonia)
    tempestade = sigic.balanco_energetico(colonia, 0.3)
    otimo = sigic.relatorio_eficiencia(colonia, "otimizado")
    por_distancia = sigic.relatorio_eficiencia(colonia, "distancia")
    criticos = sigic.modulos_criticos(colonia)
    pontes = sigic.conexoes_criticas(colonia)
    rotas = {c: sigic.rota_otima(colonia, "ENERGIA", "MEDICO", c) for c in sigic.CRITERIOS}
    bfs = sigic.bfs(colonia, "CONTROLE")
    dfs = sigic.dfs(colonia, "CONTROLE")
    hab = sigic.otimizar_divisao(colonia, "ENERGIA", "HABITACAO", 25)
    hab_dobro = sigic.otimizar_divisao(colonia, "ENERGIA", "HABITACAO", 50)
    manut_hab = sigic.simular_manutencao(colonia, "HABITACAO")
    manut_oxi = sigic.simular_manutencao(colonia, "OXIGENIO")
    plano_50 = sigic.plano_de_racionamento(colonia, 0.5, 12)
    plano_30 = sigic.plano_de_racionamento(colonia, 0.3, 24)
    expansao = sigic.simular_expansao(colonia)
    medico_exp = sigic.otimizar_divisao(expansao["colonia_expandida"], "ENERGIA", "MEDICO", 12)
    economia_rota = por_distancia["perda_kw"] - otimo["perda_kw"]

    outros_destinos = []
    for destino, potencia in (("OXIGENIO", 22), ("CONTROLE", 18), ("AGRICULTURA", 20),
                              ("LABORATORIO", 16), ("PROCESSAMENTO", 28)):
        r = sigic.otimizar_divisao(colonia, "ENERGIA", destino, potencia)
        outros_destinos.append((destino, potencia, r))

    # ---------- tabelas ----------
    tabela_modulos = ""
    for sigla in sigic.lista_de_siglas():
        d = colonia["modulos"][sigla]
        tabela_modulos += (f"<tr><td><i style='background:{CORES_TIPO[tipo_de(sigla)]}'></i>{nome(sigla)}</td>"
                           f"<td>{tipo_de(sigla)}</td><td>{d['consumo_kw']}</td><td>{d['geracao_kw']}</td>"
                           f"<td>{d['prioridade']}</td><td>{d['capacidade_kwh']}</td>"
                           f"<td>{d['comunicacao']}</td><td>{d['status']}</td></tr>")
    tabela_cabos = ""
    for a, b, dist, perda, lat in colonia["conexoes"]:
        critico = (a, b) in pontes
        tabela_cabos += (f"<tr{' class=crit' if critico else ''}><td>{nome(a)} — {nome(b)}</td>"
                         f"<td>{dist}</td><td>{br(perda)}</td><td>{lat}</td></tr>")
    tabela_ef = ""
    for sigla, consumo, ef, perda in otimo["linhas"]:
        tabela_ef += f"<tr><td>{nome(sigla)}</td><td>{consumo}</td><td>{n(ef * 100)} %</td><td>{n(perda, 3)}</td></tr>"
    tabela_gradiente = ""
    for t, x, perda in hab["iteracoes"][:8]:
        tabela_gradiente += f"<tr><td>{t}</td><td>{n(x, 4)}</td><td>{n(perda, 4)}</td></tr>"
    tabela_outros = ""
    for destino, potencia, r in outros_destinos:
        tabela_outros += (f"<tr><td>{nome(destino)}</td><td>{potencia}</td><td>{n(r['x_analitico'] * 100, 1)} %</td>"
                          f"<td>{n(r['x_gradiente'] * 100, 1)} %</td><td>{len(r['iteracoes']) - 1}</td>"
                          f"<td>−{n(r['economia_percentual'], 1)} %</td></tr>")
    camadas = {}
    for sigla in bfs["ordem"]:
        camadas.setdefault(bfs["saltos"][sigla], []).append(nome(sigla))
    texto_camadas = "".join(f"<li><b>{k} salto(s):</b> {', '.join(v)}</li>" for k, v in camadas.items())
    texto_criticos = "; ".join(f"<b>{nome(m)}</b> (isola {', '.join(nome(s) for s in g[0])})" for m, g in criticos)
    texto_pontes = "; ".join(f"{nome(a)}–{nome(b)}" for a, b in pontes)

    def decisoes(plano):
        return "".join(f"<li>{d} <span class=regra>[{r}]</span></li>" for d, r in plano["colonia"]["log"])

    equipe = " · ".join(f"{p} (RM {rm})" for p, rm in EQUIPE)

    css = """
    @page { size: A4; margin: 16mm 17mm 16mm 17mm; }
    body { font-family: Helvetica, Arial, sans-serif; color: #0f172a; font-size: 10.2pt; line-height: 1.45; }
    h1 { font-size: 21pt; margin: 0 0 2mm; } h2 { font-size: 14pt; margin: 7mm 0 2mm; border-bottom: 2px solid #0f172a;
         padding-bottom: 1mm; page-break-after: avoid; } h3 { font-size: 11pt; margin: 4mm 0 1mm; page-break-after: avoid; }
    p { margin: 1.4mm 0; } ul, ol { margin: 1mm 0; padding-left: 5mm; } li { margin: 0.6mm 0; }
    table { border-collapse: collapse; width: 100%; font-size: 8.8pt; margin: 2mm 0; page-break-inside: avoid; }
    th, td { text-align: left; padding: 1mm 1.6mm; border-bottom: 1px solid #e2e8f0; vertical-align: top; }
    th { background: #f1f5f9; font-size: 8.4pt; }
    tr.crit td { color: #dc2626; font-weight: 700; }
    i { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 4px; }
    .item { margin-right: 3mm; white-space: nowrap; font-size: 8.4pt; }
    .capa { height: 255mm; display: flex; flex-direction: column; justify-content: center; page-break-after: always; }
    .capa .missao { font-size: 11pt; color: #475569; letter-spacing: 0.08em; text-transform: uppercase; }
    .capa h1 { font-size: 30pt; line-height: 1.15; margin: 4mm 0; }
    .capa .sub { font-size: 13pt; color: #334155; max-width: 150mm; }
    .capa .dados { margin-top: 16mm; font-size: 10.5pt; border-left: 4px solid #2563eb; padding-left: 4mm; }
    .caixa { border: 1px solid #cbd5e1; border-radius: 2.5mm; padding: 2.5mm 3.5mm; margin: 2.5mm 0; page-break-inside: avoid; }
    .formula { font-family: "Courier New", monospace; background: #f8fafc; border: 1px solid #e2e8f0;
               border-radius: 2mm; padding: 2.5mm 3.5mm; margin: 2mm 0; font-size: 9.6pt; page-break-inside: avoid; }
    .destaque { background: #ecfdf5; border-color: #059669; } .alerta { background: #fef2f2; border-color: #dc2626; }
    .figura { page-break-inside: avoid; margin: 2mm 0; } .figura svg { width: 100%; height: auto; max-height: 112mm; }
    .legenda { font-size: 8.4pt; color: #475569; }
    .regra { color: #64748b; font-size: 8.6pt; }
    .quebra { page-break-before: always; }
    code { font-family: "Courier New", monospace; font-size: 9pt; background: #f1f5f9; padding: 0 1mm; border-radius: 1mm; }
    """

    corpo = f"""
<section class="capa">
  <div class="missao">FIAP · Ciência da Computação · Fase 4 · Missão Aurora Siger</div>
  <h1>SIGIC<br>Sistema Inteligente de Gerenciamento da Infraestrutura da Colônia</h1>
  <div class="sub">Documentação complementar: a infraestrutura da colônia como grafo, os algoritmos de redes,
  as estruturas de dados, o modelo matemático e as decisões de sustentabilidade e governança.</div>
  <div class="dados">
    <p><b>Equipe:</b> {equipe}</p>
    <p><b>Código:</b> {REPOSITORIO}</p>
    <p><b>Arquivo principal:</b> <code>codigo_fonte.py</code> (Python 3 puro, sem bibliotecas externas)</p>
    <p><b>Evidência:</b> {testes} testes automáticos · todos os números deste documento são calculados pelo sistema</p>
  </div>
</section>

<h2>1. A infraestrutura da colônia</h2>
<p>Com a expansão da Aurora Siger, energia, dados e recursos passaram a circular entre muitos módulos, e surgiram
desperdício, rotas ineficientes e pontos frágeis. O SIGIC organiza essa infraestrutura em <b>{len(colonia['modulos'])} módulos</b>:
os 8 pedidos no enunciado mais a <b>Usina Solar</b> (de onde a energia nasce) e o <b>Processamento de Recursos</b>,
citado na narrativa do capítulo.</p>
<table><tr><th>Módulo</th><th>Tipo</th><th>Consumo (kW)</th><th>Geração (kW)</th><th>Prioridade</th>
<th>Armaz. (kWh)</th><th>Comunicação (trocas/h)</th><th>Status</th></tr>{tabela_modulos}</table>
<p class="legenda">Prioridade: 5 = vital (suporte à vida e operação essencial) … 1 = adiável. Status possíveis: ativo,
manutenção ou alerta (a Agricultura começa em alerta). Consumo total: <b>{total_consumo} kW</b>; geração: <b>{n(balanco['geracao_kw'], 1)} kW</b>;
bateria do Armazenamento: <b>{colonia['bateria_kwh']} kWh</b> (capacidade de 600 kWh).</p>

<h2>2. A rede representada como grafo</h2>
<p>Cada módulo é um <b>vértice</b> e cada cabo de energia e dados é uma <b>aresta</b>. Como o cabo funciona nos dois sentidos,
o grafo é <b>não direcionado</b>. Como cada cabo tem custo, ele é <b>ponderado</b>, com três pesos por aresta:</p>
<ul><li><b>distância (m):</b> usada em obras e manutenção;</li>
<li><b>perda de energia (%):</b> usada para distribuir energia;</li>
<li><b>latência (ms):</b> usada para trafegar dados.</li></ul>
<div class="figura">{svg_rede(colonia)}</div>
<p class="legenda">{legenda_tipos()} · linha tracejada vermelha = cabo crítico · anel tracejado = módulo crítico.
O mapa completo, em página inteira, está em <code>rede_colonia.pdf</code>.</p>

<h3>Por que a rede foi montada assim</h3>
<ul>
<li><b>Núcleo em triângulos:</b> Armazenamento, Controle, Habitação e Oxigênio formam ciclos. Se um cabo do núcleo
falha, a energia encontra outro caminho.</li>
<li><b>Fluxo de energia:</b> a Usina carrega o Armazenamento, que distribui para a base. Por isso as rotas de energia partem do Armazenamento.</li>
<li><b>Anel externo:</b> Processamento, Agricultura e Laboratório criam caminhos alternativos para a periferia.</li>
<li><b>Pontos frágeis reais:</b> o Suporte Médico e a Comunicação têm um único cabo cada. Isso reproduz o problema descrito
no enunciado e permite ao SIGIC detectá-lo e propor a correção (seção 6.2).</li>
</ul>
<table><tr><th>Cabo (aresta)</th><th>Distância (m)</th><th>Perda (%)</th><th>Latência (ms)</th></tr>{tabela_cabos}</table>

<h2>3. Estruturas de dados em Python</h2>
<table>
<tr><th>Estrutura</th><th>Onde está</th><th>Por que foi escolhida</th></tr>
<tr><td><b>Tupla</b></td><td><code>MODULOS_FIXOS</code>: (sigla, nome, tipo); cada cabo em <code>CONEXOES_INICIAIS</code></td>
<td>Dados que <b>não mudam</b>. A tupla é imutável: o sistema não consegue alterar o nome de um módulo ou um cabo físico por engano.
A ordem de <code>MODULOS_FIXOS</code> também define o índice de cada vértice na matriz.</td></tr>
<tr><td><b>Dicionário</b></td><td><code>DADOS_INICIAIS</code> (sigla → dados operacionais); lista de adjacência; índice sigla → posição</td>
<td>Dados que <b>mudam</b> na simulação (status, prioridade) e precisam ser achados <b>pela sigla</b>. O dicionário é uma tabela hash:
a busca é direta, sem percorrer a lista toda.</td></tr>
<tr><td><b>Lista</b></td><td><code>CONEXOES_INICIAIS</code> (arestas); fila da BFS; ordem da DFS; log de decisões</td>
<td>Coleções em <b>ordem</b> que crescem: as arestas são percorridas uma a uma para montar o grafo; a fila da BFS cresce no fim
e é lida do início; o log guarda as decisões na ordem em que aconteceram.</td></tr>
<tr><td><b>Matriz</b> (lista de listas)</td><td><code>matriz_adjacencia</code> (0/1) e <code>matriz_pesos</code> (10 × 10)</td>
<td>Responde "o módulo A liga no B?" em uma consulta, O(1). É a entrada do Dijkstra didático do Cap 3. Em grafo não
direcionado, a matriz é simétrica (testado).</td></tr>
<tr><td><b>Lista de adjacência</b> (dicionário de listas)</td><td><code>lista_adjacencia</code></td>
<td>Guarda só os vizinhos que existem: espaço O(V + E). BFS e DFS só precisam "listar vizinhos", e aqui a lista já vem pronta.</td></tr>
</table>
<p>As duas representações do grafo saem da mesma lista de arestas. Um teste confere que matriz e lista contam exatamente os
mesmos vizinhos para todos os módulos. Antes de abrir o menu, <code>validar_colonia</code> recusa status inválido, prioridade fora
de 1 a 5, cabo repetido, cabo ligando um módulo a ele mesmo e peso menor ou igual a zero (o Dijkstra exige peso não negativo, e
0 na matriz significa "sem cabo").</p>

<h2>4. Algoritmos de redes</h2>
<h3>4.1 BFS: busca em largura (explorar a rede)</h3>
<p>A BFS usa uma <b>fila</b>: visita primeiro os vizinhos diretos, depois os vizinhos dos vizinhos, e guarda o "pai" de cada módulo
para refazer o caminho. A partir do Centro de Controle:</p>
<ul>{texto_camadas}</ul>
<p>Assim a BFS também dá o caminho com <b>menos conexões</b> (cada conexão é um repasse de mensagem).</p>
<h3>4.2 DFS: busca em profundidade e componentes</h3>
<p>A DFS é <b>recursiva</b>: segue um caminho até o fim antes de voltar. A lista de visitados impede que os ciclos da rede façam a
recursão girar para sempre. Ordem a partir do Controle: {caminho(dfs)}. Repetindo a DFS em cada módulo ainda não visitado,
o sistema conta as <b>componentes conexas</b>. Na rede atual há {len(sigic.componentes_conexas(colonia))}, ou seja, todos os módulos se alcançam.</p>
<h3>4.3 Dijkstra: caminho mínimo</h3>
<p>Implementado na versão O(V²) do Cap 3: escolhe o módulo não finalizado com menor custo, finaliza e <b>relaxa</b> as arestas dele
(se passar por ele deixa o vizinho mais barato, atualiza o custo e o pai). O usuário escolhe o critério. Exemplo do enunciado,
do Armazenamento de Energia até o Suporte Médico:</p>
<table><tr><th>Critério</th><th>Rota ótima</th><th>Custo</th></tr>
<tr><td style="color:{AZUL_ROTA}"><b>Distância</b></td><td>{caminho(rotas['distancia']['caminho'])}</td><td>{rotas['distancia']['custo']} m</td></tr>
<tr><td style="color:{VERDE_ROTA}"><b>Perda</b></td><td>{caminho(rotas['perda']['caminho'])}</td><td>{n(rotas['perda']['custo'], 1)} %</td></tr>
<tr><td><b>Latência</b></td><td>{caminho(rotas['latencia']['caminho'])}</td><td>{rotas['latencia']['custo']} ms</td></tr></table>
<p>O caminho mais curto ({rotas['distancia']['custo']} m) perde {n(rotas['distancia']['custos_da_rota']['perda'], 1)} % da energia;
o de menor perda é {rotas['perda']['custos_da_rota']['distancia'] - rotas['distancia']['custo']} m mais longo, mas desperdiça só
{n(rotas['perda']['custo'], 1)} %. <b>Validação:</b> um teste compara o Dijkstra com a força bruta (todos os caminhos possíveis) nos 300 casos
(10 origens × 10 destinos × 3 critérios): todos iguais.</p>

<h3>4.4 Conexões críticas</h3>
<p>Para cada módulo (e depois para cada cabo), o sistema o retira da rede e roda uma BFS. Se a BFS não alcança mais todos os
módulos, aquele elemento é crítico: sua falha parte a colônia.</p>
<div class="caixa alerta"><p><b>Módulos críticos:</b> {texto_criticos}.<br><b>Cabos críticos:</b> {texto_pontes}.</p></div>

<h3>4.5 Otimização de rotas e eficiência operacional</h3>
<p>Para entregar o consumo de um módulo, o Armazenamento envia consumo ÷ eficiência da rota. A eficiência é o produto do que
sobra em cada cabo: (1 − p₁)(1 − p₂)…</p>
<table><tr><th>Módulo</th><th>Consumo (kW)</th><th>Eficiência</th><th>Perda (kW)</th></tr>{tabela_ef}</table>
<p>Distribuindo pela rota de <b>menor perda</b>, a rede perde <b>{n(otimo['perda_kw'], 3)} kW</b> (eficiência global de {n(otimo['eficiencia_global'] * 100)} %).
Pela rota de menor cabo, perderia {n(por_distancia['perda_kw'], 3)} kW. A economia é de {n(economia_rota, 3)} kW, ou {n(economia_rota * 24)} kWh por dia.
O ganho é pequeno porque os cabos já são eficientes; a otimização maior vem da divisão de carga (seção 5).</p>

<h3>4.6 Simulações operacionais</h3>
<ul>
<li><b>Manutenção da Habitação:</b> o Suporte Médico fica sem energia ({', '.join(nome(s) for s in manut_hab['sem_energia'])}).
Como ele é vital, o SIGIC emite um <b>bloqueio de governança</b>: a manutenção só pode ocorrer com um cabo provisório.</li>
<li><b>Manutenção do Oxigênio:</b> ninguém fica sem energia; a Agricultura é desviada por
{caminho(manut_oxi['rotas_alteradas'][0][2])}, e a perda sobe de {n(manut_oxi['perda_antes_kw'], 3)} para {n(manut_oxi['perda_depois_kw'], 3)} kW.</li>
<li><b>Balanço normal:</b> demanda de {n(balanco['demanda_kw'], 1)} kW (consumo + perdas) contra geração de {n(balanco['geracao_kw'], 1)} kW. O déficit de
{n(-balanco['saldo_kw'], 1)} kW é coberto pela bateria por {n(balanco['autonomia_h'], 1)} h.</li>
<li><b>Tempestade de poeira (geração a 30 %):</b> sem ação, a bateria dura só {n(tempestade['autonomia_h'], 1)} h. O racionamento está na seção 6.</li>
</ul>

<h2>5. Modelagem matemática e otimização</h2>
<h3>5.1 Fenômeno escolhido: perda de energia nos cabos</h3>
<p>Em um condutor, a potência perdida por efeito Joule é P<sub>perda</sub> = R·I², e a corrente é I = P/V. Logo, a perda cresce com o
<b>quadrado</b> da potência enviada: P<sub>perda</sub> = k·P², com k = R/V². Isso tem uma consequência prática: se a energia for
dividida entre <b>duas rotas</b>, cada rota leva menos carga e a perda total cai.</p>
<div class="formula">L(x) = k₁·(x·P)² + k₂·((1 − x)·P)²,   0 ≤ x ≤ 1</div>
<table><tr><th>Variável</th><th>Significado</th></tr>
<tr><td>L(x)</td><td>Perda total de energia (kW) ao dividir o envio</td></tr>
<tr><td>x</td><td>Fração da potência enviada pela rota 1 (o restante, 1 − x, vai pela rota 2)</td></tr>
<tr><td>P</td><td>Potência que o módulo de destino precisa receber (kW)</td></tr>
<tr><td>k₁, k₂</td><td>Coeficiente de perda de cada rota (1/kW): soma de (perda % ÷ 100) ÷ 25 kW dos cabos da rota.
A perda % foi medida com carga de referência de 25 kW; cabos em série somam suas resistências.</td></tr>
<tr><td>Rota 1, rota 2</td><td>Rota 1 = Dijkstra por perda; rota 2 = Dijkstra de novo <b>sem</b> os cabos da rota 1 (rotas independentes)</td></tr>
</table>

<h3>5.2 Otimização com derivadas</h3>
<div class="formula">L'(x)  = 2·P²·(k₁·x − k₂·(1 − x))<br>L'(x) = 0  ⟹  x* = k₂ / (k₁ + k₂)<br>
L''(x) = 2·P²·(k₁ + k₂) &gt; 0  ⟹  x* é ponto de MÍNIMO<br>L(x*) = P²·k₁·k₂ / (k₁ + k₂)</div>
<p><b>Caso Habitação ({hab['potencia_kw']} kW):</b> rota 1 = {caminho(hab['rota1'])} (k₁ = {hab['k1']:.6f});
rota 2 = {caminho(hab['rota2'])} (k₂ = {hab['k2']:.6f}).</p>
<div class="caixa destaque"><p>x* = {n(hab['x_analitico'] * 100, 1)} % pelo cabo direto e {n((1 - hab['x_analitico']) * 100, 1)} % pelo Centro de Controle.
Perda: tudo pela rota 1 = {n(hab['perda_so_rota1_kw'], 3)} kW; tudo pela rota 2 = {n(hab['perda_so_rota2_kw'], 3)} kW;
<b>divisão ótima = {n(hab['perda_otima_kw'], 3)} kW (−{n(hab['economia_percentual'], 1)} %)</b>.</p></div>

<h3>5.3 Conferência numérica: gradiente descendente</h3>
<p>Para confirmar o resultado sem a fórmula, o sistema calcula a derivada numericamente, pela diferença central
(L(x + h) − L(x − h)) / 2h, e aplica o gradiente descendente do Cap 4, partindo de "tudo pela rota 1" (x = 1):</p>
<div class="formula">x(t+1) = x(t) − η · L'(x(t)),   η = {sigic.TAXA_APRENDIZAGEM}</div>
<table style="width:60%"><tr><th>t</th><th>x</th><th>L(x) (kW)</th></tr>{tabela_gradiente}</table>
<p>O método chega a x = {n(hab['x_gradiente'] * 100, 2)} % em {len(hab['iteracoes']) - 1} iterações, igual à fórmula. A derivada numérica
em x* vale {hab['derivada_no_otimo']:.1e} e a segunda derivada, {n(hab['segunda_derivada'], 3)} (positiva: mínimo). O mesmo ocorre nas outras rotas:</p>
<table><tr><th>Destino</th><th>P (kW)</th><th>x* fórmula</th><th>x* gradiente</th><th>Iterações</th><th>Perda</th></tr>{tabela_outros}</table>
<p><b>Escolha do passo η:</b> numa parábola, o gradiente só converge se η &lt; 2/L''. Na rota do Processamento, L'' ≈ 4,7, então η precisa ser
menor que 0,43. Com η = 0,5 o método "pula" o mínimo e não converge (há um teste que registra isso). Por isso o sistema usa η = 0,2.</p>

<h3>5.4 Análise qualitativa</h3>
<ul>
<li>L(x) é uma <b>parábola com concavidade para cima</b> (L'' &gt; 0 em todo o intervalo): existe um único mínimo, e qualquer método de
descida chega a ele.</li>
<li>x* <b>não depende de P</b>: a proporção ideal entre as rotas vale para qualquer carga. Só depende da qualidade relativa dos cabos;
o cabo melhor (menor k) leva a fatia maior.</li>
<li>A perda mínima cresce com <b>P²</b>: dobrar a carga da Habitação para 50 kW faz a perda ótima ir de {n(hab['perda_otima_kw'], 3)} para
{n(hab_dobro['perda_otima_kw'], 3)} kW (4 vezes). A perda marginal, dL*/dP = 2·k<sub>eq</sub>·P, vale {n(sigic.perda_marginal(hab), 4)} kW por kW a mais.</li>
<li>Se não houver rota 2 (caso do Suporte Médico), não há divisão possível: a matemática aponta o mesmo ponto frágil que a BFS.</li>
</ul>
<h3>5.5 Relação com a operação da colônia</h3>
<p>O modelo mostra que <b>crescer só aumentando a geração é ineficiente</b>: como a perda cresce com o quadrado da carga, a expansão da
Aurora Siger precisa vir acompanhada de <b>novas rotas</b>. Na prática, é o princípio das redes inteligentes (smart grids) do Cap 7:
distribuir a carga entre caminhos, de forma automatizada, para reduzir perdas e aumentar a confiabilidade.</p>

<h2>6. Sustentabilidade e governança</h2>
<h3>6.1 Uso sustentável de energia</h3>
<ul>
<li><b>Rotear pela menor perda</b>, não pelo menor cabo: {n(economia_rota * 24)} kWh por dia a menos de desperdício.</li>
<li><b>Dividir a carga</b> entre rotas independentes: até −{n(max(r['economia_percentual'] for _, _, r in outros_destinos + [(0, 0, hab)]), 1)} % de perda por destino.</li>
<li><b>Armazenar com eficiência:</b> o Armazenamento usa baterias, cuja eficiência de ciclo supera 90 % (Cap 7), e cobre o déficit em vez de
superdimensionar a geração.</li>
</ul>
<h3>6.2 Expansão organizada da colônia</h3>
<p>Antes de acrescentar carga, o SIGIC propõe <b>redundância onde a rede é frágil</b> (opção 13 do menu):</p>
<div class="caixa destaque"><p>+ {expansao['metros_de_cabo']} m de cabo:
{'; '.join(f"{nome(a)}–{nome(b)} ({d} m)" for a, b, d, *_ in expansao['novas_conexoes'])}.<br>
Módulos críticos: {len(expansao['criticos_antes'])} → {len(expansao['criticos_depois'])} · cabos críticos: {len(expansao['pontes_antes'])} → {len(expansao['pontes_depois'])}.<br>
O Suporte Médico ganha a rota {caminho(medico_exp['rota2'])} e pode dividir a energia (−{n(medico_exp['economia_percentual'], 1)} % de perda).</p></div>
<p>Essa é a aplicação da <b>ecoeficiência</b> (Cap 8): mais resultado (resiliência e menos perda) com pouco recurso novo (260 m de cabo),
em vez de ampliar a geração.</p>
<h3>6.3 Priorização de sistemas críticos</h3>
<table><tr><th>Prioridade</th><th>Módulos</th><th>Tratamento</th></tr>
<tr><td>5 (vital)</td><td>Armazenamento, Controle, Habitação, Oxigênio, Médico</td><td>Nunca desligados pelo sistema</td></tr>
<tr><td>4</td><td>Usina Solar, Comunicação</td><td>Últimos a sair; a Usina, por gerar energia, não é desligada</td></tr>
<tr><td>3</td><td>Agricultura</td><td>Adiável por horas (estoque de alimentos)</td></tr>
<tr><td>2</td><td>Laboratório, Processamento</td><td>Primeiros a sair em racionamento</td></tr></table>
<p><b>Tempestade a 50 % por 12 h:</b></p><ul>{decisoes(plano_50)}</ul>
<p>Resultado: autonomia de {n(plano_50['balanco']['autonomia_h'], 1)} h, suficiente. <b>Tempestade a 30 % por 24 h:</b> mesmo desligando tudo que não é vital,
a autonomia fica em {n(plano_30['balanco']['autonomia_h'], 1)} h, e o sistema emite <b>ALERTA CRÍTICO</b> para decisão humana.</p>
<h3>6.4 Governança tecnológica: critérios para as decisões do computador</h3>
<ol>
<li><b>Segurança antes de otimização:</b> nenhuma decisão automática desliga um módulo vital ou aprova manutenção que deixe um módulo vital sem energia.</li>
<li><b>Humano no controle:</b> o plano de racionamento só é aplicado com confirmação do operador; decisões sobre suporte à vida são sempre humanas.</li>
<li><b>Transparência:</b> toda decisão vai para um log com a <b>regra</b> que a gerou, que pode ser salvo em <code>arquivos_auxiliares/log_decisoes.txt</code>.</li>
<li><b>Regras explicáveis:</b> o critério de corte (menor prioridade; empate, maior consumo) é simples e auditável, sem "caixa-preta".</li>
<li><b>Dados confiáveis:</b> a validação impede decisões tomadas com dados incoerentes.</li>
<li><b>Verificação:</b> {testes} testes automáticos conferem algoritmos, simulações e regras de governança.</li>
</ol>
<h3>6.5 Redução de desperdícios</h3>
<ul>
<li>Roteamento por menor perda e divisão de carga (seções 4.5 e 5).</li>
<li>Desligamento planejado e ordenado em eventos climáticos, em vez de apagões descontrolados.</li>
<li>Manutenção simulada antes de executada, evitando desvios caros (no Oxigênio, a perda subiria
{n((manut_oxi['perda_depois_kw'] / manut_oxi['perda_antes_kw'] - 1) * 100, 1)} %).</li>
<li>Relação com o <b>tripé da sustentabilidade</b> e os <b>ODS</b> (Cap 8): ambiental (menos energia desperdiçada), social (proteção da
tripulação em primeiro lugar) e econômico (expansão com pouco material). Alinha-se aos ODS 7 (energia limpa e acessível),
9 (infraestrutura resiliente) e 12 (consumo responsável).</li>
</ul>

<h2>7. Como executar e evidências</h2>
<div class="formula">python3 codigo_fonte.py                     # menu com 13 opções<br>
python3 -m unittest testes_sigic -v           # {testes} testes<br>
python3 arquivos_auxiliares/gerar_exemplos.py  # refaz exemplos_saida.txt</div>
<p>O arquivo <code>arquivos_auxiliares/exemplos_saida.txt</code> registra uma execução real de todas as opções do menu, com as respostas digitadas.</p>

<h2>8. Limitações e hipóteses</h2>
<ul>
<li>Os valores de consumo, distâncias, perdas e bateria foram <b>definidos pela equipe</b>, como o enunciado permite. Não são medições reais.</li>
<li>O modelo de perda calibra os cabos em 25 kW e <b>ignora a queda de tensão</b>; serve para comparar cenários, não para dimensionar cabos reais.</li>
<li>No Dijkstra, as perdas % dos cabos são <b>somadas</b> (aproximação válida para perdas pequenas); a eficiência exata, que multiplica as sobras, é usada nos relatórios.</li>
<li>O balanço energético é instantâneo (kW); não simula a variação da geração ao longo do dia.</li>
</ul>

<h2>9. Referências</h2>
<ul class="legenda">
<li>FIAP. Fase 4, Cap 1: A Aurora Sustenta a Energia que Mantém a Colônia Viva (enunciado).</li>
<li>FIAP. Fase 4, Cap 2: A Manipulação de Dados que Sustenta as Análises Energéticas da Colônia (listas, tuplas, dicionários, matrizes).</li>
<li>FIAP. Fase 4, Cap 3: Os Grafos que Modelam as Rotas de Distribuição de Energia (BFS, DFS, Dijkstra).</li>
<li>FIAP. Fase 4, Cap 4: O Cálculo Diferencial que Modela as Variações do Sistema Energético (derivadas, pontos críticos, gradiente descendente).</li>
<li>FIAP. Fase 4, Cap 7: Os Sistemas de Armazenamento que Garantem Estabilidade à Colônia (armazenamento, perdas, redes inteligentes).</li>
<li>FIAP. Fase 4, Cap 8: As Relações entre Ciência e Tecnologia que Transformam a Evolução da Colônia (sustentabilidade, ODS, ESG, ecoeficiência).</li>
<li>SEDGEWICK, R.; WAYNE, K. <em>Algorithms</em>. 4. ed. Addison-Wesley, 2016 (citado no Cap 3).</li>
</ul>
"""
    return f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8">
<title>SIGIC — Documentação complementar</title><style>{css}</style></head><body>{corpo}</body></html>"""


def contar_testes():
    """Conta os testes de testes_sigic.py sem rodar nada (procura 'def test_')."""
    with open(os.path.join(RAIZ, "testes_sigic.py"), encoding="utf-8") as arquivo:
        return arquivo.read().count("    def test_")


if __name__ == "__main__":
    caminho_html = os.path.join(PASTA, "documentacao_complementar.html")
    caminho_pdf = os.path.join(RAIZ, "documentacao_complementar.pdf")
    with open(caminho_html, "w", encoding="utf-8") as arquivo:
        arquivo.write(montar())
    print(f"HTML: {caminho_html}")
    if os.path.exists(CHROME):
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={caminho_pdf}", "file://" + caminho_html],
                       check=True, capture_output=True)
        print(f"PDF:  {caminho_pdf}")
    else:
        print("Chrome não encontrado: abra o HTML no navegador e use Imprimir > Salvar como PDF.")
