# SIGIC: explicação do trabalho

Fase 4 · Missão Aurora Siger · Alice Brenda, Douglas Goltz e Marcelo Santos

Este documento tem três partes:
1. **O que o enunciado pede**, em linguagem simples, e o que já está feito.
2. **O algoritmo**: o passo a passo de como o sistema foi construído.
3. **Texto humanizado**: o trabalho contado como uma história, para o vídeo e o PDF.

Todos os números citados aqui saem do código (`arquivos_auxiliares/exemplos_saida.txt`).

---

## Parte 1: o que o enunciado pede

### A história
A colônia em Marte cresceu. Antes, cada módulo funcionava quase sozinho. Agora energia, dados e recursos precisam circular entre muitos módulos, e começaram os problemas: desperdício de energia, rotas ruins, módulos sobrecarregados e comunicação lenta. Nossa missão é criar o **SIGIC**, um sistema que organiza essa rede e ajuda a colônia a decidir melhor.

### O que precisa existir no trabalho

| # | O enunciado pede | Em palavras simples | Situação |
|---|---|---|---|
| 1.1 | Definir os módulos da base e os dados de cada um | Pelo menos os 8 módulos citados, cada um com consumo, prioridade, capacidade, distância, comunicação e status | ✅ Feito (10 módulos) |
| 1.2 | Representar a rede como grafo | Módulo = ponto (vértice); cabo = linha (aresta) com peso. Fazer o desenho da rede e justificar a estrutura | ✅ Feito (`rede_colonia.pdf`, 2 páginas) |
| 1.3 | Algoritmos de redes em Python | Menor caminho, explorar a rede, otimizar rotas, achar pontos críticos e medir a eficiência, usando BFS, DFS e Dijkstra | ✅ Feito |
| 1.4 | Estruturas de dados | Usar listas, matrizes, tuplas e dicionários, e explicar por que cada um | ✅ No código · ⏳ falta o texto no PDF |
| 1.5 | Modelagem matemática e otimização | Uma fórmula de algum fenômeno da colônia, com as variáveis explicadas, uma análise de como a função se comporta, a relação com a colônia e uma otimização | ✅ No código · ⏳ falta o texto no PDF |
| 1.6 | Sustentabilidade e governança | Propor uso sustentável da energia, expansão organizada, prioridade dos sistemas críticos, regras responsáveis para decisões do computador e redução de desperdício | ✅ Regras e expansão no código (opção 13) · ⏳ falta o texto no PDF |
| 2.2 | Sistema com menu no terminal | Visualizar a rede, consultar módulos, rodar Dijkstra e simular situações, com mensagens claras e código comentado | ✅ Feito (13 opções) |
| 2.1 | Vídeo de até 5 minutos | No YouTube como "Não listado". Basta um integrante aparecer. Mostrar tudo e o sistema rodando | ⏳ Falta (roteiro a fazer) |
| 2.3 | Arquivo .zip | `codigo_fonte.py`, `arquivos_auxiliares/`, `rede_colonia.pdf`, `documentacao_complementar.pdf` e `link_video.txt` | ⏳ Falta montar |
| 2.4 | Regra técnica | Sem bibliotecas avançadas nem frameworks | ✅ Python puro |

### Como vale a nota (10 pontos)
| Critério | Pontos | O que o professor vai procurar |
|---|---|---|
| Integração das disciplinas | 2,0 | Grafos + Python + cálculo + energia + ESG conversando entre si |
| Organização computacional | 2,0 | Código organizado, coerente e comentado |
| Aplicação dos algoritmos | **2,5** | BFS, DFS e Dijkstra usados do jeito certo |
| Estruturas de dados | 1,5 | Lista, matriz, tupla e dicionário bem escolhidos |
| Sustentabilidade e governança | 2,0 | ESG aplicado à colônia de verdade, não só citado |

### O que falta, em ordem
1. **`documentacao_complementar.pdf`**: os textos que justificam a rede, as estruturas, o modelo matemático e o ESG. A base é este documento.
2. **Roteiro do vídeo** (5 minutos) e a gravação.
3. **Montar o .zip** e o `link_video.txt`.

---

## Parte 2: o algoritmo (como o sistema foi feito)

O sistema está em um único arquivo, `codigo_fonte.py`, dividido em 7 seções. Cada passo abaixo diz o que o código faz e de qual capítulo veio.

### Passo 1: guardar os dados da colônia (Cap 2)
```
TUPLA MODULOS_FIXOS: para cada módulo, (sigla, nome, tipo)
    -> não muda nunca; a tupla é imutável e protege contra alteração acidental

DICIONÁRIO DADOS_INICIAIS: sigla -> {consumo, geração, prioridade,
                                      capacidade, comunicação, status}
    -> muda durante a simulação; a busca pela sigla é direta (tabela hash)

LISTA CONEXOES_INICIAIS: cada cabo é a tupla
    (módulo A, módulo B, distância m, perda %, latência ms)

VALIDAR os dados antes de começar:
    status existe? prioridade de 1 a 5? números não negativos?
    cabo liga dois módulos diferentes e existentes? cabo repetido?
    todo peso > 0?  (o Dijkstra exige peso não negativo, e 0 na matriz = "sem cabo")
    SE houver problema: mostrar a lista e não abrir o menu
```

**A rede escolhida:** 10 módulos (os 8 do enunciado mais a Usina Solar, que gera, e o Processamento de Recursos, citado na história do Cap 1) e 13 cabos. O centro da base (Armazenamento, Controle, Habitação e Oxigênio) tem cabos em triângulo: se um cair, existe outro caminho. O Suporte Médico e a Comunicação têm um cabo só cada. Isso foi feito **de propósito**, para o sistema ter pontos frágeis reais para encontrar e para a proposta de expansão.

### Passo 2: montar as representações do grafo (Cap 3)
```
MATRIZ DE ADJACÊNCIA (10 x 10):
    começa toda com 0
    PARA cada cabo (A, B): matriz[A][B] = 1 e matriz[B][A] = 1
    -> simétrica, porque o cabo vale nos dois sentidos

MATRIZ DE PESOS (critério = distância, perda ou latência):
    igual à anterior, mas guarda o peso do cabo no lugar do 1

LISTA DE ADJACÊNCIA (dicionário de listas):
    PARA cada cabo (A, B): põe B na lista de A e A na lista de B
    -> guarda só os vizinhos que existem
```
Por que as duas formas? A matriz responde "A liga em B?" na hora e é o que o Dijkstra do Cap 3 usa. A lista entrega os vizinhos prontos, que é tudo de que BFS e DFS precisam.

### Passo 3: BFS, a busca em largura (Cap 3)
```
BFS(origem):
    fila = [origem];  saltos[origem] = 0;  pai[origem] = nada
    ENQUANTO a fila tiver alguém:
        atual = primeiro da fila (avança o índice "início")
        PARA cada vizinho do atual:
            SE o vizinho ainda não foi visto:
                saltos[vizinho] = saltos[atual] + 1
                pai[vizinho] = atual
                coloca o vizinho no fim da fila
    devolve: ordem de visita, saltos e pais
```
Ela visita a rede "em camadas": primeiro os vizinhos diretos, depois os vizinhos deles. Também dá o caminho com **menos conexões** (refazendo os pais de trás para frente).

### Passo 4: DFS, a busca em profundidade, e componentes (Cap 3)
```
DFS(módulo, visitados):            <- função RECURSIVA
    marca o módulo como visitado
    PARA cada vizinho:
        SE não visitado: DFS(vizinho, visitados)

COMPONENTES:
    PARA cada módulo ainda não visto:
        grupo = DFS(módulo);  guarda o grupo
    -> 1 grupo = rede inteira ligada;  2 ou mais = há módulos isolados
```

### Passo 5: Dijkstra, a rota de menor custo (Cap 3, versão O(V²))
```
DIJKSTRA(origem, critério):
    dist[todos] = infinito;  dist[origem] = 0;  pai[todos] = -1
    REPITA 10 vezes:
        u = módulo NÃO finalizado com menor dist     (varre todos: minDist do Cap 3)
        SE nenhum: para
        finaliza u
        PARA cada vizinho v de u (peso > 0 na matriz):
            SE dist[u] + peso(u, v) < dist[v]:        <- RELAXAMENTO
                dist[v] = dist[u] + peso(u, v);  pai[v] = u
    caminho = refazer pelos pais, do destino até a origem, e inverter
```
O usuário escolhe o critério: **distância** (obras e manutenção), **perda** (energia) ou **latência** (dados).
**Prova de que funciona:** um teste compara o Dijkstra com a força bruta (testar todos os caminhos possíveis) nos 300 casos (10 origens × 10 destinos × 3 critérios). Todos batem.

### Passo 6: pontos críticos (só BFS)
```
PARA cada módulo:
    tira o módulo e os cabos dele
    roda BFS de qualquer módulo restante
    SE a BFS não alcança todos -> o módulo é CRÍTICO (guarda quem ficou isolado)
PARA cada cabo:
    mesmo teste, tirando só o cabo -> cabo CRÍTICO
```
Resultado: **Centro de Controle** (se cair, isola a Comunicação) e **Habitação** (isola o Suporte Médico). Os cabos críticos são Controle–Comunicação e Habitação–Médico.

### Passo 7: simulações
```
MANUTENÇÃO(módulo):
    módulo em manutenção sai da rede (não consome nem repassa)
    PARA cada destino: compara a rota de energia de antes com a de depois
    mostra: quem ficou sem energia, quais rotas desviaram, quanto a perda mudou
    SE um módulo VITAL ficar sem energia -> BLOQUEIO DE GOVERNANÇA

EFICIÊNCIA:
    PARA cada módulo: eficiência = (1 - perda1) x (1 - perda2) x ... na rota de menor perda
    energia que precisa sair = consumo / eficiência;  perda = o que sobra
    compara: rota de menor perda (SIGIC) x rota de menor cabo

BALANÇO:
    saldo = geração (x fator do clima) - demanda (consumo + perdas)
    SE saldo < 0: autonomia da bateria = carga / déficit

RACIONAMENTO(fator do clima, horas):
    PARA prioridade de 1 até 4:            <- nunca chega na 5 (vital)
        ENQUANTO a autonomia < horas e houver candidatos desta prioridade:
            desliga o de MAIOR consumo e anota no LOG com a regra usada
    SE ainda faltar energia -> ALERTA CRÍTICO: decisão humana
    o plano só é aplicado se o operador confirmar (s/n)
```

### Passo 7b: expansão organizada (ESG)
```
EXPANSÃO:
    acrescenta 2 cabos de reserva: Médico–Oxigênio (110 m) e Comunicação–Laboratório (150 m)
    roda de novo o teste de pontos críticos (BFS)
    resultado: módulos críticos 2 -> 0, cabos críticos 2 -> 0, com 260 m de cabo
    o Médico ganha 2 rotas independentes e pode dividir a energia (perda -44,4 %)
```

### Passo 8: modelo matemático e otimização (Cap 4 + Cap 7)
```
Fenômeno: perda de energia por efeito Joule ao dividir o envio entre 2 rotas
    perda num cabo = R x I²  e  I = P / V   ->   perda = k x P²
    k da rota = soma de (perda% / 100) / 25 kW   (cabos em série somam)

rota 1 = Dijkstra por perda;  rota 2 = Dijkstra de novo SEM os cabos da rota 1
SE não houver rota 2 -> destino depende de um caminho só (ponto crítico)

L(x)   = k1·(x·P)² + k2·((1-x)·P)²         x = fração pela rota 1
L'(x)  = 2·P²·(k1·x - k2·(1-x))  = 0   ->  x* = k2 / (k1 + k2)
L''(x) = 2·P²·(k1 + k2) > 0               ->  é um MÍNIMO

Conferência numérica:
    derivada numérica (f(x+h) - f(x-h)) / 2h  dá zero em x*
    gradiente descendente: x(t+1) = x(t) - η·L'(x(t)), saindo de x = 1
    -> chega no mesmo x* da fórmula
```
Exemplo: Habitação recebendo 25 kW. A fórmula dá x* = 55,6 % pelo cabo direto e 44,4 % pelo Controle. A perda cai de 0,300 kW para 0,167 kW, ou seja, **44 % a menos**.

### Passo 9: menu (seções 6 e 7)
```
valida os dados
REPITA:
    mostra as 13 opções e lê a escolha (só aceita de 0 a 13)
    executa a tela da opção (as telas só mostram; as contas estão nas seções 3 a 5)
    ATÉ escolher 0
```

### Como sabemos que está certo
- **62 testes automáticos** (`testes_sigic.py`): dados, matrizes, BFS, DFS, Dijkstra (contra a força bruta), pontos críticos, simulações e o modelo.
- **Menu rodado de ponta a ponta** com todas as opções e entradas inválidas: `exemplos_saida.txt`.
- **Contas à mão** conferidas nos testes, como Energia → Médico = 80 + 60 + 40 = 180 m.

### O que é hipótese (precisa ser dito no PDF)
- Os números da colônia (consumo, distâncias, perdas, bateria) **foram definidos pela equipe**. O enunciado manda cada equipe definir os seus.
- O modelo de perda **simplifica a física**: usa a perda % dos cabos medida a 25 kW e ignora a queda de tensão.
- A perda % somada no Dijkstra é uma aproximação. A conta exata, que multiplica as sobras, é usada no cálculo de eficiência.

---

## Parte 3: texto humanizado

> Quando a Aurora Siger pousou em Marte, cada módulo da base vivia quase sozinho. A habitação cuidava da tripulação, a usina gerava energia e o laboratório fazia suas pesquisas. Mas a colônia cresceu, e com ela cresceu a confusão: energia se perdendo pelo caminho, mensagens demorando, módulos sobrecarregados. Ficou claro que o desafio agora não era mais sobreviver ao pouso. Era **conectar tudo de forma inteligente**.
>
> Foi para isso que criamos o SIGIC. A primeira decisão foi enxergar a colônia como uma rede. Cada módulo virou um ponto e cada cabo virou uma linha entre dois pontos. Na computação, isso tem nome: **grafo**. Nossa base tem 10 módulos e 13 cabos, e cada cabo guarda três informações: o comprimento, quanto de energia ele desperdiça e quanto tempo um dado leva para atravessá-lo.
>
> Para guardar tudo isso, escolhemos a estrutura certa para cada tipo de informação. O que nunca muda, como o nome de cada módulo, ficou em **tuplas**, que não podem ser alteradas por engano. O que muda o tempo todo, como o status de um módulo, ficou em **dicionários**, onde basta a sigla para achar o dado. Os cabos ficaram em uma **lista**. A partir dela, o sistema monta duas "fotografias" da rede: uma **matriz**, que responde na hora se dois módulos estão ligados, e uma **lista de vizinhos**, que entrega quem está conectado a quem.
>
> Com a rede montada, entram os algoritmos. A **busca em largura (BFS)** olha a colônia em camadas: primeiro os vizinhos diretos, depois os vizinhos dos vizinhos. A **busca em profundidade (DFS)** segue um caminho até o fim antes de voltar, como quem explora um labirinto. E o **Dijkstra** encontra a rota mais barata entre dois módulos. O mais interessante é que "barato" depende do que importa. Para levar energia do Armazenamento até o Suporte Médico, o caminho com menos cabo passa pelo Centro de Controle e soma 180 metros. Mas o caminho que **menos desperdiça energia** é outro: vai direto pela Habitação, com 1,6 % de perda. O sistema mostra as duas respostas e explica qual usar em cada situação.
>
> Depois, fizemos uma pergunta incômoda: e se alguma coisa quebrar? O SIGIC testa a rede tirando um módulo de cada vez. Se o resto da base deixa de se comunicar, aquele módulo é crítico. Descobrimos dois pontos frágeis. Se a Habitação parar, o Suporte Médico fica isolado. Se o Centro de Controle parar, a colônia perde o contato com a Terra. Por isso o sistema **bloqueia** qualquer manutenção que deixe um módulo vital sem energia e recomenda cabos de reserva justamente nesses pontos.
>
> A matemática entrou para resolver um problema real: a energia que se perde nos cabos cresce com o **quadrado** da quantidade enviada. Então mandar tudo por um caminho só é desperdício. Com derivadas, achamos a divisão ideal: para a Habitação, 55,6 % pelo cabo direto e o resto pelo Centro de Controle. A perda cai **44 %**. Para ter certeza, chegamos ao mesmo número por outro caminho, o gradiente descendente, que vai dando passos "ladeira abaixo" até o ponto mais baixo da curva. No processo, vimos na prática o que o capítulo avisa: com passos grandes demais, o método pula o mínimo e não converge.
>
> Por fim, a governança. Em uma tempestade de poeira, a geração solar despenca e alguém precisa decidir o que desligar. O SIGIC segue regras claras: desliga primeiro o que é menos importante e, no empate, o que gasta mais. **Suporte à vida nunca é desligado pelo computador.** Se mesmo assim faltar energia, o sistema não decide sozinho: dá um alerta crítico e passa a decisão para uma pessoa. Toda decisão fica registrada com a regra que a gerou, para qualquer um conferir depois. E, para crescer de forma organizada, o sistema mostra que bastam 260 metros de cabo, em dois lugares, para que nenhuma falha isolada deixe um módulo sem energia.
>
> No fim, o SIGIC é isto: uma colônia que entende a própria rede, sabe onde é frágil, desperdiça menos e decide de forma transparente. É a tecnologia a serviço de quem vive nela.
