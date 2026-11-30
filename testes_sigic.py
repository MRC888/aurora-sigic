"""
Testes automáticos do SIGIC (unittest, biblioteca padrão do Python).
Para rodar:  python3 -m unittest testes_sigic -v
"""
import unittest

import codigo_fonte as sigic


class TestDadosDaColonia(unittest.TestCase):
    """M1: dados dos módulos e das conexões."""

    def setUp(self):
        self.colonia = sigic.criar_colonia()

    def test_dados_iniciais_sao_validos(self):
        self.assertEqual(sigic.validar_colonia(self.colonia), [])

    def test_tem_os_8_modulos_do_enunciado(self):
        exigidos = ["HABITACAO", "CONTROLE", "ENERGIA", "AGRICULTURA",
                    "LABORATORIO", "COMUNICACAO", "MEDICO", "OXIGENIO"]
        for sigla in exigidos:
            self.assertIn(sigla, self.colonia["modulos"])

    def test_cada_modulo_tem_os_campos_do_enunciado(self):
        campos = ["consumo_kw", "prioridade", "capacidade_kwh", "comunicacao", "status"]
        for sigla in self.colonia["modulos"]:
            for campo in campos:
                self.assertIn(campo, self.colonia["modulos"][sigla])

    def test_tupla_fixa_e_dicionario_tem_os_mesmos_modulos(self):
        self.assertEqual(sorted(sigic.lista_de_siglas()), sorted(self.colonia["modulos"]))

    def test_criar_colonia_devolve_copia(self):
        self.colonia["modulos"]["MEDICO"]["status"] = "manutencao"
        nova = sigic.criar_colonia()
        self.assertEqual(nova["modulos"]["MEDICO"]["status"], "ativo")

    def test_validacao_pega_peso_negativo(self):
        self.colonia["conexoes"].append(("MEDICO", "LABORATORIO", -5, 1.0, 2))
        problemas = sigic.validar_colonia(self.colonia)
        self.assertTrue(any("distancia deve ser positivo" in p for p in problemas))

    def test_validacao_pega_conexao_repetida_e_laco(self):
        self.colonia["conexoes"].append(("ENERGIA", "USINA", 120, 1.0, 4))
        self.colonia["conexoes"].append(("MEDICO", "MEDICO", 1, 0.1, 1))
        problemas = sigic.validar_colonia(self.colonia)
        self.assertTrue(any("repetida" in p for p in problemas))
        self.assertTrue(any("ele mesmo" in p for p in problemas))

    def test_validacao_pega_status_e_prioridade_invalidos(self):
        self.colonia["modulos"]["AGRICULTURA"]["status"] = "quebrado"
        self.colonia["modulos"]["AGRICULTURA"]["prioridade"] = 9
        problemas = sigic.validar_colonia(self.colonia)
        self.assertEqual(len(problemas), 2)


class TestRepresentacoes(unittest.TestCase):
    """M1: matriz e lista de adjacência batem com a lista de arestas."""

    def setUp(self):
        self.colonia = sigic.criar_colonia()
        self.total = len(sigic.MODULOS_FIXOS)

    def test_matriz_e_quadrada(self):
        matriz = sigic.matriz_adjacencia(self.colonia)
        self.assertEqual(len(matriz), self.total)
        for linha in matriz:
            self.assertEqual(len(linha), self.total)

    def test_matriz_e_simetrica_e_sem_lacos(self):
        matriz = sigic.matriz_adjacencia(self.colonia)
        for i in range(self.total):
            self.assertEqual(matriz[i][i], 0)
            for j in range(self.total):
                self.assertEqual(matriz[i][j], matriz[j][i])

    def test_matriz_tem_2_uns_por_aresta(self):
        matriz = sigic.matriz_adjacencia(self.colonia)
        soma = 0
        for linha in matriz:
            soma = soma + sum(linha)
        self.assertEqual(soma, 2 * len(self.colonia["conexoes"]))

    def test_matriz_de_pesos_guarda_o_peso_certo(self):
        indice = sigic.criar_indice()
        dist = sigic.matriz_pesos(self.colonia, "distancia")
        perda = sigic.matriz_pesos(self.colonia, "perda")
        lat = sigic.matriz_pesos(self.colonia, "latencia")
        e, m, h = indice["ENERGIA"], indice["MEDICO"], indice["HABITACAO"]
        self.assertEqual(dist[e][h], 150)
        self.assertEqual(perda[h][e], 1.2)
        self.assertEqual(lat[m][h], 2)
        self.assertEqual(dist[e][m], 0)  # sem cabo direto

    def test_lista_bate_com_a_matriz(self):
        matriz = sigic.matriz_adjacencia(self.colonia)
        lista = sigic.lista_adjacencia(self.colonia)
        indice = sigic.criar_indice()
        for sigla in lista:
            vizinhos_lista = sorted(v[0] for v in lista[sigla])
            vizinhos_matriz = sorted(s for s in indice if matriz[indice[sigla]][indice[s]] == 1)
            self.assertEqual(vizinhos_lista, vizinhos_matriz)

    def test_soma_dos_graus_e_o_dobro_das_arestas(self):
        soma = 0
        for sigla in sigic.lista_de_siglas():
            soma = soma + sigic.grau(self.colonia, sigla)
        self.assertEqual(soma, 2 * len(self.colonia["conexoes"]))

    def test_graus_conhecidos(self):
        self.assertEqual(sigic.grau(self.colonia, "MEDICO"), 1)
        self.assertEqual(sigic.grau(self.colonia, "COMUNICACAO"), 1)
        self.assertEqual(sigic.grau(self.colonia, "CONTROLE"), 4)


def menor_custo_forca_bruta(colonia, origem, destino, criterio):
    """Referência independente: testa TODOS os caminhos simples (sem repetir
    módulo) e devolve o menor custo. Lento, mas impossível de errar a lógica."""
    adj = sigic.lista_adjacencia(colonia)
    posicao = sigic.CRITERIOS[criterio] - 1  # na lista de adjacência o vizinho ocupa a posição 0
    melhor = [sigic.INFINITO]

    def explorar(atual, custo, visitados):
        if atual == destino:
            melhor[0] = min(melhor[0], custo)
            return
        for vizinho in adj[atual]:
            if vizinho[0] not in visitados:
                explorar(vizinho[0], custo + vizinho[posicao], visitados + [vizinho[0]])

    explorar(origem, 0, [origem])
    return melhor[0]


class TestBuscas(unittest.TestCase):
    """M2: BFS, DFS e componentes."""

    def setUp(self):
        self.colonia = sigic.criar_colonia()

    def test_bfs_visita_todos(self):
        ordem = sigic.bfs(self.colonia, "ENERGIA")["ordem"]
        self.assertEqual(sorted(ordem), sorted(sigic.lista_de_siglas()))

    def test_bfs_saltos_conferidos_a_mao(self):
        saltos = sigic.bfs(self.colonia, "ENERGIA")["saltos"]
        self.assertEqual(saltos["ENERGIA"], 0)
        self.assertEqual(saltos["HABITACAO"], 1)   # cabo direto
        self.assertEqual(saltos["MEDICO"], 2)      # Energia -> Habitação -> Médico
        self.assertEqual(saltos["COMUNICACAO"], 2) # Energia -> Controle -> Comunicação
        self.assertEqual(saltos["LABORATORIO"], 2)

    def test_bfs_visita_por_camadas(self):
        resultado = sigic.bfs(self.colonia, "CONTROLE")
        saltos = [resultado["saltos"][s] for s in resultado["ordem"]]
        self.assertEqual(saltos, sorted(saltos))  # nunca volta para uma camada menor

    def test_caminho_menos_saltos(self):
        caminho = sigic.caminho_menos_saltos(self.colonia, "ENERGIA", "MEDICO")
        self.assertEqual(caminho, ["ENERGIA", "HABITACAO", "MEDICO"])

    def test_dfs_visita_todos_sem_repetir(self):
        ordem = sigic.dfs(self.colonia, "MEDICO")
        self.assertEqual(len(ordem), len(set(ordem)))
        self.assertEqual(sorted(ordem), sorted(sigic.lista_de_siglas()))

    def test_dfs_vai_em_profundidade(self):
        # Do Médico, a DFS precisa passar pela Habitação logo em seguida (único cabo).
        self.assertEqual(sigic.dfs(self.colonia, "MEDICO")[:2], ["MEDICO", "HABITACAO"])

    def test_rede_inicial_tem_uma_componente(self):
        self.assertEqual(len(sigic.componentes_conexas(self.colonia)), 1)

    def test_cortar_o_cabo_do_medico_isola_o_medico(self):
        self.colonia["conexoes"] = [c for c in self.colonia["conexoes"]
                                    if not (c[0] == "HABITACAO" and c[1] == "MEDICO")]
        componentes = sigic.componentes_conexas(self.colonia)
        self.assertEqual(len(componentes), 2)
        self.assertIn(["MEDICO"], componentes)


class TestDijkstra(unittest.TestCase):
    """M2: Dijkstra conferido à mão e contra a força bruta."""

    def setUp(self):
        self.colonia = sigic.criar_colonia()

    def test_energia_medico_por_distancia(self):
        rota = sigic.rota_otima(self.colonia, "ENERGIA", "MEDICO", "distancia")
        self.assertEqual(rota["caminho"], ["ENERGIA", "CONTROLE", "HABITACAO", "MEDICO"])
        self.assertEqual(rota["custo"], 180)  # 80 + 60 + 40

    def test_energia_medico_por_perda_escolhe_outra_rota(self):
        rota = sigic.rota_otima(self.colonia, "ENERGIA", "MEDICO", "perda")
        self.assertEqual(rota["caminho"], ["ENERGIA", "HABITACAO", "MEDICO"])
        self.assertAlmostEqual(rota["custo"], 1.6)  # 1.2 + 0.4 (a outra daria 1.9)

    def test_energia_medico_por_latencia(self):
        rota = sigic.rota_otima(self.colonia, "ENERGIA", "MEDICO", "latencia")
        self.assertEqual(rota["custo"], 6)  # 2 + 2 + 2

    def test_custos_da_rota_somam_os_tres_pesos(self):
        rota = sigic.rota_otima(self.colonia, "ENERGIA", "MEDICO", "perda")
        self.assertEqual(rota["custos_da_rota"], {"distancia": 190, "perda": 1.6, "latencia": 8})

    def test_origem_igual_ao_destino(self):
        rota = sigic.rota_otima(self.colonia, "MEDICO", "MEDICO")
        self.assertEqual(rota["caminho"], ["MEDICO"])
        self.assertEqual(rota["custo"], 0)

    def test_destino_inalcancavel(self):
        self.colonia["conexoes"] = [c for c in self.colonia["conexoes"] if "COMUNICACAO" not in c]
        rota = sigic.rota_otima(self.colonia, "ENERGIA", "COMUNICACAO")
        self.assertEqual(rota["caminho"], [])
        self.assertEqual(rota["custo"], sigic.INFINITO)

    def test_dijkstra_igual_forca_bruta_em_todos_os_pares(self):
        siglas = sigic.lista_de_siglas()
        for criterio in sigic.CRITERIOS:
            for origem in siglas:
                dist, _ = sigic.dijkstra(self.colonia, origem, criterio)
                for destino in siglas:
                    esperado = menor_custo_forca_bruta(self.colonia, origem, destino, criterio)
                    self.assertAlmostEqual(dist[destino], esperado,
                                           msg=f"{criterio} {origem}->{destino}")

    def test_caminho_reconstruido_tem_o_custo_informado(self):
        for destino in sigic.lista_de_siglas():
            rota = sigic.rota_otima(self.colonia, "USINA", destino, "latencia")
            self.assertEqual(rota["custos_da_rota"]["latencia"], rota["custo"])


if __name__ == "__main__":
    unittest.main()
