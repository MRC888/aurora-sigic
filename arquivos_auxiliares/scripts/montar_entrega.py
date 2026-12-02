"""
Monta o .zip da entrega (item 2.3 do enunciado) depois de conferir tudo.

Para rodar (na pasta do projeto):  python3 arquivos_auxiliares/scripts/montar_entrega.py
Antes, crie link_video.txt na pasta do projeto com o link do YouTube ("Não listado").
O .zip é gravado na pasta que contém o repositório, fora dele.
"""
import os
import subprocess
import sys
import zipfile

from comum import RAIZ

DESTINO = os.path.join(os.path.dirname(RAIZ), "Aurora Siger - Fase 4 - SIGIC.zip")

# Arquivos da raiz que entram no .zip (os obrigatórios do enunciado + apoio).
ARQUIVOS_RAIZ = ["codigo_fonte.py", "rede_colonia.pdf", "documentacao_complementar.pdf",
                 "link_video.txt", "README.md"]
# Pastas que entram inteiras (com subpastas).
PASTAS = ["arquivos_auxiliares", "testes"]
# O que nunca entra: cache do Python, arquivos ocultos e o log gerado em uso.
IGNORAR = {"__pycache__", "log_decisoes.txt"}


def conferir():
    """Devolve a lista de problemas que impedem a entrega (vazia = pode entregar)."""
    problemas = []
    for nome in ARQUIVOS_RAIZ:
        if not os.path.isfile(os.path.join(RAIZ, nome)):
            problemas.append(f"falta {nome}")
    link = os.path.join(RAIZ, "link_video.txt")
    if os.path.isfile(link):
        with open(link, encoding="utf-8") as arquivo:
            if "youtu" not in arquivo.read():
                problemas.append("link_video.txt não tem um link do YouTube")
    testes = subprocess.run([sys.executable, "-m", "unittest", "discover", "testes"],
                            cwd=RAIZ, capture_output=True, text=True)
    if testes.returncode != 0:
        problemas.append("os testes não passaram")
    return problemas


def arquivos_da_pasta(pasta):
    """Caminhos relativos à raiz de todos os arquivos da pasta, em ordem."""
    encontrados = []
    for atual, subpastas, arquivos in os.walk(os.path.join(RAIZ, pasta)):
        subpastas[:] = sorted(p for p in subpastas if p not in IGNORAR and not p.startswith("."))
        for nome in sorted(arquivos):
            if nome not in IGNORAR and not nome.startswith("."):
                encontrados.append(os.path.relpath(os.path.join(atual, nome), RAIZ))
    return encontrados


def montar(destino=DESTINO):
    conteudo = list(ARQUIVOS_RAIZ)
    for pasta in PASTAS:
        conteudo.extend(arquivos_da_pasta(pasta))
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as pacote:
        for nome in conteudo:
            pacote.write(os.path.join(RAIZ, nome), nome.replace(os.sep, "/"))
    return conteudo


if __name__ == "__main__":
    problemas = conferir()
    if problemas:
        print("Entrega NÃO montada:")
        for problema in problemas:
            print("  - " + problema)
        sys.exit(1)
    conteudo = montar()
    print(f"Entrega montada: {DESTINO}")
    for nome in conteudo:
        print("  " + nome)
