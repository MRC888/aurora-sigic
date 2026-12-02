"""
Testes automáticos do SIGIC (unittest, biblioteca padrão do Python).
Para rodar (na pasta do projeto):  python3 -m unittest discover testes -v
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # raiz do projeto
import codigo_fonte as sigic  # noqa: E402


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


class TestAnaliseOperacional(unittest.TestCase):
    """M3: pontos críticos, falhas, eficiência e racionamento."""

    def setUp(self):
        self.colonia = sigic.criar_colonia()

    def test_modulos_criticos(self):
        criticos = sigic.modulos_criticos(self.colonia)
        self.assertEqual(criticos, [("CONTROLE", [["COMUNICACAO"]]), ("HABITACAO", [["MEDICO"]])])

    def test_conexoes_criticas(self):
        self.assertEqual(sigic.conexoes_criticas(self.colonia),
                         [("CONTROLE", "COMUNICACAO"), ("HABITACAO", "MEDICO")])

    def test_cabo_redundante_elimina_a_ponte_do_medico(self):
        self.colonia["conexoes"].append(("MEDICO", "OXIGENIO", 60, 0.6, 3))
        self.assertNotIn(("HABITACAO", "MEDICO"), sigic.conexoes_criticas(self.colonia))

    def test_copias_nao_alteram_a_colonia(self):
        sigic.remover_modulo(self.colonia, "CONTROLE")
        sigic.simular_manutencao(self.colonia, "HABITACAO")
        sigic.plano_de_racionamento(self.colonia, 0.3, 24)
        self.assertEqual(len(self.colonia["modulos"]), 10)
        self.assertEqual(len(self.colonia["conexoes"]), 13)
        self.assertEqual(self.colonia["modulos"]["HABITACAO"]["status"], "ativo")
        self.assertEqual(self.colonia["log"], [])

    def test_manutencao_tira_o_modulo_da_rede(self):
        self.colonia["modulos"]["LABORATORIO"]["status"] = "manutencao"
        operacional = sigic.colonia_operacional(self.colonia)
        self.assertNotIn("LABORATORIO", operacional["modulos"])
        self.assertTrue(sigic.rede_esta_conectada(operacional))

    def test_manutencao_da_habitacao_deixa_o_medico_sem_energia(self):
        resultado = sigic.simular_manutencao(self.colonia, "HABITACAO")
        self.assertEqual(resultado["sem_energia"], ["MEDICO"])

    def test_manutencao_do_oxigenio_desvia_a_agricultura(self):
        resultado = sigic.simular_manutencao(self.colonia, "OXIGENIO")
        self.assertEqual(resultado["sem_energia"], [])
        self.assertEqual(resultado["rotas_alteradas"][0][2],
                         ["ENERGIA", "USINA", "PROCESSAMENTO", "AGRICULTURA"])
        self.assertGreater(resultado["perda_depois_kw"], resultado["perda_antes_kw"])

    def test_eficiencia_do_medico_e_produto_das_sobras(self):
        esperado = (1 - 0.012) * (1 - 0.004)  # Energia -> Habitação -> Médico
        self.assertAlmostEqual(sigic.eficiencia_de_entrega(self.colonia, "MEDICO"), esperado)

    def test_rota_de_menor_perda_desperdica_menos_que_a_de_menor_cabo(self):
        otimizado = sigic.relatorio_eficiencia(self.colonia, "otimizado")
        por_distancia = sigic.relatorio_eficiencia(self.colonia, "distancia")
        self.assertLess(otimizado["perda_kw"], por_distancia["perda_kw"])
        self.assertEqual(otimizado["consumo_kw"], 159)  # 163 kW menos os 4 kW do próprio Armazenamento

    def test_balanco_normal_tem_deficit_coberto_pela_bateria(self):
        balanco = sigic.balanco_energetico(self.colonia)
        self.assertLess(balanco["saldo_kw"], 0)
        self.assertAlmostEqual(balanco["autonomia_h"], 420 / -balanco["saldo_kw"])

    def test_racionamento_nunca_desliga_vital(self):
        for fator in (1.0, 0.5, 0.3, 0.0):
            plano = sigic.plano_de_racionamento(self.colonia, fator, 48)
            for sigla in plano["desligados"]:
                self.assertLess(self.colonia["modulos"][sigla]["prioridade"], sigic.PRIORIDADE_VITAL)

    def test_racionamento_comeca_pela_menor_prioridade_e_maior_consumo(self):
        plano = sigic.plano_de_racionamento(self.colonia, 0.5, 12)
        self.assertEqual(plano["desligados"], ["PROCESSAMENTO", "LABORATORIO", "AGRICULTURA"])
        self.assertFalse(plano["critico"])

    def test_racionamento_sem_saida_gera_alerta_critico_no_log(self):
        plano = sigic.plano_de_racionamento(self.colonia, 0.3, 24)
        self.assertTrue(plano["critico"])
        self.assertIn("ALERTA CRÍTICO", plano["colonia"]["log"][-1][0])

    def test_dia_normal_basta_desligar_o_processamento(self):
        plano = sigic.plano_de_racionamento(self.colonia, 1.0, 48)
        self.assertEqual(plano["desligados"], ["PROCESSAMENTO"])
        self.assertGreater(plano["balanco"]["saldo_kw"], 0)


class TestExpansao(unittest.TestCase):
    """Proposta de expansão: cabos redundantes eliminam os pontos críticos."""

    def setUp(self):
        self.colonia = sigic.criar_colonia()
        self.resultado = sigic.simular_expansao(self.colonia)

    def test_expansao_elimina_todos_os_pontos_criticos(self):
        self.assertEqual(len(self.resultado["criticos_antes"]), 2)
        self.assertEqual(self.resultado["criticos_depois"], [])
        self.assertEqual(self.resultado["pontes_depois"], [])

    def test_expansao_custa_260_metros(self):
        self.assertEqual(self.resultado["metros_de_cabo"], 260)

    def test_expansao_e_valida_e_nao_altera_a_original(self):
        self.assertEqual(sigic.validar_colonia(self.resultado["colonia_expandida"]), [])
        self.assertEqual(len(self.colonia["conexoes"]), 13)

    def test_medico_ganha_rota_alternativa(self):
        medico = sigic.otimizar_divisao(self.resultado["colonia_expandida"], "ENERGIA", "MEDICO", 12)
        self.assertTrue(medico["possivel"])
        self.assertEqual(medico["rota2"], ["ENERGIA", "OXIGENIO", "MEDICO"])


class TestModeloMatematico(unittest.TestCase):
    """M4: perda dividida entre duas rotas, derivadas e gradiente descendente."""

    def setUp(self):
        self.colonia = sigic.criar_colonia()
        self.habitacao = sigic.otimizar_divisao(self.colonia, "ENERGIA", "HABITACAO", 25)

    def test_rotas_alternativas_nao_tem_cabo_em_comum(self):
        rota1, rota2 = sigic.rotas_alternativas(self.colonia, "ENERGIA", "HABITACAO")
        self.assertEqual(rota1, ["ENERGIA", "HABITACAO"])
        self.assertEqual(rota2, ["ENERGIA", "CONTROLE", "HABITACAO"])

    def test_medico_nao_tem_rota_alternativa(self):
        resultado = sigic.otimizar_divisao(self.colonia, "ENERGIA", "MEDICO", 12)
        self.assertFalse(resultado["possivel"])

    def test_coeficientes_conferidos_a_mao(self):
        self.assertAlmostEqual(self.habitacao["k1"], 0.012 / 25)            # 1,2 %
        self.assertAlmostEqual(self.habitacao["k2"], (0.008 + 0.007) / 25)  # 0,8 % + 0,7 %

    def test_ponto_critico_pela_formula(self):
        self.assertAlmostEqual(self.habitacao["x_analitico"], 0.015 / 0.027)  # 5/9 = 0,5556

    def test_derivada_zera_no_otimo(self):
        self.assertAlmostEqual(self.habitacao["derivada_no_otimo"], 0, places=6)

    def test_segunda_derivada_positiva_confirma_minimo(self):
        self.assertGreater(self.habitacao["segunda_derivada"], 0)
        self.assertAlmostEqual(self.habitacao["segunda_derivada"],
                               self.habitacao["segunda_derivada_formula"], places=2)

    def test_perdas_conferidas_a_mao(self):
        self.assertAlmostEqual(self.habitacao["perda_so_rota1_kw"], 0.3)     # k1 * 25²
        self.assertAlmostEqual(self.habitacao["perda_so_rota2_kw"], 0.375)   # k2 * 25²
        self.assertAlmostEqual(self.habitacao["perda_otima_kw"], 1 / 6)      # 25² k1 k2/(k1+k2)
        self.assertAlmostEqual(self.habitacao["economia_percentual"], 400 / 9)  # 44,4 %

    def test_otimo_e_menor_que_qualquer_outra_divisao(self):
        otima = self.habitacao["perda_otima_kw"]
        k1, k2 = self.habitacao["k1"], self.habitacao["k2"]
        for passo in range(0, 101):
            self.assertGreaterEqual(sigic.perda_dividida(passo / 100, 25, k1, k2) + 1e-12, otima)

    def test_gradiente_chega_no_mesmo_ponto_em_todas_as_rotas(self):
        for destino, potencia in (("HABITACAO", 25), ("OXIGENIO", 22), ("CONTROLE", 18),
                                  ("AGRICULTURA", 20), ("LABORATORIO", 16), ("PROCESSAMENTO", 28)):
            r = sigic.otimizar_divisao(self.colonia, "ENERGIA", destino, potencia)
            self.assertAlmostEqual(r["x_gradiente"], r["x_analitico"], places=5, msg=destino)

    def test_gradiente_desce_a_cada_passo(self):
        perdas = [linha[2] for linha in self.habitacao["iteracoes"]]
        for i in range(1, len(perdas)):
            self.assertLessEqual(perdas[i], perdas[i - 1] + 1e-15)

    def test_passo_grande_demais_nao_converge(self):
        # Cap 4: η grande "pula" o mínimo. Processamento: L'' = 4,7, limite η < 0,43.
        r = sigic.otimizar_divisao(self.colonia, "ENERGIA", "PROCESSAMENTO", 28)
        k1, k2 = r["k1"], r["k2"]
        x, _ = sigic.gradiente_descendente(lambda x: sigic.perda_dividida(x, 28, k1, k2), 1.0, taxa=0.5)
        self.assertGreater(abs(x - r["x_analitico"]), 0.1)

    def test_dobrar_a_carga_quadruplica_a_perda(self):
        dobro = sigic.otimizar_divisao(self.colonia, "ENERGIA", "HABITACAO", 50)
        self.assertAlmostEqual(dobro["perda_otima_kw"], 4 * self.habitacao["perda_otima_kw"])
        self.assertAlmostEqual(dobro["x_analitico"], self.habitacao["x_analitico"])  # x* não depende de P

    def test_perda_marginal(self):
        k_eq = (0.012 / 25) * (0.015 / 25) / (0.027 / 25)
        self.assertAlmostEqual(sigic.perda_marginal(self.habitacao), 2 * k_eq * 25)


if __name__ == "__main__":
    unittest.main()
