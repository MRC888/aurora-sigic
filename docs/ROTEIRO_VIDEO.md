# Roteiro do vídeo: SIGIC (até 5 minutos)

> **Sugestão, não obrigação.** Quem grava é a Alice, que tem liberdade para mudar a ordem, as falas e o que aparece na tela. O que não pode faltar são os 7 itens obrigatórios da tabela abaixo, o sistema rodando de verdade no terminal e o limite de 5 minutos.

**Formato:** uma pessoa narrando, com a tela compartilhada. Publicar no YouTube como **"Não listado"** e colar o link em `link_video.txt`.
**Duração-alvo:** 4min40s, para sobrar margem. A fala tem cerca de 650 palavras; em ritmo calmo, cabe.

## Itens obrigatórios do enunciado (2.1) e onde aparecem
| Item obrigatório | Bloco |
|---|---|
| Descrição da infraestrutura da colônia | 1 |
| Representação da rede utilizando grafos | 2 |
| Descrição das estruturas de dados | 3 |
| Explicação dos algoritmos | 4 |
| Demonstração prática do sistema em Python | 4, 5 e 6 (o tempo todo no terminal) |
| Modelagem matemática | 6 |
| Reflexão sobre sustentabilidade e governança | 7 |

## Antes de gravar
- Terminal com **fonte grande** (Cmd + algumas vezes) e janela maximizada.
- Na pasta do projeto, rode uma vez `python3 -m unittest discover testes` para ver o "OK".
- Deixe abertos: o `rede_colonia.pdf` (página 1) e o `codigo_fonte.py` no editor, no topo do arquivo.
- Ensaie uma vez com cronômetro. Se passar de 5 minutos, corte as frases marcadas com *(opcional)*.

---

## Bloco 0: abertura · 0:00–0:15
**Tela:** capa do `documentacao_complementar.pdf`.
> Olá! Nós somos a equipe da Aurora Siger, com Alice, Douglas e Marcelo. Este é o SIGIC, o Sistema Inteligente de Gerenciamento da Infraestrutura da Colônia, nosso projeto da Fase 4.

## Bloco 1: a infraestrutura · 0:15–0:45
**Tela:** terminal → `python3 codigo_fonte.py` → opção **1** (só a tabela de módulos no topo).
> A colônia cresceu, e energia e dados agora circulam entre dez módulos: os oito do enunciado, mais a Usina Solar, que gera a energia, e o Processamento de Recursos. Cada módulo tem consumo, prioridade (cinco é vital, um é adiável), capacidade de armazenamento, frequência de comunicação e status. O consumo total é de 163 quilowatts, e a usina gera 150. Quem cobre a diferença é a bateria do Armazenamento.

## Bloco 2: a rede como grafo · 0:45–1:20
**Tela:** `rede_colonia.pdf`, página 1.
> Para o computador entender essa colônia, nós a transformamos em um grafo. Cada módulo é um vértice e cada cabo é uma aresta. O grafo é não direcionado, porque o cabo funciona nos dois sentidos, e ponderado: cada cabo tem três pesos, que são a distância, a perda de energia e a latência. O núcleo da base forma triângulos, para que exista sempre um caminho alternativo. Já o Suporte Médico e a Comunicação têm um cabo só cada, e isso vai aparecer daqui a pouco.

## Bloco 3: estruturas de dados · 1:20–1:55
**Tela:** `codigo_fonte.py`, seção 1 (`MODULOS_FIXOS`, `DADOS_INICIAIS`, `CONEXOES_INICIAIS`). Depois volte ao terminal, opção 1, rolando até a matriz.
> No código, cada estrutura tem um motivo. O que nunca muda, como o nome dos módulos, fica em tuplas, que não podem ser alteradas por engano. O que muda, como o status, fica em dicionários, que acham o dado direto pela sigla. Os cabos ficam em uma lista. A partir dela, o sistema monta a matriz de adjacência, que responde na hora se dois módulos estão ligados, e a lista de adjacência, que entrega só os vizinhos que existem.

## Bloco 4: algoritmos e demonstração · 1:55–3:05
**Tela:** opção **4** (Energia → Médico).
> Agora, o exemplo do enunciado: levar energia do Armazenamento até o Suporte Médico, com o algoritmo de Dijkstra. Pela distância, o melhor caminho passa pelo Centro de Controle, com 180 metros. Mas, pela perda de energia, o melhor caminho é outro: direto pela Habitação, perdendo só 1,6%. Ou seja, o caminho mais curto não é o que menos desperdiça. Para ter certeza de que o Dijkstra está certo, comparamos com a força bruta nos 300 casos possíveis, e todos bateram.

**Tela:** opção **5**, começando no Centro de Controle.
> A busca em largura, a BFS, explora a rede em camadas: primeiro os vizinhos diretos, depois os vizinhos deles. A busca em profundidade, a DFS, vai até o fim de um caminho antes de voltar.

**Tela:** opção **6**.
> E com a BFS encontramos os pontos críticos: tiramos cada módulo e testamos se o resto continua conectado. Se a Habitação cair, o Médico fica isolado. Se o Centro de Controle cair, perdemos a Comunicação.

## Bloco 5: simulação operacional · 3:05–3:35
**Tela:** opção **9** → `30` → `24` → `n`.
> Agora, uma tempestade de poeira: a geração cai para 30% por 24 horas. O sistema desliga primeiro o que é menos importante e, no empate, o que gasta mais. Ele nunca desliga suporte à vida. Mesmo assim, aqui a energia não basta, e o SIGIC não decide sozinho: dá um alerta crítico e passa a decisão para uma pessoa.

## Bloco 6: modelagem matemática · 3:35–4:15
**Tela:** opção **10** → `4` (Habitação) → `25`.
> Para a matemática, escolhemos a perda de energia nos cabos. Pelo efeito Joule, a perda cresce com o quadrado da potência enviada. Então vale a pena dividir a energia entre duas rotas. Escrevemos a perda como função da fração x que vai por cada rota, derivamos e igualamos a zero. O ótimo é mandar 55,6% pelo cabo direto, e a segunda derivada positiva confirma que é um mínimo. A perda cai 44%. E o gradiente descendente chega ao mesmo número sozinho, passo a passo. *(opcional: com passos grandes demais, ele pula o mínimo e não converge, exatamente o que o capítulo avisa.)*

## Bloco 7: sustentabilidade e governança · 4:15–4:45
**Tela:** opção **13**.
> Na sustentabilidade, o SIGIC economiza energia escolhendo rotas de menor perda e dividindo a carga. Para crescer de forma organizada, ele propõe redundância antes de mais geração: com apenas 260 metros de cabo, os pontos críticos vão de dois para zero. Na governança, as regras são claras: segurança antes de otimização, decisão humana sobre suporte à vida e um log que registra cada decisão com a regra que a gerou.

## Bloco 8: fechamento · 4:45–4:55
**Tela:** terminal com os testes passando, ou o README no GitHub.
> Tudo isso em Python puro, sem bibliotecas externas, com 62 testes automáticos. O SIGIC transforma a rede da colônia em decisões mais eficientes, seguras e transparentes. Obrigado!

---

## Se o tempo apertar, corte nesta ordem
1. A frase opcional do Bloco 6.
2. A parte da DFS no Bloco 4 (mantenha BFS, Dijkstra e pontos críticos).
3. No Bloco 3, mostre só o código, sem voltar para a matriz.
