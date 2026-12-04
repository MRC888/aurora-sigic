# ROADMAP — SIGIC (Fase 4 · Aurora Siger)

Plano do trabalho, aprovado bloco a bloco. Fonte do enunciado: Cap 1 da Fase 4.
**Status:** plano aprovado por Marcelo em 30/11/2026. M0 a M7 prontos. M9 (bônus) pronto e na `main` em 02/12. M8 pronto em 04/12: entrega montada.

## Objetivo
Um sistema em Python puro (`codigo_fonte.py`, com menu no terminal) que representa a colônia como um **grafo** e usa **BFS**, **DFS** e **Dijkstra** para achar rotas, encontrar pontos críticos e simular falhas. O sistema também traz um **modelo matemático** de perda de energia, otimizado com derivada, e uma camada de **governança ESG**.

## Decisões propostas
| # | Decisão | Por quê |
|---|---|---|
| D1 | 10 módulos: os 8 do enunciado mais Usina Solar (fonte) e Processamento de Recursos (citado na narrativa do Cap 1) | A energia precisa nascer em algum lugar; 10 vértices ainda cabem no vídeo |
| D2 | Grafo **não direcionado e ponderado**. Cada aresta tem 3 pesos: distância (m), perda de energia (%) e latência (ms) | O Dijkstra pode otimizar pelo critério escolhido (Cap 3: "menor" depende do peso) |
| D3 | Rede em malha parcial: um núcleo com redundância e algumas pontas propositalmente frágeis | Dá o que mostrar em "conexões críticas" e justifica a expansão |
| D4 | Dijkstra na versão O(V²) do Cap 3 (sem fila de prioridade, sem `heapq`) | É a versão ensinada; não usar nada além do capítulo |
| D5 | Ponto crítico = remover o vértice ou a aresta e testar a conectividade com BFS | Usa só BFS/DFS (Cap 3); dispensa algoritmos não ensinados (Tarjan) |
| D6 | Estruturas: tuplas (dados fixos), dicionários (módulos), lista de arestas, matriz de adjacência e lista de adjacência | Exigência 1.4 do enunciado e Cap 2; cada uma com justificativa |
| D7 | Modelo matemático: perda Joule P = R·I² ao dividir a energia entre duas rotas; mínimo por derivada (x* = R₂/(R₁+R₂)), teste da 2ª derivada e gradiente descendente | Cap 4 (derivada, pontos críticos, gradiente) + Cap 7 (perdas, smart grid) + grafo (as duas rotas) |
| D8 | Python puro, sem bibliotecas externas (derivada numérica à mão) | Regra técnica 2.4 |
| D9 | Governança: suporte à vida nunca é cortado; toda decisão automática fica em um log com a regra usada | ESG (Cap 8) e o padrão das fases anteriores ("segurança antes de prioridade") |

## Marcos
| Marco | Entrega | Critério de pronto |
|---|---|---|
| M0 | Repositório, ROADMAP, CLAUDE.md | Feito |
| M1 | Dados da colônia + 3 representações do grafo | **Feito (30/11):** 15 testes passando; matriz simétrica e lista de adjacência batem com as 13 arestas |
| M2 | BFS, DFS, componentes e Dijkstra com caminho | **Feito (30/11):** 31 testes; Energia → Médico conferido à mão nos 3 critérios; Dijkstra = força bruta em todos os 300 casos (10 × 10 pares × 3 critérios) |
| M3 | Pontos críticos, simulação de falha e manutenção, eficiência da rede | **Feito (30/11):** 45 testes. Críticos: Controle (isola a Comunicação) e Habitação (isola o Médico); pontes: Controle–Comunicação e Habitação–Médico. Perda 2,94 kW pela rota de menor perda × 3,05 kW pela de menor cabo. Racionamento por prioridade, sem nunca desligar módulo vital |
| M4 | Modelo matemático e otimização | **Feito (30/11):** 58 testes. Habitação 25 kW: x* = 5/9 (55,6 % pelo cabo direto), perda 0,300 → 0,167 kW (−44,4 %); x* igual pela fórmula e pelo gradiente em 6 rotas; Médico sem rota alternativa |
| M5 | Menu no terminal + `exemplos_saida.txt` | **Feito (30/11):** 12 opções testadas de ponta a ponta, com entradas inválidas recusadas; exemplos gerados pelo menu real (`gerar_exemplos.py`) |
| M6 | `rede_colonia.pdf` (diagrama) | **Feito (30/11):** 2 páginas geradas por `gerar_diagrama.py` a partir de `codigo_fonte.py`; inclui a expansão proposta (opção 13). 62 testes |
| M7 | `documentacao_complementar.pdf` + roteiro do vídeo | **Feito (30/11):** PDF de 10 páginas gerado por `gerar_documentacao.py` com números do código; `docs/ROTEIRO_VIDEO.md` (8 blocos, ~4min50s, cobre os 7 itens obrigatórios) |
| M8 | `.zip` final + `link_video.txt` | **Feito (04/12):** vídeo da Alice (3min51s, "Não listado"), `link_video.txt`, `documentacao_complementar.pdf` final (14 págs., versão diagramada pela equipe) e `.zip` conferido (62 testes passando dentro do zip) |
| M9 | Painel interativo (bônus) + organização das pastas | **Feito (02/12, na `main`):** `arquivos_auxiliares/painel/` (HTML, CSS e JS separados; Centro de Comando HUD com globo de Marte + 7 abas), dados gerados por `scripts/gerar_painel.py`; testes em `testes/`, scripts em `arquivos_auxiliares/scripts/`, CSS dos PDFs em `estilos_pdf/`. Conferido no Chrome (interações sem erro de JS, 375 px sem rolagem); PDFs e exemplos idênticos aos de antes; 62 testes |

## Matriz requisito → evidência
(preenchida a cada marco)

| Requisito do enunciado | Onde está | Evidência |
|---|---|---|
| 1.1 Módulos com consumo, prioridade, capacidade, distância, comunicação e status | `codigo_fonte.py` §1 (`DADOS_INICIAIS`, `CONEXOES_INICIAIS`) | `test_cada_modulo_tem_os_campos_do_enunciado` |
| 1.2 Grafo, pesos e justificativa | `codigo_fonte.py` §1–§2; `rede_colonia.pdf` (mapa + "Por que esta estrutura") | `TestRepresentacoes`, PDF gerado do código |
| 1.3 Caminhos mínimos, exploração, otimização, conexões críticas, eficiência | `codigo_fonte.py` §3 (`bfs`, `dfs`, `componentes_conexas`, `dijkstra`, `rota_otima`) e §4 (`modulos_criticos`, `conexoes_criticas`, `simular_manutencao`, `relatorio_eficiencia`) | `TestBuscas`, `TestDijkstra`, `TestAnaliseOperacional` |
| 1.4 Listas, matrizes, tuplas e dicionários justificados | `codigo_fonte.py` §1 e §2 (comentário de cada estrutura) | `TestRepresentacoes` |
| 1.5 Fórmula, variáveis, análise qualitativa, relação com a colônia, otimização | `codigo_fonte.py` §5 (comentário da fórmula, `otimizar_divisao`, `gradiente_descendente`, `perda_marginal`); texto no M7 | `TestModeloMatematico` |
| 1.6 Sustentabilidade e governança | §4 `plano_de_racionamento` (regras 1–4) e `registrar_decisao` (log); texto no M7 | `test_racionamento_nunca_desliga_vital`, `test_racionamento_sem_saida_gera_alerta_critico_no_log` |
| 2.2 Menu, consultar módulos, Dijkstra, simulações | `codigo_fonte.py` §6 e §7 (`main`, `executar_opcao`) | `arquivos_auxiliares/exemplos_saida.txt`; painel `arquivos_auxiliares/painel/index.html` (bônus) |
| 2.3 Arquivos do .zip | `codigo_fonte.py`, `arquivos_auxiliares/`, `rede_colonia.pdf`, `documentacao_complementar.pdf`, `link_video.txt` | M8 (`montar_entrega.py` já inclui as subpastas) |

## Critérios de avaliação
| Critério | Pontos |
|---|---|
| Integração das disciplinas | 2,0 |
| Organização computacional | 2,0 |
| Aplicação dos algoritmos | 2,5 |
| Estruturas de dados | 1,5 |
| Sustentabilidade e governança | 2,0 |
