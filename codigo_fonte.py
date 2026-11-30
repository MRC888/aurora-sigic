"""
SIGIC — Sistema Inteligente de Gerenciamento da Infraestrutura da Colônia
Missão Aurora Siger · FIAP Ciência da Computação · Fase 4

ARQUIVO PRINCIPAL. Para rodar:  python3 codigo_fonte.py

A colônia é modelada como um GRAFO NÃO DIRECIONADO E PONDERADO:
  - cada módulo da base é um VÉRTICE;
  - cada cabo de energia/dados entre dois módulos é uma ARESTA;
  - cada aresta tem 3 pesos: distância (m), perda de energia (%) e latência (ms).

Python puro: nenhuma biblioteca externa (regra 2.4 do enunciado).

Organização do arquivo:
  1. Constantes e dados da colônia (tuplas, dicionários e listas)
  2. Representações do grafo (matriz e lista de adjacência)
  3. Algoritmos de redes (BFS, DFS, componentes, Dijkstra)
  4. Análise operacional (pontos críticos, falhas, eficiência, racionamento)
  5. Modelagem matemática e otimização (perda Joule, derivadas, gradiente)
  6. Telas de exibição (procedimentos que mostram os resultados)
  7. Menu do terminal (entradas validadas e navegação)
"""

import os  # biblioteca padrão: só para achar a pasta arquivos_auxiliares/

# =============================================================================
# 1. CONSTANTES E DADOS DA COLÔNIA
# =============================================================================

# Critérios de peso das arestas. A posição de cada critério dentro da tupla
# da conexão fica guardada aqui, para o código nunca usar "número mágico".
CRITERIOS = {
    "distancia": 2,   # metros de cabo entre os módulos
    "perda": 3,       # % da energia perdida no cabo
    "latencia": 4,    # milissegundos para um dado atravessar a conexão
}

UNIDADES = {"distancia": "m", "perda": "%", "latencia": "ms"}

# Status operacionais possíveis de um módulo.
STATUS_VALIDOS = ("ativo", "manutencao", "alerta")

# Escala de prioridade operacional: 5 = vital para a sobrevivência, 1 = adiável.
PRIORIDADE_MAXIMA = 5
PRIORIDADE_MINIMA = 1
PRIORIDADE_VITAL = 5  # governança: módulo vital NUNCA é desligado automaticamente

# Energia guardada no Armazenamento no início da simulação (capacidade: 600 kWh).
CARGA_INICIAL_BATERIA_KWH = 420

# Módulo de onde a energia é distribuída para a base.
FONTE_DISTRIBUICAO = "ENERGIA"

# TUPLAS: informações FIXAS de cada módulo (sigla, nome, tipo).
# Por que tupla? Esses dados não mudam durante a operação; a tupla é imutável,
# então o sistema não consegue alterá-los por engano (Cap 2).
# A ORDEM desta tupla define o índice de cada vértice na matriz de adjacência.
MODULOS_FIXOS = (
    ("USINA", "Usina Solar", "geração"),
    ("ENERGIA", "Armazenamento de Energia", "armazenamento"),
    ("CONTROLE", "Centro de Controle", "operação"),
    ("HABITACAO", "Habitação", "suporte à vida"),
    ("OXIGENIO", "Produção de Oxigênio", "suporte à vida"),
    ("MEDICO", "Suporte Médico", "suporte à vida"),
    ("AGRICULTURA", "Agricultura", "produção"),
    ("LABORATORIO", "Laboratório Científico", "pesquisa"),
    ("COMUNICACAO", "Comunicação", "comunicação"),
    ("PROCESSAMENTO", "Processamento de Recursos", "produção"),
)

# DICIONÁRIO: dados OPERACIONAIS de cada módulo, que mudam com a simulação.
# Por que dicionário? A consulta é pela sigla (chave), sem precisar lembrar
# a posição; em Python o dict é uma tabela hash, com busca em tempo constante.
#   consumo_kw     -> energia necessária para funcionar
#   geracao_kw     -> energia que o módulo produz (só a usina gera)
#   prioridade     -> 1 (adiável) a 5 (vital)
#   capacidade_kwh -> energia que o módulo consegue armazenar
#   comunicacao    -> trocas de dados por hora com o resto da base
#   status         -> "ativo", "manutencao" ou "alerta"
DADOS_INICIAIS = {
    "USINA":         {"consumo_kw": 8,  "geracao_kw": 150, "prioridade": 4, "capacidade_kwh": 0,   "comunicacao": 12, "status": "ativo"},
    "ENERGIA":       {"consumo_kw": 4,  "geracao_kw": 0,   "prioridade": 5, "capacidade_kwh": 600, "comunicacao": 20, "status": "ativo"},
    "CONTROLE":      {"consumo_kw": 18, "geracao_kw": 0,   "prioridade": 5, "capacidade_kwh": 40,  "comunicacao": 60, "status": "ativo"},
    "HABITACAO":     {"consumo_kw": 25, "geracao_kw": 0,   "prioridade": 5, "capacidade_kwh": 30,  "comunicacao": 30, "status": "ativo"},
    "OXIGENIO":      {"consumo_kw": 22, "geracao_kw": 0,   "prioridade": 5, "capacidade_kwh": 50,  "comunicacao": 24, "status": "ativo"},
    "MEDICO":        {"consumo_kw": 12, "geracao_kw": 0,   "prioridade": 5, "capacidade_kwh": 20,  "comunicacao": 18, "status": "ativo"},
    "AGRICULTURA":   {"consumo_kw": 20, "geracao_kw": 0,   "prioridade": 3, "capacidade_kwh": 15,  "comunicacao": 10, "status": "alerta"},
    "LABORATORIO":   {"consumo_kw": 16, "geracao_kw": 0,   "prioridade": 2, "capacidade_kwh": 10,  "comunicacao": 15, "status": "ativo"},
    "COMUNICACAO":   {"consumo_kw": 10, "geracao_kw": 0,   "prioridade": 4, "capacidade_kwh": 12,  "comunicacao": 60, "status": "ativo"},
    "PROCESSAMENTO": {"consumo_kw": 28, "geracao_kw": 0,   "prioridade": 2, "capacidade_kwh": 25,  "comunicacao": 8,  "status": "ativo"},
}

# LISTA DE TUPLAS: as conexões (arestas) da rede.
# Formato: (módulo A, módulo B, distância_m, perda_%, latência_ms)
# Por que lista? É o conjunto de arestas, percorrido em ordem para montar as
# outras representações; por que tupla em cada item? Uma conexão física é fixa.
CONEXOES_INICIAIS = [
    ("USINA", "ENERGIA", 120, 1.0, 4),          # cabo-tronco: usina -> baterias
    ("USINA", "PROCESSAMENTO", 200, 2.4, 7),    # linha secundária da usina
    ("ENERGIA", "CONTROLE", 80, 0.8, 2),
    ("ENERGIA", "OXIGENIO", 90, 1.0, 5),
    ("ENERGIA", "HABITACAO", 150, 1.2, 6),      # cabo novo, mais longo e de menor perda
    ("CONTROLE", "HABITACAO", 60, 0.7, 2),
    ("CONTROLE", "COMUNICACAO", 70, 0.9, 1),    # única ligação da torre
    ("CONTROLE", "LABORATORIO", 110, 1.5, 3),
    ("HABITACAO", "MEDICO", 40, 0.4, 2),        # único acesso ao centro médico
    ("OXIGENIO", "HABITACAO", 70, 0.9, 4),
    ("OXIGENIO", "AGRICULTURA", 100, 1.3, 6),
    ("AGRICULTURA", "PROCESSAMENTO", 130, 1.8, 8),
    ("LABORATORIO", "PROCESSAMENTO", 160, 2.0, 5),
]

# PROPOSTA DE EXPANSÃO (governança/ESG): cabos redundantes para eliminar os
# pontos únicos de falha que o SIGIC encontra na rede atual.
CONEXOES_PROPOSTAS = [
    ("MEDICO", "OXIGENIO", 110, 1.0, 4),        # 2º acesso ao centro médico
    ("COMUNICACAO", "LABORATORIO", 150, 1.6, 3), # 2º acesso à torre de comunicação
]


def criar_colonia():
    """Função: monta e devolve o estado inicial da colônia.

    Devolve um dicionário com cópias dos dados, para que cada simulação
    comece do zero sem alterar os dados originais acima.
    """
    modulos = {}
    for sigla in DADOS_INICIAIS:
        modulos[sigla] = dict(DADOS_INICIAIS[sigla])  # cópia de cada módulo
    return {
        "modulos": modulos,
        "conexoes": list(CONEXOES_INICIAIS),  # cópia da lista de arestas
        "bateria_kwh": CARGA_INICIAL_BATERIA_KWH,  # carga atual do Armazenamento
        "log": [],  # registro de decisões automáticas (governança)
    }


def validar_colonia(colonia):
    """Função: confere a coerência dos dados e devolve a lista de problemas.

    Lista vazia = dados válidos. Regras:
      - status e prioridade dentro dos valores permitidos;
      - consumo, geração e capacidade não negativos;
      - toda conexão liga dois módulos que existem e são diferentes;
      - nenhuma conexão repetida;
      - pesos POSITIVOS: o Dijkstra exige pesos não negativos (Cap 3, 3.2.3)
        e, na matriz de pesos, 0 significa "sem cabo"; logo, peso > 0.
    """
    problemas = []
    modulos = colonia["modulos"]
    for sigla in modulos:
        dados = modulos[sigla]
        if dados["status"] not in STATUS_VALIDOS:
            problemas.append(f"{sigla}: status inválido '{dados['status']}'")
        if dados["prioridade"] < PRIORIDADE_MINIMA or dados["prioridade"] > PRIORIDADE_MAXIMA:
            problemas.append(f"{sigla}: prioridade fora de 1 a 5")
        for campo in ("consumo_kw", "geracao_kw", "capacidade_kwh", "comunicacao"):
            if dados[campo] < 0:
                problemas.append(f"{sigla}: {campo} negativo")
    vistas = []
    for conexao in colonia["conexoes"]:
        a, b = conexao[0], conexao[1]
        if a not in modulos or b not in modulos:
            problemas.append(f"conexão {a}-{b}: módulo inexistente")
        if a == b:
            problemas.append(f"conexão {a}-{b}: liga o módulo a ele mesmo")
        par = (min(a, b), max(a, b))  # mesmo par, independente da ordem
        if par in vistas:
            problemas.append(f"conexão {a}-{b}: repetida")
        vistas.append(par)
        for criterio in CRITERIOS:
            if conexao[CRITERIOS[criterio]] <= 0:
                problemas.append(f"conexão {a}-{b}: {criterio} deve ser positivo")
    return problemas


def nome_do_modulo(sigla):
    """Função: devolve o nome completo a partir da sigla (busca na tupla fixa)."""
    for fixo in MODULOS_FIXOS:
        if fixo[0] == sigla:
            return fixo[1]
    return sigla


def lista_de_siglas():
    """Função: lista das siglas na ordem fixa dos vértices."""
    siglas = []
    for fixo in MODULOS_FIXOS:
        siglas.append(fixo[0])
    return siglas


def criar_indice():
    """Função: dicionário sigla -> posição do vértice na matriz.

    A matriz só entende números (linha e coluna); o índice traduz a sigla
    em posição sem precisar procurar na lista toda.
    """
    indice = {}
    posicao = 0
    for sigla in lista_de_siglas():
        indice[sigla] = posicao
        posicao = posicao + 1
    return indice


# =============================================================================
# 2. REPRESENTAÇÕES DO GRAFO
# =============================================================================
# O Cap 3 apresenta duas formas de guardar um grafo na memória:
#   - MATRIZ DE ADJACÊNCIA: tabela V x V. Responde "A liga em B?" em O(1),
#     mas listar vizinhos custa O(V) e o espaço é O(V²).
#   - LISTA DE ADJACÊNCIA: cada vértice guarda só os vizinhos reais.
#     Espaço O(V + E), ideal para BFS e DFS, que vivem de "visitar vizinhos".
# O SIGIC monta as duas a partir da mesma lista de arestas.


def matriz_adjacencia(colonia):
    """Função: matriz V x V com 1 onde há conexão e 0 onde não há.

    O grafo é não direcionado, então cada cabo marca as duas células
    [a][b] e [b][a]; por isso a matriz é simétrica (Cap 3, Código-fonte 1).
    """
    indice = criar_indice()
    total = len(MODULOS_FIXOS)
    matriz = []
    for _ in range(total):
        matriz.append([0] * total)  # linha começa sem conexões
    for conexao in colonia["conexoes"]:
        a = indice[conexao[0]]
        b = indice[conexao[1]]
        matriz[a][b] = 1
        matriz[b][a] = 1
    return matriz


def matriz_pesos(colonia, criterio):
    """Função: matriz V x V com o PESO da conexão no critério escolhido.

    Segue a convenção do Cap 3 (Código-fonte 7): 0 significa "sem aresta".
    É esta matriz que o Dijkstra usa.
    """
    posicao_peso = CRITERIOS[criterio]
    indice = criar_indice()
    total = len(MODULOS_FIXOS)
    matriz = []
    for _ in range(total):
        matriz.append([0] * total)
    for conexao in colonia["conexoes"]:
        a = indice[conexao[0]]
        b = indice[conexao[1]]
        matriz[a][b] = conexao[posicao_peso]
        matriz[b][a] = conexao[posicao_peso]
    return matriz


def lista_adjacencia(colonia):
    """Função: dicionário sigla -> lista de tuplas (vizinho, dist, perda, lat).

    Cada módulo guarda apenas os vizinhos que realmente existem
    (Cap 3, Código-fonte 2, aqui com dicionário e listas do Python).
    """
    adjacencia = {}
    for sigla in lista_de_siglas():
        adjacencia[sigla] = []
    for conexao in colonia["conexoes"]:
        a, b, distancia, perda, latencia = conexao
        adjacencia[a].append((b, distancia, perda, latencia))
        adjacencia[b].append((a, distancia, perda, latencia))
    return adjacencia


def grau(colonia, sigla):
    """Função: número de conexões de um módulo (grau do vértice)."""
    return len(lista_adjacencia(colonia)[sigla])


# -----------------------------------------------------------------------------
# Exibição (procedimentos: mostram na tela e não devolvem valor)
# -----------------------------------------------------------------------------

def mostrar_matriz(matriz, titulo):
    """Procedimento: imprime uma matriz V x V com as siglas nas bordas."""
    siglas = lista_de_siglas()
    print(f"\n{titulo}")
    cabecalho = " " * 14
    for sigla in siglas:
        cabecalho = cabecalho + sigla[:4].rjust(6)
    print(cabecalho)
    for i in range(len(siglas)):
        linha = siglas[i].ljust(14)
        for valor in matriz[i]:
            linha = linha + str(valor).rjust(6)
        print(linha)


def mostrar_lista_adjacencia(colonia):
    """Procedimento: imprime cada módulo com seus vizinhos e pesos."""
    adjacencia = lista_adjacencia(colonia)
    print("\nLISTA DE ADJACÊNCIA (vizinho: distância m | perda % | latência ms)")
    for sigla in lista_de_siglas():
        vizinhos = []
        for vizinho in adjacencia[sigla]:
            vizinhos.append(f"{vizinho[0]} ({vizinho[1]} m | {vizinho[2]} % | {vizinho[3]} ms)")
        print(f"  {sigla:<14} grau {len(vizinhos)}: " + ", ".join(vizinhos))


# =============================================================================
# 3. ALGORITMOS DE REDES (BFS, DFS e Dijkstra — Cap 3)
# =============================================================================

INFINITO = float("inf")  # "ainda sem caminho conhecido" (o INF do Cap 3)


def reconstruir_caminho(pai, origem, destino):
    """Função: monta o caminho origem -> destino voltando pelos pais.

    pai[v] = "de qual módulo eu vim quando cheguei em v" (parent[] do Cap 3).
    Começa no destino, sobe pelos pais até a origem e inverte a lista.
    Devolve [] se o destino não foi alcançado.
    """
    caminho = []
    atual = destino
    while atual is not None:
        caminho.append(atual)
        if atual == origem:
            break
        atual = pai[atual]
    if not caminho or caminho[-1] != origem:
        return []  # a subida não chegou na origem: não há caminho
    caminho.reverse()
    return caminho


def bfs(colonia, origem):
    """Função: Busca em Largura (BFS) a partir da origem.

    Explora a rede "por camadas": primeiro os vizinhos diretos (1 salto),
    depois os vizinhos dos vizinhos (2 saltos) e assim por diante.
    A FILA garante essa ordem: quem foi descoberto primeiro é processado
    primeiro (Cap 3, seção 2.1). A fila é uma lista com um índice de início,
    como no Código-fonte 3 (front/rear), para não apagar elementos.

    Devolve um dicionário com:
      ordem  -> módulos na ordem em que foram visitados
      saltos -> número de conexões da origem até cada módulo
      pai    -> de onde cada módulo foi descoberto (para refazer o caminho)
    """
    adjacencia = lista_adjacencia(colonia)
    saltos = {origem: 0}
    pai = {origem: None}
    fila = [origem]
    inicio = 0  # posição do próximo da fila (front)
    ordem = []
    while inicio < len(fila):
        atual = fila[inicio]
        inicio = inicio + 1
        ordem.append(atual)
        for vizinho in adjacencia[atual]:
            sigla = vizinho[0]
            if sigla not in saltos:  # ainda não visitado
                saltos[sigla] = saltos[atual] + 1
                pai[sigla] = atual
                fila.append(sigla)
    return {"ordem": ordem, "saltos": saltos, "pai": pai}


def caminho_menos_saltos(colonia, origem, destino):
    """Função: caminho com o MENOR NÚMERO DE CONEXÕES (BFS).

    Em grafo não ponderado, a BFS já dá o menor caminho em número de arestas
    (Cap 3, seção 3.1). Útil para mensagens: cada salto é um repasse.
    """
    resultado = bfs(colonia, origem)
    if destino not in resultado["pai"]:
        return []
    return reconstruir_caminho(resultado["pai"], origem, destino)


def dfs(colonia, origem, visitados=None):
    """Função RECURSIVA: Busca em Profundidade (DFS) a partir da origem.

    Avança o máximo possível por um caminho antes de voltar (backtracking),
    como explorar um labirinto entrando sempre na primeira porta livre.
    A lista 'visitados' impede voltar a um módulo já visto: sem ela, os
    ciclos da rede fariam a recursão girar para sempre (Cap 3, seção 2.2.1).

    Devolve a lista de módulos na ordem da visita.
    """
    if visitados is None:  # primeira chamada: começa a lista vazia
        visitados = []
    visitados.append(origem)
    for vizinho in lista_adjacencia(colonia)[origem]:
        if vizinho[0] not in visitados:
            dfs(colonia, vizinho[0], visitados)  # chamada recursiva
    return visitados


def componentes_conexas(colonia):
    """Função: separa a rede em grupos de módulos que se alcançam (DFS).

    Começa uma DFS em cada módulo ainda não visitado; tudo o que ela alcança
    é um grupo (componente). Rede saudável = 1 componente só.
    Se houver 2 ou mais, existe módulo isolado do resto (Cap 3, 2.2.2).
    """
    componentes = []
    ja_vistos = []
    for sigla in lista_de_siglas():
        if sigla in colonia["modulos"] and sigla not in ja_vistos:
            grupo = dfs(colonia, sigla)
            componentes.append(grupo)
            ja_vistos.extend(grupo)
    return componentes


def menor_distancia_nao_usada(dist, usados):
    """Função: índice do vértice ainda não finalizado com menor dist[].

    É o minDist() do Cap 3 (Código-fonte 7): varre todos os vértices.
    Devolve -1 quando não sobra nenhum alcançável.
    """
    melhor = INFINITO
    escolhido = -1
    for i in range(len(dist)):
        if not usados[i] and dist[i] < melhor:
            melhor = dist[i]
            escolhido = i
    return escolhido


def dijkstra(colonia, origem, criterio="distancia"):
    """Função: algoritmo de Dijkstra, versão didática O(V²) do Cap 3.

    Acha o caminho de MENOR CUSTO TOTAL da origem até todos os módulos,
    somando os pesos do critério escolhido (distância, perda ou latência).

    Funcionamento (Cap 3, seção 3.2):
      1. dist[origem] = 0 e todos os outros = infinito;
      2. escolhe o módulo não finalizado com menor dist[] e o finaliza;
      3. RELAXA as conexões dele: se passar por ele deixa o vizinho mais
         barato, atualiza dist[vizinho] e guarda pai[vizinho];
      4. repete até finalizar todos os alcançáveis.

    Devolve (dist, pai) como dicionários indexados pela sigla.
    """
    pesos = matriz_pesos(colonia, criterio)
    siglas = lista_de_siglas()
    indice = criar_indice()
    total = len(siglas)
    dist = [INFINITO] * total
    pai = [-1] * total
    usados = [False] * total
    dist[indice[origem]] = 0

    for _ in range(total):
        u = menor_distancia_nao_usada(dist, usados)
        if u == -1:
            break  # não há mais módulos alcançáveis
        usados[u] = True
        for v in range(total):  # relaxamento das conexões que saem de u
            if pesos[u][v] > 0 and not usados[v]:
                if dist[u] + pesos[u][v] < dist[v]:
                    dist[v] = dist[u] + pesos[u][v]
                    pai[v] = u

    # Converte as listas por índice em dicionários por sigla (mais legível).
    dist_por_sigla = {}
    pai_por_sigla = {}
    for i in range(total):
        dist_por_sigla[siglas[i]] = dist[i]
        pai_por_sigla[siglas[i]] = siglas[pai[i]] if pai[i] != -1 else None
    return dist_por_sigla, pai_por_sigla


def rota_otima(colonia, origem, destino, criterio="distancia"):
    """Função: melhor rota entre dois módulos pelo critério escolhido.

    Devolve um dicionário com o caminho, o custo total no critério e os
    custos da MESMA rota nos outros critérios (para comparar).
    Exemplo do enunciado: rota_otima(colonia, "ENERGIA", "MEDICO").
    """
    dist, pai = dijkstra(colonia, origem, criterio)
    caminho = reconstruir_caminho(pai, origem, destino) if dist[destino] != INFINITO else []
    return {
        "origem": origem,
        "destino": destino,
        "criterio": criterio,
        "caminho": caminho,
        "custo": dist[destino],
        "custos_da_rota": custo_do_caminho(colonia, caminho),
    }


def custo_do_caminho(colonia, caminho):
    """Função: soma distância, perda e latência ao longo de um caminho."""
    totais = {}
    for criterio in CRITERIOS:
        totais[criterio] = 0
    adjacencia = lista_adjacencia(colonia)
    for i in range(len(caminho) - 1):
        for vizinho in adjacencia[caminho[i]]:
            if vizinho[0] == caminho[i + 1]:
                totais["distancia"] = totais["distancia"] + vizinho[1]
                totais["perda"] = round(totais["perda"] + vizinho[2], 2)
                totais["latencia"] = totais["latencia"] + vizinho[3]
    return totais


def mostrar_rota(rota):
    """Procedimento: imprime uma rota de forma legível."""
    criterio = rota["criterio"]
    if not rota["caminho"]:
        print(f"\n  Sem caminho de {nome_do_modulo(rota['origem'])} até {nome_do_modulo(rota['destino'])}.")
        return
    nomes_da_rota = []
    for sigla in rota["caminho"]:
        nomes_da_rota.append(nome_do_modulo(sigla))
    custos = rota["custos_da_rota"]
    print(f"\n  Por {criterio.upper()} ({UNIDADES[criterio]}): " + " -> ".join(nomes_da_rota))
    print(f"    Custo no critério: {round(rota['custo'], 2)} {UNIDADES[criterio]}"
          f" | {len(rota['caminho']) - 1} conexões")
    print(f"    Esta rota tem: {custos['distancia']} m, {custos['perda']} % de perda, {custos['latencia']} ms")


# =============================================================================
# 4. ANÁLISE OPERACIONAL: PONTOS CRÍTICOS, FALHAS E EFICIÊNCIA
# =============================================================================

def copiar_colonia(colonia):
    """Função: cópia independente da colônia (para simular sem estragar a real)."""
    modulos = {}
    for sigla in colonia["modulos"]:
        modulos[sigla] = dict(colonia["modulos"][sigla])
    return {
        "modulos": modulos,
        "conexoes": list(colonia["conexoes"]),
        "bateria_kwh": colonia["bateria_kwh"],
        "log": list(colonia["log"]),
    }


def registrar_decisao(colonia, decisao, regra):
    """Procedimento: guarda no log uma decisão automática e a regra que a gerou.

    Governança: nenhuma decisão do sistema fica sem explicação (Cap 8, ESG).
    """
    colonia["log"].append((decisao, regra))


def remover_modulo(colonia, sigla):
    """Função: cópia da colônia SEM o módulo e sem os cabos ligados a ele."""
    copia = copiar_colonia(colonia)
    del copia["modulos"][sigla]
    restantes = []
    for conexao in copia["conexoes"]:
        if conexao[0] != sigla and conexao[1] != sigla:
            restantes.append(conexao)
    copia["conexoes"] = restantes
    return copia


def remover_conexao(colonia, a, b):
    """Função: cópia da colônia sem o cabo entre a e b (em qualquer ordem)."""
    copia = copiar_colonia(colonia)
    restantes = []
    for conexao in copia["conexoes"]:
        mesmo_cabo = (conexao[0] == a and conexao[1] == b) or (conexao[0] == b and conexao[1] == a)
        if not mesmo_cabo:
            restantes.append(conexao)
    copia["conexoes"] = restantes
    return copia


def colonia_operacional(colonia):
    """Função: rede que REALMENTE funciona agora.

    Módulo em manutenção sai da rede: não consome nem repassa energia/dados.
    Módulo em alerta continua na rede, mas é sinalizado.
    """
    operacional = copiar_colonia(colonia)
    for sigla in list(colonia["modulos"]):
        if colonia["modulos"][sigla]["status"] == "manutencao":
            operacional = remover_modulo(operacional, sigla)
    return operacional


def rede_esta_conectada(colonia):
    """Função: True se todos os módulos da colônia se alcançam (teste com BFS).

    Roda uma BFS a partir de qualquer módulo e compara quantos foram
    alcançados com o total de módulos presentes.
    """
    presentes = list(colonia["modulos"])
    if len(presentes) <= 1:
        return True
    alcancados = bfs(colonia, presentes[0])["ordem"]
    return len(alcancados) == len(presentes)


def modulos_criticos(colonia):
    """Função: módulos cuja queda PARTE a rede (pontos de articulação).

    Método (só BFS, Cap 3): tira o módulo da rede e testa se o resto
    continua conectado. Se não continuar, o módulo é crítico.
    Devolve lista de tuplas (módulo, grupos que ficariam isolados).
    """
    criticos = []
    for sigla in lista_de_siglas():
        if sigla not in colonia["modulos"]:
            continue
        sem_ele = remover_modulo(colonia, sigla)
        if not rede_esta_conectada(sem_ele):
            isolados = []
            for grupo in componentes_conexas(sem_ele):
                if FONTE_DISTRIBUICAO not in grupo:
                    isolados.append(grupo)
            criticos.append((sigla, isolados))
    return criticos


def conexoes_criticas(colonia):
    """Função: cabos cujo corte PARTE a rede (pontes do grafo).

    Mesmo método: tira um cabo de cada vez e testa a conectividade com BFS.
    Devolve lista de tuplas (módulo A, módulo B).
    """
    criticas = []
    for conexao in colonia["conexoes"]:
        sem_cabo = remover_conexao(colonia, conexao[0], conexao[1])
        if not rede_esta_conectada(sem_cabo):
            criticas.append((conexao[0], conexao[1]))
    return criticas


def eficiencia_de_entrega(colonia, destino):
    """Função: fração da energia que sai do Armazenamento e chega ao destino.

    Usa a rota de MENOR PERDA (Dijkstra com critério "perda"). A conta exata
    multiplica o que sobra em cada cabo: (1 - p1/100) x (1 - p2/100) x ...
    Devolve 0 se o destino não for alcançável.
    """
    if destino == FONTE_DISTRIBUICAO:
        return 1.0
    rota = rota_otima(colonia, FONTE_DISTRIBUICAO, destino, "perda")
    return eficiencia_do_caminho(colonia, rota["caminho"])


def eficiencia_do_caminho(colonia, caminho):
    """Função: fração de energia que sobra ao atravessar um caminho."""
    if not caminho:
        return 0.0
    adjacencia = lista_adjacencia(colonia)
    sobra = 1.0
    for i in range(len(caminho) - 1):
        for vizinho in adjacencia[caminho[i]]:
            if vizinho[0] == caminho[i + 1]:
                sobra = sobra * (1 - vizinho[2] / 100)
    return sobra


def relatorio_eficiencia(colonia, modo="otimizado"):
    """Função: perdas de distribuição da rede inteira.

    modo "otimizado": cada módulo recebe pela rota de MENOR PERDA (Dijkstra/perda).
    modo "distancia": cada módulo recebe pela rota de MENOR CABO (Dijkstra/distância),
                      o critério "intuitivo" que nem sempre desperdiça menos.
    Para entregar 'consumo' kW num módulo, o Armazenamento precisa enviar
    consumo / eficiência; a diferença é perda no caminho.
    """
    linhas = []
    total_consumo = 0
    total_enviado = 0
    for sigla in lista_de_siglas():
        if sigla not in colonia["modulos"] or sigla == FONTE_DISTRIBUICAO:
            continue
        consumo = colonia["modulos"][sigla]["consumo_kw"]
        if modo == "otimizado":
            eficiencia = eficiencia_de_entrega(colonia, sigla)
        else:
            caminho = rota_otima(colonia, FONTE_DISTRIBUICAO, sigla, "distancia")["caminho"]
            eficiencia = eficiencia_do_caminho(colonia, caminho)
        if eficiencia == 0:
            linhas.append((sigla, consumo, 0.0, None))  # sem rota: sem energia
            continue
        enviado = consumo / eficiencia
        total_consumo = total_consumo + consumo
        total_enviado = total_enviado + enviado
        linhas.append((sigla, consumo, eficiencia, enviado - consumo))
    perda_total = total_enviado - total_consumo
    return {
        "modo": modo,
        "linhas": linhas,
        "consumo_kw": total_consumo,
        "enviado_kw": total_enviado,
        "perda_kw": perda_total,
        "eficiencia_global": total_consumo / total_enviado if total_enviado else 0.0,
    }


def simular_manutencao(colonia, sigla):
    """Função: o que acontece se o módulo entrar em manutenção.

    Compara a rede antes e depois: quem perde energia, quais rotas mudam
    e quanto a perda total aumenta. Não altera a colônia original.
    """
    antes = colonia_operacional(colonia)
    simulada = copiar_colonia(colonia)
    simulada["modulos"][sigla]["status"] = "manutencao"
    depois = colonia_operacional(simulada)
    sem_energia = []
    rotas_alteradas = []
    for destino in lista_de_siglas():
        if destino not in depois["modulos"] or destino == FONTE_DISTRIBUICAO:
            continue
        rota_antes = rota_otima(antes, FONTE_DISTRIBUICAO, destino, "perda")
        rota_depois = rota_otima(depois, FONTE_DISTRIBUICAO, destino, "perda")
        if not rota_depois["caminho"]:
            sem_energia.append(destino)
        elif rota_depois["caminho"] != rota_antes["caminho"]:
            rotas_alteradas.append((destino, rota_antes["caminho"], rota_depois["caminho"]))
    return {
        "modulo": sigla,
        "sem_energia": sem_energia,
        "rotas_alteradas": rotas_alteradas,
        "perda_antes_kw": relatorio_eficiencia(antes)["perda_kw"],
        "perda_depois_kw": relatorio_eficiencia(depois)["perda_kw"],
    }


def balanco_energetico(colonia, fator_geracao=1.0):
    """Função: geração × demanda da base (já contando as perdas nos cabos).

    fator_geracao simula o clima: 1.0 = sol normal; 0.3 = tempestade de poeira.
    Se a demanda passa da geração, a bateria cobre o déficit; a autonomia
    diz por quantas horas ela aguenta (carga / déficit).
    """
    operacional = colonia_operacional(colonia)
    geracao = 0
    for sigla in operacional["modulos"]:
        geracao = geracao + operacional["modulos"][sigla]["geracao_kw"] * fator_geracao
    eficiencia = relatorio_eficiencia(operacional)
    demanda = eficiencia["enviado_kw"] + operacional["modulos"].get(FONTE_DISTRIBUICAO, {}).get("consumo_kw", 0)
    saldo = geracao - demanda
    autonomia = INFINITO if saldo >= 0 else colonia["bateria_kwh"] / (-saldo)
    return {"geracao_kw": geracao, "demanda_kw": demanda, "saldo_kw": saldo, "autonomia_h": autonomia}


def plano_de_racionamento(colonia, fator_geracao, horas_necessarias):
    """Função: decide quais módulos desligar para a bateria aguentar o período.

    Regras de governança (explicáveis e registradas no log):
      1. Módulo VITAL (prioridade 5) nunca é desligado pelo sistema.
      2. Desliga primeiro a menor prioridade; empate -> o que consome mais.
      3. Para assim que a autonomia cobre as horas necessárias.
      4. Se só sobrarem vitais e ainda faltar energia -> ALERTA CRÍTICO
         para decisão humana (o sistema não decide sobre vida).
    Devolve a colônia simulada, os desligados e a situação final.
    """
    simulada = copiar_colonia(colonia)
    desligados = []
    for prioridade in range(PRIORIDADE_MINIMA, PRIORIDADE_VITAL):  # 1, 2, 3, 4
        if balanco_energetico(simulada, fator_geracao)["autonomia_h"] >= horas_necessarias:
            break
        candidatos = []
        for sigla in lista_de_siglas():
            dados = simulada["modulos"][sigla]
            if dados["prioridade"] == prioridade and dados["status"] != "manutencao" and dados["geracao_kw"] == 0:
                candidatos.append(sigla)
        # quem consome mais sai primeiro (ordenação simples por seleção)
        while candidatos:
            maior = candidatos[0]
            for sigla in candidatos:
                if simulada["modulos"][sigla]["consumo_kw"] > simulada["modulos"][maior]["consumo_kw"]:
                    maior = sigla
            candidatos.remove(maior)
            if balanco_energetico(simulada, fator_geracao)["autonomia_h"] >= horas_necessarias:
                break
            simulada["modulos"][maior]["status"] = "manutencao"
            desligados.append(maior)
            registrar_decisao(simulada, f"Desligar {nome_do_modulo(maior)} (prioridade {prioridade})",
                              "Regra 2: menor prioridade primeiro; empate -> maior consumo")
    final = balanco_energetico(simulada, fator_geracao)
    critico = final["autonomia_h"] < horas_necessarias
    if critico:
        registrar_decisao(simulada, "ALERTA CRÍTICO: só restam módulos vitais e a energia não basta",
                          "Regra 4: decisão sobre suporte à vida é humana")
    return {"colonia": simulada, "desligados": desligados, "balanco": final, "critico": critico}


def simular_expansao(colonia, novas_conexoes=None):
    """Função: compara a rede atual com a rede depois da expansão proposta.

    Expansão organizada (ESG): em vez de só aumentar a geração, adicionar
    cabos onde a rede é frágil. Mede o efeito em pontos críticos, perdas,
    custo da obra (metros de cabo) e na divisão de energia até o Médico.
    """
    if novas_conexoes is None:
        novas_conexoes = CONEXOES_PROPOSTAS
    expandida = copiar_colonia(colonia)
    metros = 0
    for conexao in novas_conexoes:
        expandida["conexoes"].append(conexao)
        metros = metros + conexao[CRITERIOS["distancia"]]
    antes = colonia_operacional(colonia)
    depois = colonia_operacional(expandida)
    return {
        "novas_conexoes": novas_conexoes,
        "metros_de_cabo": metros,
        "criticos_antes": modulos_criticos(antes),
        "criticos_depois": modulos_criticos(depois),
        "pontes_antes": conexoes_criticas(antes),
        "pontes_depois": conexoes_criticas(depois),
        "perda_antes_kw": relatorio_eficiencia(antes)["perda_kw"],
        "perda_depois_kw": relatorio_eficiencia(depois)["perda_kw"],
        "colonia_expandida": expandida,
    }


# =============================================================================
# 5. MODELAGEM MATEMÁTICA E OTIMIZAÇÃO (Cap 4 + Cap 7)
# =============================================================================
# FENÔMENO: perda de energia por efeito Joule ao dividir o envio entre 2 rotas.
#
# Num cabo, a potência perdida é  P_perda = R · I²  e  I = P / V.
# Logo a perda cresce com o QUADRADO da potência enviada:  P_perda = k · P²,
# com k = R / V² (coeficiente de perda da rota, em 1/kW).
#
# Calibração: a "perda %" de cada cabo foi medida com a carga de referência
# CARGA_REFERENCIA_KW. Então  k = (perda% / 100) / CARGA_REFERENCIA_KW.
# Numa rota com vários cabos em série, os k se somam (resistências em série).
#
# Se uma fração x da potência P vai pela rota 1 e (1 - x) pela rota 2:
#     L(x) = k1·(x·P)² + k2·((1 - x)·P)²          (0 <= x <= 1)
# Derivada:          L'(x)  = 2·P²·(k1·x - k2·(1 - x))
# Ponto crítico:     L'(x) = 0  ->  x* = k2 / (k1 + k2)
# Segunda derivada:  L''(x) = 2·P²·(k1 + k2) > 0  -> x* é MÍNIMO (curva convexa)
# Perda mínima:      L(x*) = P² · k1·k2 / (k1 + k2)

CARGA_REFERENCIA_KW = 25    # carga em que a "perda %" dos cabos foi medida
PASSO_DERIVADA = 1e-6       # h da derivada numérica central (Cap 4)
# η do gradiente descendente. Numa parábola, o método só converge se
# η < 2 / L''. Nesta rede o maior L'' é 4,7 (rota do Processamento), então
# η precisa ser < 0,43; com η = 0,5 ele "pula" o mínimo e não converge,
# exatamente o risco de passo grande que o Cap 4 descreve.
TAXA_APRENDIZAGEM = 0.2
MAX_ITERACOES = 1000
TOLERANCIA = 1e-9           # para quando o passo fica menor que isto


def rotas_alternativas(colonia, origem, destino):
    """Função: duas rotas SEM CABO EM COMUM entre origem e destino.

    Rota 1 = menor perda (Dijkstra). Depois os cabos da rota 1 são retirados
    e o Dijkstra roda de novo: o resultado é a Rota 2, independente da 1.
    Se a Rota 2 não existir, o destino depende de um único caminho
    (é exatamente o ponto crítico encontrado no M3).
    """
    rota1 = rota_otima(colonia, origem, destino, "perda")["caminho"]
    sem_rota1 = copiar_colonia(colonia)
    for i in range(len(rota1) - 1):
        sem_rota1 = remover_conexao(sem_rota1, rota1[i], rota1[i + 1])
    rota2 = rota_otima(sem_rota1, origem, destino, "perda")["caminho"]
    return rota1, rota2


def coeficiente_perda(colonia, caminho):
    """Função: k da rota = soma de (perda% / 100) / carga de referência."""
    perda_percentual = custo_do_caminho(colonia, caminho)["perda"]
    return (perda_percentual / 100) / CARGA_REFERENCIA_KW


def perda_dividida(x, potencia, k1, k2):
    """Função matemática L(x): perda total (kW) mandando a fração x pela rota 1."""
    return k1 * (x * potencia) ** 2 + k2 * ((1 - x) * potencia) ** 2


def derivada_numerica(funcao, x, h=PASSO_DERIVADA):
    """Função: derivada pela diferença central  (f(x+h) - f(x-h)) / 2h  (Cap 4)."""
    return (funcao(x + h) - funcao(x - h)) / (2 * h)


def segunda_derivada_numerica(funcao, x, h=1e-4):
    """Função: segunda derivada  (f(x+h) - 2f(x) + f(x-h)) / h²  (concavidade)."""
    return (funcao(x + h) - 2 * funcao(x) + funcao(x - h)) / (h * h)


def gradiente_descendente(funcao, x_inicial, taxa=TAXA_APRENDIZAGEM):
    """Função: acha o mínimo de 'funcao' em [0, 1] dando passos "ladeira abaixo".

    Regra do Cap 4:  x(t+1) = x(t) - η · f'(x(t)).
    A fração não pode sair de 0 a 100 %, então x é mantido em [0, 1].
    Devolve o x final e o histórico (iteração, x, f(x)) para mostrar a descida.
    """
    x = x_inicial
    historico = [(0, x, funcao(x))]
    for iteracao in range(1, MAX_ITERACOES + 1):
        novo_x = x - taxa * derivada_numerica(funcao, x)
        novo_x = min(1.0, max(0.0, novo_x))  # limita ao intervalo físico
        passo = abs(novo_x - x)
        x = novo_x
        historico.append((iteracao, x, funcao(x)))
        if passo < TOLERANCIA:
            break
    return x, historico


def otimizar_divisao(colonia, origem, destino, potencia):
    """Função: modelo completo de divisão de energia entre duas rotas.

    Calcula pela fórmula (analítico) e confere por métodos numéricos
    (derivada numérica, 2ª derivada e gradiente descendente). Compara com
    o envio tradicional, que usa só a rota 1.
    """
    rota1, rota2 = rotas_alternativas(colonia, origem, destino)
    if not rota1 or not rota2:
        return {"possivel": False, "rota1": rota1, "rota2": rota2}
    k1 = coeficiente_perda(colonia, rota1)
    k2 = coeficiente_perda(colonia, rota2)

    def perda(x):  # L(x) com a potência e as rotas deste caso
        return perda_dividida(x, potencia, k1, k2)

    x_analitico = k2 / (k1 + k2)
    x_numerico, historico = gradiente_descendente(perda, 1.0)  # parte de "tudo pela rota 1"
    perda_so_rota1 = perda(1.0)
    perda_otima = perda(x_analitico)
    return {
        "possivel": True,
        "potencia_kw": potencia,
        "rota1": rota1, "rota2": rota2, "k1": k1, "k2": k2,
        "x_analitico": x_analitico,
        "x_gradiente": x_numerico,
        "iteracoes": historico,
        "derivada_no_otimo": derivada_numerica(perda, x_analitico),
        "segunda_derivada": segunda_derivada_numerica(perda, x_analitico),
        "segunda_derivada_formula": 2 * potencia ** 2 * (k1 + k2),
        "perda_so_rota1_kw": perda_so_rota1,
        "perda_so_rota2_kw": perda(0.0),
        "perda_otima_kw": perda_otima,
        "economia_percentual": 100 * (perda_so_rota1 - perda_otima) / perda_so_rota1,
    }


def perda_marginal(resultado):
    """Função: quanto a perda ótima aumenta por kW a mais enviado.

    L*(P) = k_eq · P², com k_eq = k1·k2/(k1+k2), logo dL*/dP = 2·k_eq·P.
    Cresce junto com P: dobrar a carga QUADRUPLICA a perda. Por isso a
    expansão da colônia precisa de novas rotas, não só de mais geração.
    """
    k_eq = resultado["k1"] * resultado["k2"] / (resultado["k1"] + resultado["k2"])
    return 2 * k_eq * resultado["potencia_kw"]


# =============================================================================
# 6. TELAS DE EXIBIÇÃO (procedimentos: só mostram, não calculam)
# =============================================================================
# Separar cálculo (seções 3 a 5) de exibição (seção 6) deixa cada função com
# uma única tarefa: as funções de cálculo são testadas; as telas só imprimem.

LINHA = "=" * 72
PASTA_AUXILIAR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "arquivos_auxiliares")
ARQUIVO_LOG = os.path.join(PASTA_AUXILIAR, "log_decisoes.txt")


def titulo(texto):
    """Procedimento: cabeçalho padrão das telas."""
    print("\n" + LINHA)
    print(f"  {texto}")
    print(LINHA)


def nomes(caminho):
    """Função: transforma uma lista de siglas em 'Nome -> Nome -> ...'."""
    lista = []
    for sigla in caminho:
        lista.append(nome_do_modulo(sigla))
    return " -> ".join(lista)


def tela_visao_geral(colonia):
    """Procedimento: tabela com todos os módulos e o resumo da rede."""
    titulo("REDE DA COLÔNIA AURORA SIGER — VISÃO GERAL")
    print(f"  {'Nº':<3}{'Módulo':<27}{'Consumo':>8}{'Prior.':>7}{'Armaz.':>8}{'Com/h':>7}  Status")
    numero = 1
    for sigla in lista_de_siglas():
        d = colonia["modulos"][sigla]
        print(f"  {numero:<3}{nome_do_modulo(sigla):<27}{d['consumo_kw']:>6} kW{d['prioridade']:>5}"
              f"{d['capacidade_kwh']:>5} kWh{d['comunicacao']:>5}  {d['status']}")
        numero = numero + 1
    print(f"\n  {len(colonia['modulos'])} módulos (vértices) e {len(colonia['conexoes'])} cabos (arestas)."
          f" Bateria: {colonia['bateria_kwh']} kWh.")
    print("  Prioridade: 5 = vital (suporte à vida) ... 1 = adiável. Com/h = trocas de dados por hora.")


def tela_rede(colonia):
    """Procedimento: as três representações do grafo."""
    tela_visao_geral(colonia)
    mostrar_matriz(matriz_adjacencia(colonia), "MATRIZ DE ADJACÊNCIA (1 = existe cabo; simétrica)")
    mostrar_matriz(matriz_pesos(colonia, "distancia"), "MATRIZ DE PESOS — DISTÂNCIA em metros (0 = sem cabo)")
    mostrar_lista_adjacencia(colonia)


def tela_modulo(colonia, sigla):
    """Procedimento: ficha completa de um módulo."""
    d = colonia["modulos"][sigla]
    fixo = MODULOS_FIXOS[criar_indice()[sigla]]
    titulo(f"MÓDULO: {fixo[1]} ({fixo[0]})")
    print(f"  Tipo: {fixo[2]}")
    print(f"  Consumo: {d['consumo_kw']} kW | Geração: {d['geracao_kw']} kW | Armazenamento: {d['capacidade_kwh']} kWh")
    print(f"  Prioridade: {d['prioridade']} {'(VITAL)' if d['prioridade'] == PRIORIDADE_VITAL else ''}")
    print(f"  Comunicação: {d['comunicacao']} trocas/h | Status: {d['status']}")
    print(f"  Conexões (grau {grau(colonia, sigla)}):")
    for vizinho in lista_adjacencia(colonia)[sigla]:
        print(f"    - {nome_do_modulo(vizinho[0])}: {vizinho[1]} m, {vizinho[2]} % de perda, {vizinho[3]} ms")
    operacional = colonia_operacional(colonia)
    if sigla != FONTE_DISTRIBUICAO and sigla in operacional["modulos"]:
        rota = rota_otima(operacional, FONTE_DISTRIBUICAO, sigla, "perda")
        if rota["caminho"]:
            print(f"  Energia chega por: {nomes(rota['caminho'])}"
                  f" (eficiência {eficiencia_de_entrega(operacional, sigla) * 100:.2f} %)")
    for critico in modulos_criticos(colonia):
        if critico[0] == sigla:
            print(f"  ATENÇÃO: módulo CRÍTICO. Se ele parar, isola: {nomes(critico[1][0])}")


def tela_rota(colonia, origem, destino):
    """Procedimento: rota ótima nos três critérios, lado a lado."""
    titulo(f"ROTAS ÓTIMAS (DIJKSTRA): {nome_do_modulo(origem)} -> {nome_do_modulo(destino)}")
    operacional = colonia_operacional(colonia)
    if origem not in operacional["modulos"] or destino not in operacional["modulos"]:
        print("  Origem ou destino está em manutenção: fora da rede no momento.")
        return
    for criterio in CRITERIOS:
        mostrar_rota(rota_otima(operacional, origem, destino, criterio))
    print("\n  Leitura: cada critério otimiza uma coisa. Energia segue a rota de menor PERDA;")
    print("  dados seguem a de menor LATÊNCIA; obras e manutenção olham a DISTÂNCIA.")


def tela_exploracao(colonia, origem):
    """Procedimento: BFS por camadas, DFS e componentes."""
    operacional = colonia_operacional(colonia)
    titulo(f"EXPLORAÇÃO DA REDE A PARTIR DE: {nome_do_modulo(origem)}")
    resultado = bfs(operacional, origem)
    print("  BFS (busca em largura) — módulos por número de conexões de distância:")
    camada = 0
    while True:
        nesta = []
        for sigla in resultado["ordem"]:
            if resultado["saltos"][sigla] == camada:
                nesta.append(nome_do_modulo(sigla))
        if not nesta:
            break
        print(f"    {camada} salto(s): {', '.join(nesta)}")
        camada = camada + 1
    print("\n  DFS (busca em profundidade) — ordem de visita:")
    print("    " + nomes(dfs(operacional, origem)))
    componentes = componentes_conexas(operacional)
    print(f"\n  Componentes conexas: {len(componentes)}"
          f" ({'rede inteira conectada' if len(componentes) == 1 else 'há módulos ISOLADOS'})")
    if len(componentes) > 1:
        for grupo in componentes:
            print("    - " + ", ".join(nome_do_modulo(s) for s in grupo))


def tela_criticos(colonia):
    """Procedimento: módulos e cabos críticos com a recomendação."""
    titulo("CONEXÕES CRÍTICAS (remover e testar com BFS)")
    operacional = colonia_operacional(colonia)
    criticos = modulos_criticos(operacional)
    pontes = conexoes_criticas(operacional)
    if not criticos and not pontes:
        print("  Nenhum ponto único de falha: a rede tem redundância completa.")
        return
    print("  Módulos cuja parada parte a rede:")
    for sigla, isolados in criticos:
        grupos = []
        for grupo in isolados:
            grupos.append(", ".join(nome_do_modulo(s) for s in grupo))
        print(f"    - {nome_do_modulo(sigla)}: isola {' | '.join(grupos)}")
    print("  Cabos cujo corte parte a rede:")
    for a, b in pontes:
        print(f"    - {nome_do_modulo(a)} — {nome_do_modulo(b)}")
    print("\n  Recomendação: instalar um cabo redundante para cada ponta isolada,")
    print("  começando pelos módulos vitais (ver opção de expansão na documentação).")


def tela_eficiencia(colonia):
    """Procedimento: perdas da distribuição, otimizada × por menor cabo."""
    operacional = colonia_operacional(colonia)
    otimizado = relatorio_eficiencia(operacional, "otimizado")
    por_distancia = relatorio_eficiencia(operacional, "distancia")
    titulo("EFICIÊNCIA DA DISTRIBUIÇÃO DE ENERGIA (a partir do Armazenamento)")
    print(f"  {'Módulo':<27}{'Consumo':>9}{'Eficiência':>12}{'Perda':>11}")
    for sigla, consumo, eficiencia, perda in otimizado["linhas"]:
        if perda is None:
            print(f"  {nome_do_modulo(sigla):<27}{consumo:>6} kW{'SEM ROTA':>12}")
        else:
            print(f"  {nome_do_modulo(sigla):<27}{consumo:>6} kW{eficiencia * 100:>10.2f} %{perda:>8.3f} kW")
    economia = por_distancia["perda_kw"] - otimizado["perda_kw"]
    print(f"\n  Rota de menor PERDA (SIGIC):  perda total {otimizado['perda_kw']:.3f} kW,"
          f" eficiência {otimizado['eficiencia_global'] * 100:.2f} %")
    print(f"  Rota de menor CABO:           perda total {por_distancia['perda_kw']:.3f} kW,"
          f" eficiência {por_distancia['eficiencia_global'] * 100:.2f} %")
    print(f"  Economia do roteamento otimizado: {economia:.3f} kW"
          f" ({economia * 24:.2f} kWh por dia)")
    balanco = balanco_energetico(colonia)
    print(f"\n  Balanço: geração {balanco['geracao_kw']:.1f} kW × demanda {balanco['demanda_kw']:.1f} kW"
          f" -> saldo {balanco['saldo_kw']:+.1f} kW")
    if balanco["saldo_kw"] < 0:
        print(f"  A bateria ({colonia['bateria_kwh']} kWh) cobre o déficit por {balanco['autonomia_h']:.1f} h.")


def tela_manutencao(colonia, sigla):
    """Procedimento: impacto de colocar um módulo em manutenção."""
    resultado = simular_manutencao(colonia, sigla)
    titulo(f"SIMULAÇÃO: {nome_do_modulo(sigla)} EM MANUTENÇÃO")
    if resultado["sem_energia"]:
        print("  FICAM SEM ENERGIA: " + ", ".join(nome_do_modulo(s) for s in resultado["sem_energia"]))
        for afetado in resultado["sem_energia"]:
            if colonia["modulos"][afetado]["prioridade"] == PRIORIDADE_VITAL:
                print(f"  BLOQUEIO DE GOVERNANÇA: {nome_do_modulo(afetado)} é vital. Antes desta manutenção,")
                print("  instalar cabo provisório (regra: nenhuma manutenção deixa módulo vital sem energia).")
    else:
        print("  Nenhum módulo fica sem energia: a rede tem caminho alternativo.")
    for destino, antes, depois in resultado["rotas_alteradas"]:
        print(f"  Rota desviada para {nome_do_modulo(destino)}:")
        print(f"    antes:  {nomes(antes)}")
        print(f"    depois: {nomes(depois)}")
    print(f"  Perda na distribuição: {resultado['perda_antes_kw']:.3f} kW -> {resultado['perda_depois_kw']:.3f} kW")


def tela_racionamento(colonia, fator, horas):
    """Procedimento: plano de racionamento para um evento climático."""
    plano = plano_de_racionamento(colonia, fator, horas)
    antes = balanco_energetico(colonia, fator)
    titulo(f"SIMULAÇÃO: GERAÇÃO A {fator * 100:.0f} % POR {horas} h")
    autonomia_antes = "ilimitada" if antes["autonomia_h"] == INFINITO else f"{antes['autonomia_h']:.1f} h"
    print(f"  Sem ação: geração {antes['geracao_kw']:.1f} kW, demanda {antes['demanda_kw']:.1f} kW,"
          f" autonomia {autonomia_antes}")
    if not plano["desligados"]:
        print("  Nenhum desligamento necessário: a bateria cobre o período.")
    for decisao, regra in plano["colonia"]["log"][len(colonia["log"]):]:
        print(f"  -> {decisao}  [{regra}]")
    final = plano["balanco"]
    autonomia = "ilimitada (sobra energia)" if final["autonomia_h"] == INFINITO else f"{final['autonomia_h']:.1f} h"
    print(f"  Depois: demanda {final['demanda_kw']:.1f} kW, saldo {final['saldo_kw']:+.1f} kW, autonomia {autonomia}")
    if plano["critico"]:
        print("  SITUAÇÃO CRÍTICA: só restam módulos vitais. Decisão humana necessária")
        print("  (ex.: reduzir consumo dentro dos módulos vitais ou acionar reserva de emergência).")
    return plano


def tela_modelo(resultado, destino):
    """Procedimento: modelo matemático com fórmula, derivadas e gradiente."""
    titulo(f"MODELO: DIVISÃO ÓTIMA DE ENERGIA ATÉ {nome_do_modulo(destino).upper()}")
    if not resultado["possivel"]:
        print("  Não existe segunda rota independente: o destino depende de um único caminho")
        print(f"  ({nomes(resultado['rota1'])}). Ponto crítico: ver a opção de conexões críticas.")
        return
    p = resultado["potencia_kw"]
    print(f"  Rota 1: {nomes(resultado['rota1'])}  (k1 = {resultado['k1']:.6f} /kW)")
    print(f"  Rota 2: {nomes(resultado['rota2'])}  (k2 = {resultado['k2']:.6f} /kW)")
    print(f"\n  L(x) = k1·(x·P)² + k2·((1-x)·P)²   com P = {p} kW e x = fração pela rota 1")
    print("  L'(x) = 2·P²·(k1·x - k2·(1-x)) = 0   ->   x* = k2 / (k1 + k2)")
    print(f"\n  x* pela fórmula:              {resultado['x_analitico'] * 100:.2f} % pela rota 1")
    print(f"  x* pelo gradiente descendente: {resultado['x_gradiente'] * 100:.2f} %"
          f" ({len(resultado['iteracoes']) - 1} iterações, η = {TAXA_APRENDIZAGEM})")
    print(f"  L'(x*) numérica = {resultado['derivada_no_otimo']:.2e} (zero: ponto crítico)")
    print(f"  L''(x*) = {resultado['segunda_derivada']:.4f} > 0 -> MÍNIMO (curva convexa)")
    print("\n  Primeiros passos do gradiente (x(t+1) = x(t) - η·L'(x(t))):")
    for iteracao, x, perda in resultado["iteracoes"][:6]:
        print(f"    t = {iteracao:<3} x = {x:.4f}   L(x) = {perda:.4f} kW")
    print(f"\n  Tudo pela rota 1: {resultado['perda_so_rota1_kw']:.4f} kW perdidos")
    print(f"  Tudo pela rota 2: {resultado['perda_so_rota2_kw']:.4f} kW perdidos")
    print(f"  Divisão ótima:    {resultado['perda_otima_kw']:.4f} kW perdidos"
          f"  -> economia de {resultado['economia_percentual']:.1f} %")
    print(f"  Perda marginal: cada kW a mais custa {perda_marginal(resultado):.4f} kW de perda"
          " (dobrar a carga quadruplica a perda).")


def tela_expansao(colonia):
    """Procedimento: efeito da expansão proposta (cabos redundantes)."""
    resultado = simular_expansao(colonia)
    titulo("EXPANSÃO ORGANIZADA: CABOS REDUNDANTES (proposta ESG)")
    for a, b, distancia, perda, latencia in resultado["novas_conexoes"]:
        print(f"  + {nome_do_modulo(a)} — {nome_do_modulo(b)}: {distancia} m, {perda} %, {latencia} ms")
    print(f"  Obra total: {resultado['metros_de_cabo']} m de cabo.")
    print(f"\n  Módulos críticos: {len(resultado['criticos_antes'])} -> {len(resultado['criticos_depois'])}")
    print(f"  Cabos críticos:   {len(resultado['pontes_antes'])} -> {len(resultado['pontes_depois'])}")
    print(f"  Perda na distribuição: {resultado['perda_antes_kw']:.3f} kW -> {resultado['perda_depois_kw']:.3f} kW"
          " (as rotas de menor perda continuam as mesmas)")
    medico = otimizar_divisao(resultado["colonia_expandida"], FONTE_DISTRIBUICAO, "MEDICO",
                              colonia["modulos"]["MEDICO"]["consumo_kw"])
    if medico["possivel"]:
        print(f"\n  Suporte Médico passa a ter 2 rotas independentes:")
        print(f"    {nomes(medico['rota1'])}")
        print(f"    {nomes(medico['rota2'])}")
        print(f"  Dividindo a energia, a perda até o Médico cai {medico['economia_percentual']:.1f} %"
              f" ({medico['perda_so_rota1_kw']:.4f} -> {medico['perda_otima_kw']:.4f} kW).")
    if not resultado["criticos_depois"] and not resultado["pontes_depois"]:
        print("\n  Ganho principal: resiliência. Nenhuma falha isolada deixa um módulo sem energia.")
    else:
        print("\n  Ainda restam pontos críticos (módulos em manutenção mudam a rede).")
        print("  Veja a opção 6 para a lista atual.")


def tela_log(colonia):
    """Procedimento: decisões automáticas registradas (governança)."""
    titulo("LOG DE DECISÕES (governança)")
    if not colonia["log"]:
        print("  Nenhuma decisão registrada nesta sessão.")
        return
    numero = 1
    for decisao, regra in colonia["log"]:
        print(f"  {numero}. {decisao}  [{regra}]")
        numero = numero + 1


def salvar_log(colonia):
    """Função: grava o log em arquivos_auxiliares/log_decisoes.txt; devolve o caminho."""
    if not os.path.isdir(PASTA_AUXILIAR):
        os.makedirs(PASTA_AUXILIAR)
    arquivo = open(ARQUIVO_LOG, "w", encoding="utf-8")
    arquivo.write("SIGIC — log de decisões automáticas (decisão | regra aplicada)\n")
    for decisao, regra in colonia["log"]:
        arquivo.write(f"{decisao} | {regra}\n")
    arquivo.close()
    return ARQUIVO_LOG


# =============================================================================
# 7. MENU DO TERMINAL
# =============================================================================

def ler_inteiro(mensagem, minimo, maximo):
    """Função: lê um número inteiro e repete até ele estar entre minimo e maximo."""
    while True:
        texto = input(mensagem).strip()
        if texto.lstrip("-").isdigit() and minimo <= int(texto) <= maximo:
            return int(texto)
        print(f"  Valor inválido. Digite um número de {minimo} a {maximo}.")


def ler_decimal(mensagem, minimo, maximo):
    """Função: lê um número decimal (aceita vírgula) entre minimo e maximo."""
    while True:
        texto = input(mensagem).strip().replace(",", ".")
        partes = texto.split(".")
        if len(partes) <= 2 and all(parte.isdigit() for parte in partes if parte) and texto not in ("", "."):
            valor = float(texto)
            if minimo <= valor <= maximo:
                return valor
        print(f"  Valor inválido. Digite um número de {minimo} a {maximo}.")


def escolher_modulo(mensagem):
    """Função: mostra a lista numerada de módulos e devolve a sigla escolhida."""
    siglas = lista_de_siglas()
    print()
    for i in range(len(siglas)):
        print(f"    {i + 1:>2}. {nome_do_modulo(siglas[i])}")
    return siglas[ler_inteiro(mensagem, 1, len(siglas)) - 1]


def confirmar(mensagem):
    """Função: pergunta sim/não; devolve True só para 's'."""
    return input(mensagem).strip().lower() == "s"


OPCOES_MENU = (
    ("1", "Visualizar a rede (módulos, matrizes e lista de adjacência)"),
    ("2", "Consultar um módulo"),
    ("3", "Rota ótima entre módulos (Dijkstra)"),
    ("4", "Enviar energia ao Suporte Médico (exemplo do enunciado)"),
    ("5", "Explorar a rede (BFS, DFS e componentes)"),
    ("6", "Conexões críticas"),
    ("7", "Eficiência da distribuição e balanço de energia"),
    ("8", "Simular manutenção de um módulo"),
    ("9", "Simular tempestade de poeira (racionamento por prioridade)"),
    ("10", "Modelo matemático: divisão ótima de energia"),
    ("11", "Alterar o status de um módulo"),
    ("12", "Ver e salvar o log de decisões"),
    ("13", "Simular expansão com cabos redundantes (ESG)"),
    ("0", "Sair"),
)


def mostrar_menu():
    """Procedimento: imprime o menu principal."""
    titulo("SIGIC — Sistema Inteligente de Gerenciamento da Infraestrutura da Colônia")
    for codigo, descricao in OPCOES_MENU:
        print(f"  {codigo:>2}. {descricao}")


def executar_opcao(colonia, opcao):
    """Procedimento: executa a opção escolhida no menu."""
    if opcao == 1:
        tela_rede(colonia)
    elif opcao == 2:
        tela_modulo(colonia, escolher_modulo("  Qual módulo? "))
    elif opcao == 3:
        origem = escolher_modulo("  Origem: ")
        destino = escolher_modulo("  Destino: ")
        tela_rota(colonia, origem, destino)
    elif opcao == 4:
        tela_rota(colonia, FONTE_DISTRIBUICAO, "MEDICO")
    elif opcao == 5:
        tela_exploracao(colonia, escolher_modulo("  Começar por qual módulo? "))
    elif opcao == 6:
        tela_criticos(colonia)
    elif opcao == 7:
        tela_eficiencia(colonia)
    elif opcao == 8:
        tela_manutencao(colonia, escolher_modulo("  Qual módulo entra em manutenção? "))
    elif opcao == 9:
        percentual = ler_decimal("  Geração durante a tempestade (% do normal, 0 a 100): ", 0, 100)
        horas = ler_inteiro("  Duração (horas, 1 a 240): ", 1, 240)
        plano = tela_racionamento(colonia, percentual / 100, horas)
        if plano["desligados"] and confirmar("  Aplicar este plano na colônia? (s/n): "):
            for sigla in plano["desligados"]:
                colonia["modulos"][sigla]["status"] = "manutencao"
            colonia["log"] = plano["colonia"]["log"]
            registrar_decisao(colonia, "Plano de racionamento aplicado", "Confirmado pelo operador humano")
            print("  Plano aplicado. Módulos desligados ficam com status 'manutencao'.")
    elif opcao == 10:
        destino = escolher_modulo("  Destino da energia: ")
        if destino == FONTE_DISTRIBUICAO:
            print("  O destino precisa ser diferente do Armazenamento de Energia.")
            return
        potencia = ler_decimal("  Potência a enviar (kW, 1 a 200): ", 1, 200)
        tela_modelo(otimizar_divisao(colonia, FONTE_DISTRIBUICAO, destino, potencia), destino)
    elif opcao == 11:
        sigla = escolher_modulo("  Qual módulo? ")
        for i in range(len(STATUS_VALIDOS)):
            print(f"    {i + 1}. {STATUS_VALIDOS[i]}")
        novo = STATUS_VALIDOS[ler_inteiro("  Novo status: ", 1, len(STATUS_VALIDOS)) - 1]
        colonia["modulos"][sigla]["status"] = novo
        registrar_decisao(colonia, f"{nome_do_modulo(sigla)} -> {novo}", "Alteração manual do operador")
        print(f"  {nome_do_modulo(sigla)} agora está '{novo}'.")
    elif opcao == 12:
        tela_log(colonia)
        if colonia["log"] and confirmar("  Salvar em arquivos_auxiliares/log_decisoes.txt? (s/n): "):
            print(f"  Log salvo em: {salvar_log(colonia)}")
    elif opcao == 13:
        tela_expansao(colonia)


def main():
    """Procedimento principal: valida os dados e roda o menu até o usuário sair."""
    colonia = criar_colonia()
    problemas = validar_colonia(colonia)
    if problemas:
        print("Dados da colônia inválidos:")
        for problema in problemas:
            print("  - " + problema)
        return
    while True:
        mostrar_menu()
        opcao = ler_inteiro("\n  Escolha uma opção: ", 0, len(OPCOES_MENU) - 1)
        if opcao == 0:
            print("\n  SIGIC encerrado. A colônia segue monitorada.")
            break
        executar_opcao(colonia, opcao)
        input("\n  [Enter] para voltar ao menu...")


if __name__ == "__main__":
    main()
