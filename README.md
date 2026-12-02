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
Além do menu, o SIGIC tem um painel visual da colônia: abra `arquivos_auxiliares/painel/index.html` no navegador (dois cliques; funciona sem internet e sem instalar nada). Ele abre no **Centro de Comando**: um globo de Marte (ilustração) com a colônia marcada e painéis de energia, bateria, módulos, pontos críticos, modelo, matriz de adjacência, rota do enunciado e log de governança; cada painel leva à aba com os detalhes. As outras 7 abas: rede e módulos, rotas (Dijkstra), exploração (BFS/DFS animadas), pontos críticos (clique em um módulo ou cabo para simular a falha), energia, simulações (tempestade e manutenção) e o modelo matemático com o gradiente descendente animado.

Todos os números do painel são calculados pelo próprio `codigo_fonte.py`: o `gerar_painel.py` roda os algoritmos em Python e grava os resultados em `painel/js/dados.js`. O HTML, o CSS e o JavaScript só desenham.

## Exemplo (opção 4)
```
  Por DISTANCIA (m): Armazenamento de Energia -> Centro de Controle -> Habitação -> Suporte Médico
    Custo no critério: 180 m | 3 conexões
  Por PERDA (%): Armazenamento de Energia -> Habitação -> Suporte Médico
    Custo no critério: 1.6 % | 2 conexões
```
A rota com menos cabo não é a que desperdiça menos energia. A saída completa de todas as opções está em [arquivos_auxiliares/exemplos_saida.txt](arquivos_auxiliares/exemplos_saida.txt), gerada pelo próprio menu.

## Estrutura
```
aurora-sigic/
├── codigo_fonte.py                  ARQUIVO PRINCIPAL: dados, grafo, algoritmos, simulações, modelo e menu
├── rede_colonia.pdf                 diagrama da rede (2 páginas)
├── documentacao_complementar.pdf    documentação (10 páginas)
├── testes/testes_sigic.py           62 testes automáticos
├── docs/                            enunciado explicado e roteiro do vídeo
└── arquivos_auxiliares/
    ├── exemplos_saida.txt           execução real de todas as opções do menu
    ├── painel/                      painel interativo (index.html, css/, js/)
    ├── pdf/                         HTML e CSS de origem dos dois PDFs
    └── scripts/                     geradores e montagem do .zip
```
Detalhes de cada pasta de apoio: [arquivos_auxiliares/README.md](arquivos_auxiliares/README.md). Plano e matriz requisito → evidência: `ROADMAP.md`.

## Comandos (na pasta do projeto)
| Comando | O que faz |
|---|---|
| `python3 codigo_fonte.py` | Abre o sistema (menu) |
| `python3 -m unittest discover testes -v` | Roda os 62 testes |
| `python3 arquivos_auxiliares/scripts/gerar_tudo.py` | Refaz exemplos, PDFs e painel depois de mudar algum dado |
| `python3 arquivos_auxiliares/scripts/montar_entrega.py` | Confere tudo e monta o .zip (precisa do `link_video.txt`) |

## Equipe
Alice Brenda · Douglas Goltz · Marcelo Santos
