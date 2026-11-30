"""
Gera arquivos_auxiliares/exemplos_saida.txt rodando o MENU REAL do SIGIC com
respostas pré-definidas. Cada resposta "digitada" aparece no arquivo como
'>>> valor', para o leitor acompanhar.

Para rodar (na pasta do projeto):  python3 arquivos_auxiliares/gerar_exemplos.py
"""
import builtins
import os
import sys

PASTA = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(PASTA))
import codigo_fonte  # noqa: E402  (precisa do caminho acima)

# Sequência de respostas: (opção do menu e o que ela pergunta)
RESPOSTAS = [
    "1", "",                      # visualizar a rede
    "2", "6", "",                 # consultar o Suporte Médico
    "4", "",                      # exemplo do enunciado: Energia -> Médico
    "3", "1", "9", "",            # rota Usina -> Comunicação
    "5", "3", "",                 # BFS/DFS a partir do Centro de Controle
    "6", "",                      # conexões críticas
    "7", "",                      # eficiência e balanço
    "13", "",                     # expansão com cabos redundantes (ESG)
    "8", "4", "",                 # manutenção da Habitação (bloqueio de governança)
    "8", "5", "",                 # manutenção do Oxigênio (rota desviada)
    "9", "50", "12", "n", "",     # tempestade: 50 % por 12 h (não aplica)
    "9", "30", "24", "s", "",     # tempestade: 30 % por 24 h (alerta crítico, aplica)
    "10", "4", "25", "",          # modelo: divisão ótima até a Habitação
    "10", "6", "12", "",          # modelo: Médico sem rota alternativa
    "11", "8", "2", "",           # Laboratório -> manutenção
    "12", "n", "",                # log de decisões
    "99", "0",                    # entrada inválida e sair
]


def entrada_simulada(mensagem=""):
    """Substitui input(): devolve a próxima resposta e a mostra na saída."""
    resposta = RESPOSTAS.pop(0)
    print(f"{mensagem}>>> {resposta}")
    return resposta


if __name__ == "__main__":
    destino = os.path.join(PASTA, "exemplos_saida.txt")
    saida_original = sys.stdout
    with open(destino, "w", encoding="utf-8") as arquivo:
        sys.stdout = arquivo
        builtins.input = entrada_simulada
        print("SIGIC — EXEMPLOS DE EXECUÇÃO (gerado automaticamente pelo menu real)")
        print("As respostas digitadas aparecem depois de '>>>'.")
        codigo_fonte.main()
    sys.stdout = saida_original
    print(f"Exemplos gravados em {destino}")
