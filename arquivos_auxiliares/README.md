# arquivos_auxiliares/

Arquivos de apoio do SIGIC (item 2.3 do enunciado). O sistema em si é o `codigo_fonte.py`, na raiz do projeto.

| Pasta / arquivo | Conteúdo |
|---|---|
| `exemplos_saida.txt` | Execução real de todas as opções do menu, gerada pelo próprio menu |
| `log_decisoes.txt` | Criado pelo menu (opção 12) quando o operador salva o log; não entra no .zip |
| `painel/` | Painel interativo (bônus). Abra `painel/index.html` no navegador |
| `painel/css/painel.css` | Visual do painel (tema de Marte; cores em variáveis no `:root`) |
| `painel/js/` | `util.js` (constantes), `mapa.js` (desenho do grafo), `globo.js` (Marte em canvas, ilustração), `graficos.js` (mini-gráficos SVG), `abas/` (uma aba por arquivo; `comando.js` é a tela inicial), `app.js` (início) |
| `painel/js/dados.js` | **Gerado** por `scripts/gerar_painel.py`: resultados calculados em Python. Não editar |
| `estilos_pdf/` | Visual (CSS) de cada PDF. Os PDFs saem prontos na raiz do projeto; o texto e os números vêm dos scripts `gerar_diagrama.py` e `gerar_documentacao.py` |
| `scripts/comum.py` | Caminhos do projeto e impressão de PDF pelo Chrome, usados pelos outros scripts |
| `scripts/gerar_exemplos.py` | Roda o menu real com respostas prontas e grava `exemplos_saida.txt` |
| `scripts/gerar_diagrama.py` | Gera `rede_colonia.pdf` (na raiz) a partir do código |
| `scripts/gerar_documentacao.py` | Gera `documentacao_complementar.pdf` (na raiz) a partir do código |
| `scripts/gerar_painel.py` | Gera `painel/js/dados.js` |
| `scripts/gerar_tudo.py` | Roda os quatro geradores acima, na ordem |
| `scripts/montar_entrega.py` | Confere arquivos e testes e monta o .zip da entrega |

Regra: nenhum número é digitado à mão. Se um dado mudar em `codigo_fonte.py`, rode
`python3 arquivos_auxiliares/scripts/gerar_tudo.py` na pasta do projeto.
