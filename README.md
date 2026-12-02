# SIGIC — Sistema Inteligente de Gerenciamento da Infraestrutura da Colônia

Missão **Aurora Siger** · FIAP Ciência da Computação · Fase 4.

A colônia em Marte cresceu, e energia, dados e recursos agora circulam entre 10 módulos. O SIGIC representa essa infraestrutura como um **grafo**: os módulos são vértices e os cabos são arestas, cada um com três pesos (distância, perda de energia e latência). Com isso, o sistema:

- calcula as **rotas mais eficientes** com o algoritmo de **Dijkstra**;
- **explora a rede** com **BFS** e **DFS**;
- encontra os **pontos críticos** (módulos e cabos cuja falha isola parte da base);
- **simula** manutenções e tempestades de poeira, com racionamento por prioridade;
- **otimiza** o envio de energia com um modelo de perda (derivada e gradiente descendente).

## Como rodar
```bash
python3 codigo_fonte.py
```
É Python 3 puro, sem nenhuma biblioteca externa. No Windows, use `python codigo_fonte.py`.

## Menu
| Opção | O que faz |
|---|---|
| 1 | Visualizar a rede: tabela de módulos, matriz de adjacência, matriz de distâncias e lista de adjacência |
| 2 | Consultar um módulo: dados, conexões, rota de energia e alerta se for crítico |
| 3 | Rota ótima entre dois módulos (Dijkstra por distância, perda e latência) |
| 4 | Exemplo do enunciado: energia do Armazenamento até o Suporte Médico |
| 5 | Explorar a rede: BFS por camadas, ordem da DFS e componentes |
| 6 | Conexões críticas |
| 7 | Eficiência da distribuição e balanço de energia |
| 8 | Simular a manutenção de um módulo |
| 9 | Simular uma tempestade de poeira (racionamento por prioridade) |
| 10 | Modelo matemático: divisão ótima de energia entre duas rotas |
| 11 | Alterar o status de um módulo |
| 12 | Ver e salvar o log de decisões |
| 13 | Simular a expansão com cabos redundantes (ESG): pontos críticos de 2 para 0 com 260 m de cabo |

## Painel interativo (bônus)
Além do menu, o SIGIC tem um painel visual da colônia: abra `arquivos_auxiliares/painel_sigic.html` no navegador (dois cliques; funciona sem internet e sem instalar nada). São 7 abas: rede e módulos, rotas (Dijkstra), exploração (BFS/DFS animadas), pontos críticos (clique em um módulo ou cabo para simular a falha), energia, simulações (tempestade e manutenção) e o modelo matemático com o gradiente descendente animado.

Todos os números do painel são calculados pelo próprio `codigo_fonte.py`: o `gerar_painel.py` roda os algoritmos em Python e grava os resultados no HTML. O JavaScript só desenha. Para refazer o painel depois de mudar algum dado: `python3 arquivos_auxiliares/gerar_painel.py`.

## Exemplo (opção 4)
```
  Por DISTANCIA (m): Armazenamento de Energia -> Centro de Controle -> Habitação -> Suporte Médico
    Custo no critério: 180 m | 3 conexões
  Por PERDA (%): Armazenamento de Energia -> Habitação -> Suporte Médico
    Custo no critério: 1.6 % | 2 conexões
```
A rota com menos cabo não é a que desperdiça menos energia. A saída completa de todas as opções está em [arquivos_auxiliares/exemplos_saida.txt](arquivos_auxiliares/exemplos_saida.txt), gerada pelo próprio menu.

## Arquivos
| Arquivo | Conteúdo |
|---|---|
| `codigo_fonte.py` | **Arquivo principal.** Dados, grafo, algoritmos, simulações, modelo e menu |
| `testes_sigic.py` | 62 testes automáticos (`python3 -m unittest testes_sigic -v`) |
| `arquivos_auxiliares/exemplos_saida.txt` | Execução real de todas as opções do menu |
| `arquivos_auxiliares/gerar_exemplos.py` | Script que gera o arquivo acima |
| `rede_colonia.pdf` | Diagrama da rede (2 páginas): mapa com pesos, rotas, pontos críticos e expansão |
| `arquivos_auxiliares/gerar_diagrama.py` | Gera o diagrama a partir dos dados do código (HTML + PDF via Chrome) |
| `documentacao_complementar.pdf` | Documentação (10 páginas): infraestrutura, grafo, estruturas, algoritmos, modelo, ESG |
| `arquivos_auxiliares/gerar_documentacao.py` | Gera a documentação a partir dos dados do código |
| `docs/EXPLICACAO_DO_TRABALHO.md` | Enunciado explicado, algoritmo e texto humanizado |
| `docs/ROTEIRO_VIDEO.md` | Sugestão de roteiro para o vídeo de 5 minutos |
| `arquivos_auxiliares/painel_sigic.html` | Painel interativo (bônus), gerado a partir do código |
| `arquivos_auxiliares/gerar_painel.py` | Gera o painel; o visual fica em `painel_base.html` |
| `arquivos_auxiliares/montar_entrega.py` | Confere os arquivos e os testes e monta o .zip da entrega |
| `ROADMAP.md` | Plano, decisões e matriz requisito → evidência |

## Equipe
Alice Brenda · Douglas Goltz · Marcelo Santos
