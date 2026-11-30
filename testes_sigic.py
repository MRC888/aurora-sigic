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
        self.assertTrue(any("distancia negativo" in p for p in problemas))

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


if __name__ == "__main__":
    unittest.main()
