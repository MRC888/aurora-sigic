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
"""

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
        print(f"\nSem caminho de {nome_do_modulo(rota['origem'])} até {nome_do_modulo(rota['destino'])}.")
        return
    nomes = []
    for sigla in rota["caminho"]:
        nomes.append(nome_do_modulo(sigla))
    custos = rota["custos_da_rota"]
    print(f"\nROTA ÓTIMA por {criterio} ({UNIDADES[criterio]}): " + " -> ".join(nomes))
    print(f"  Custo no critério: {round(rota['custo'], 2)} {UNIDADES[criterio]}"
          f" | {len(rota['caminho']) - 1} conexões")
    print(f"  Esta rota tem: {custos['distancia']} m, {custos['perda']} % de perda, {custos['latencia']} ms")


if __name__ == "__main__":
    # Demonstração provisória do M1 e M2 (o menu completo entra no M5).
    colonia = criar_colonia()
    mostrar_matriz(matriz_adjacencia(colonia), "MATRIZ DE ADJACÊNCIA (1 = conectado)")
    mostrar_matriz(matriz_pesos(colonia, "distancia"), "MATRIZ DE DISTÂNCIAS (m; 0 = sem cabo)")
    mostrar_lista_adjacencia(colonia)
    print("\nBFS a partir do Centro de Controle:", bfs(colonia, "CONTROLE")["ordem"])
    print("DFS a partir do Centro de Controle:", dfs(colonia, "CONTROLE"))
    print("Componentes conexas:", len(componentes_conexas(colonia)))
    for criterio in CRITERIOS:
        mostrar_rota(rota_otima(colonia, "ENERGIA", "MEDICO", criterio))
