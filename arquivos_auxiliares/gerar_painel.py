"""
Gera o PAINEL INTERATIVO do SIGIC (arquivos_auxiliares/painel_sigic.html).

Bônus visual do trabalho: o sistema principal continua sendo o menu do
terminal (codigo_fonte.py). Este script IMPORTA o sistema, roda os algoritmos
em Python (Dijkstra, BFS, DFS, pontos críticos, simulações e modelo
matemático) para todos os cenários do painel e grava os resultados dentro de
um único arquivo HTML. O JavaScript do painel só DESENHA o que o Python
calculou: nenhum número é digitado à mão e nenhum algoritmo é duplicado.

Para rodar (na pasta do projeto):  python3 arquivos_auxiliares/gerar_painel.py
Depois, abra arquivos_auxiliares/painel_sigic.html no navegador (funciona
sem internet e sem instalar nada).
"""
import json
import os
import sys

PASTA = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(PASTA)
sys.path.insert(0, RAIZ)
import codigo_fonte as sigic  # noqa: E402
from gerar_diagrama import POSICOES  # noqa: E402  (mesmo desenho do rede_colonia.pdf)

SAIDA = os.path.join(PASTA, "painel_sigic.html")
MODELO_HTML = os.path.join(PASTA, "painel_base.html")

# Cenários de tempestade pré-calculados (o painel escolhe entre eles).
PERCENTUAIS_GERACAO = list(range(0, 101, 10))   # 0 %, 10 %, ..., 100 %
DURACOES_HORAS = [6, 12, 24, 48, 72]
PONTOS_CURVA = 50                               # amostras da curva L(x)


def limpar(valor):
    """Converte para JSON: tupla -> lista, infinito -> None (sem limite)."""
    if isinstance(valor, float) and valor == sigic.INFINITO:
        return None
    if isinstance(valor, (list, tuple)):
        return [limpar(v) for v in valor]
    if isinstance(valor, dict):
        return {str(k): limpar(v) for k, v in valor.items()}
    return valor


def analise_da_rede(rede):
    """Pontos críticos e o efeito de remover cada módulo ou cabo (BFS/DFS)."""
    remocao_modulo = {}
    for sigla in sigic.lista_de_siglas():
        remocao_modulo[sigla] = sigic.componentes_conexas(sigic.remover_modulo(rede, sigla))
    remocao_cabo = {}
    for a, b, *_ in rede["conexoes"]:
        remocao_cabo[f"{a}|{b}"] = sigic.componentes_conexas(sigic.remover_conexao(rede, a, b))
    eficiencia = sigic.relatorio_eficiencia(rede)
    return {
        "criticos": [{"modulo": m, "isolados": g} for m, g in sigic.modulos_criticos(rede)],
        "pontes": sigic.conexoes_criticas(rede),
        "remocao_modulo": remocao_modulo,
        "remocao_cabo": remocao_cabo,
        "perda_kw": eficiencia["perda_kw"],
    }


def relatorio(rede, modo):
    r = sigic.relatorio_eficiencia(rede, modo)
    linhas = [{"sigla": s, "consumo": c, "eficiencia": e, "perda": p} for s, c, e, p in r["linhas"]]
    return {"linhas": linhas, "consumo_kw": r["consumo_kw"], "enviado_kw": r["enviado_kw"],
            "perda_kw": r["perda_kw"], "eficiencia_global": r["eficiencia_global"]}


def modelos_da_rede(rede, colonia):
    """Modelo de divisão ótima (seção 5 do código) para cada destino."""
    resultado = {}
    for sigla in sigic.lista_de_siglas():
        if sigla == sigic.FONTE_DISTRIBUICAO:
            continue
        potencia = colonia["modulos"][sigla]["consumo_kw"]
        r = sigic.otimizar_divisao(rede, sigic.FONTE_DISTRIBUICAO, sigla, potencia)
        if not r["possivel"]:
            resultado[sigla] = {"possivel": False, "rota1": r["rota1"], "potencia_kw": potencia}
            continue
        curva = []
        for i in range(PONTOS_CURVA + 1):
            x = i / PONTOS_CURVA
            curva.append([x, sigic.perda_dividida(x, potencia, r["k1"], r["k2"])])
        resultado[sigla] = {
            "possivel": True, "potencia_kw": potencia,
            "rota1": r["rota1"], "rota2": r["rota2"], "k1": r["k1"], "k2": r["k2"],
            "x_analitico": r["x_analitico"], "x_gradiente": r["x_gradiente"],
            "iteracoes": [[t, x, perda] for t, x, perda in r["iteracoes"]],
            "derivada_no_otimo": r["derivada_no_otimo"],
            "segunda_derivada": r["segunda_derivada_formula"],
            "perda_so_rota1_kw": r["perda_so_rota1_kw"], "perda_so_rota2_kw": r["perda_so_rota2_kw"],
            "perda_otima_kw": r["perda_otima_kw"], "economia_percentual": r["economia_percentual"],
            "perda_marginal": sigic.perda_marginal(r),
            "curva": curva,
        }
    return resultado


def montar_dados():
    colonia = sigic.criar_colonia()
    siglas = sigic.lista_de_siglas()
    expansao = sigic.simular_expansao(colonia)
    expandida = expansao["colonia_expandida"]

    modulos = []
    for sigla, nome, tipo in sigic.MODULOS_FIXOS:
        dados = dict(colonia["modulos"][sigla])
        dados.update({"sigla": sigla, "nome": nome, "tipo": tipo, "grau": sigic.grau(colonia, sigla),
                      "x": POSICOES[sigla][0], "y": POSICOES[sigla][1]})
        modulos.append(dados)

    # Dijkstra: todas as rotas (10 origens x 10 destinos x 3 critérios).
    rotas = {}
    for origem in siglas:
        for destino in siglas:
            for criterio in sigic.CRITERIOS:
                r = sigic.rota_otima(colonia, origem, destino, criterio)
                rotas[f"{origem}|{destino}|{criterio}"] = {
                    "caminho": r["caminho"], "custo": round(r["custo"], 2), "custos": r["custos_da_rota"]}

    # BFS (camadas e árvore de pais) e DFS (ordem recursiva) a partir de cada módulo.
    exploracao = {}
    for sigla in siglas:
        b = sigic.bfs(colonia, sigla)
        exploracao[sigla] = {"bfs_ordem": b["ordem"], "saltos": b["saltos"], "pai": b["pai"],
                             "dfs_ordem": sigic.dfs(colonia, sigla)}

    # Manutenção de cada módulo.
    manutencao = {}
    for sigla in siglas:
        r = sigic.simular_manutencao(colonia, sigla)
        manutencao[sigla] = {"sem_energia": r["sem_energia"],
                             "rotas_alteradas": [[d, a, b] for d, a, b in r["rotas_alteradas"]],
                             "perda_antes_kw": r["perda_antes_kw"], "perda_depois_kw": r["perda_depois_kw"]}

    # Tempestade de poeira: plano de racionamento para cada combinação.
    tempestade = {}
    for percentual in PERCENTUAIS_GERACAO:
        fator = percentual / 100
        sem_acao = sigic.balanco_energetico(colonia, fator)
        for horas in DURACOES_HORAS:
            plano = sigic.plano_de_racionamento(colonia, fator, horas)
            tempestade[f"{percentual}|{horas}"] = {
                "sem_acao": sem_acao, "desligados": plano["desligados"],
                "decisoes": plano["colonia"]["log"], "final": plano["balanco"], "critico": plano["critico"]}

    return limpar({
        "modulos": modulos,
        "cabos": colonia["conexoes"],
        "propostas": sigic.CONEXOES_PROPOSTAS,
        "fonte": sigic.FONTE_DISTRIBUICAO,
        "bateria_kwh": colonia["bateria_kwh"],
        "matriz": sigic.matriz_adjacencia(colonia),
        "componentes": sigic.componentes_conexas(colonia),
        "rotas": rotas,
        "exploracao": exploracao,
        "analise": {"atual": analise_da_rede(colonia), "expandida": analise_da_rede(expandida)},
        "expansao": {"metros": expansao["metros_de_cabo"],
                     "perda_antes_kw": expansao["perda_antes_kw"], "perda_depois_kw": expansao["perda_depois_kw"]},
        "eficiencia": {"otimizado": relatorio(colonia, "otimizado"), "distancia": relatorio(colonia, "distancia")},
        "balanco": sigic.balanco_energetico(colonia),
        "manutencao": manutencao,
        "tempestade": tempestade,
        "percentuais": PERCENTUAIS_GERACAO,
        "duracoes": DURACOES_HORAS,
        "modelo": {"atual": modelos_da_rede(colonia, colonia), "expandida": modelos_da_rede(expandida, colonia)},
        "taxa": sigic.TAXA_APRENDIZAGEM,
    })


def gerar():
    dados = json.dumps(montar_dados(), ensure_ascii=False, separators=(",", ":"))
    dados = dados.replace("</", "<\\/")  # nada no JSON pode fechar a tag <script>
    with open(MODELO_HTML, encoding="utf-8") as arquivo:
        modelo = arquivo.read()
    with open(SAIDA, "w", encoding="utf-8") as arquivo:
        arquivo.write(modelo.replace("/*__DADOS__*/null", dados))
    return SAIDA


if __name__ == "__main__":
    print("Painel gravado em: " + gerar())
