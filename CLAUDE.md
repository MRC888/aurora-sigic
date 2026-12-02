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
Sexta-feira, 04/12/2026 (confirmar com Marcelo).

## Próximas tarefas
- M8: **a Alice grava o vídeo** (o roteiro em `docs/ROTEIRO_VIDEO.md` é só sugestão). Com o link: criar `link_video.txt` e rodar `python3 arquivos_auxiliares/montar_entrega.py` (confere tudo e grava o .zip em `CC FIAP/Fase 4/`).
- Ao mudar qualquer dado: rodar os testes, `python3 arquivos_auxiliares/gerar_exemplos.py` e `python3 arquivos_auxiliares/gerar_diagrama.py` e `python3 arquivos_auxiliares/gerar_documentacao.py` e `python3 arquivos_auxiliares/gerar_painel.py`.
- Painel interativo (bônus, branch `douglas`): `arquivos_auxiliares/painel_sigic.html`. O visual fica em `painel_base.html`; os dados vêm do `gerar_painel.py`. Nunca editar o `painel_sigic.html` à mão.
