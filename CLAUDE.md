# CLAUDE.md — SIGIC (FIAP Fase 4)

Antes de trabalhar aqui, leia:
1. `~/Library/CloudStorage/OneDrive-Pessoal/IA/Obsidian/Documentação/Projetos/FIAP/FIAP — Como funciona o curso.md`
2. `.../Projetos/FIAP/FIAP — Fase 4.md` (decisões e histórico)
3. `ROADMAP.md` deste repositório (plano, marcos e matriz requisito → evidência)
4. Texto integral dos capítulos: `.../Projetos/FIAP/Textos/Fase 4/`

## Regras do trabalho
- Python puro: nada de networkx, numpy, matplotlib ou outra biblioteca externa (regra 2.4 do enunciado).
- Use só o que foi ensinado até a Fase 4. O Dijkstra segue a versão O(V²) do Cap 3.
- O arquivo principal se chama `codigo_fonte.py`; os arquivos de apoio ficam em `arquivos_auxiliares/`.
- Os números do README, dos PDFs e do vídeo saem do código (`exemplos_saida.txt`). Ninguém digita número à mão.
- Trabalhe bloco a bloco: separe o que foi testado do que é hipótese.

## Ambiente
- Mac: `python3` do sistema. Windows: `python`. Não há venv, porque não há dependências.

## Prazo
Sexta-feira, 04/12/2026. Entrega montada em 04/12.

## Próximas tarefas
- M8 feito (04/12): `.zip` em `CC FIAP/Fase 4/` e em Downloads. **Atenção:** o `documentacao_complementar.pdf` da raiz é a versão final diagramada pela equipe (14 págs.); `gerar_documentacao.py`/`gerar_tudo.py` sobrescrevem esse arquivo com a versão de 10 págs. Não rode sem guardar a final.
- Ao mudar qualquer dado: `python3 -m unittest discover testes` e `python3 arquivos_auxiliares/scripts/gerar_tudo.py` (exemplos, PDFs e painel).
- Estrutura: só o `codigo_fonte.py` fica na raiz como `.py`; testes em `testes/`; apoio em `arquivos_auxiliares/` (`scripts/`, `estilos_pdf/`, `painel/`). Mapa em `arquivos_auxiliares/README.md`.
- Painel interativo (bônus): `arquivos_auxiliares/painel/index.html`, com `css/` e `js/` separados. `js/dados.js` é GERADO pelo `gerar_painel.py`: nunca editar à mão.
- PDFs: saem prontos na raiz. O estilo fica em `arquivos_auxiliares/estilos_pdf/`; o texto, nos scripts `gerar_diagrama.py` e `gerar_documentacao.py`. O HTML intermediário vai para uma pasta temporária e é apagado (não versionar).
